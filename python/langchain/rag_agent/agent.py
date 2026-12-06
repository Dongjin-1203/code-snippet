"""
용도: 규칙 기반 라우팅 + RAG 서브에이전트를 갖춘 LangChain 1.x 에이전트를 만든다.
    - 메인 에이전트: create_agent. 문서 질문은 RAG 서브에이전트(도구)에게 맡긴다.
    - 라우팅: 미들웨어(wrap_model_call)가 router.is_document_question 결과에 따라
      RAG 도구를 강제 호출하거나, 모델에게서 숨긴다.
    - RAG 서브에이전트: create_agent + search_rrf 도구. 검색 결과가 없으면 되묻는다.
의존성: langchain>=1.0, langgraph>=1.0, 그 외 vectorstore.py와 동일
    - 환경변수 OPENAI_API_KEY가 필요하다.
    - 같은 폴더의 vectorstore.py, router.py를 import한다.
사용 예:
    python agent.py manual.pdf      # PDF를 인덱싱하고 터미널에서 대화

    store = get_vector_store()
    agent = build_main_agent(build_rag_subagent(store))
    config = {"configurable": {"thread_id": "user-1"}}
    result = agent.invoke({"messages": [HumanMessage("3장 환불 규정 알려줘")]}, config)
    print(result["messages"][-1].text)
출처: https://docs.langchain.com/oss/python/langchain/multi-agent
"""
import sys
from collections.abc import Callable

from langchain.agents import create_agent
from langchain.agents.middleware import ModelRequest, ModelResponse, wrap_model_call
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_core.tools import tool
from langchain_qdrant import QdrantVectorStore
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph.state import CompiledStateGraph

from router import is_document_question
from vectorstore import get_vector_store, index_documents, load_pdf, search_rrf

MODEL_NAME = "openai:gpt-5.5"
RAG_TOOL_NAME = "ask_document_agent"
NO_RESULTS = "NO_RESULTS: 관련 문서를 찾지 못했습니다."

RAG_SYSTEM_PROMPT = """당신은 문서 검색 전문 에이전트입니다.
- search_documents 도구로 검색한 내용만 근거로 답하세요. 추측하지 마세요.
- 답변 끝에 근거를 [출처 / p.페이지 / 챕터] 형식으로 붙이세요.
- 검색 결과가 NO_RESULTS이면 검색어를 바꿔 한 번 더 검색하세요.
- 그래도 없으면 답하지 말고, 질문을 구체화해 달라고 사용자에게 되묻는 문장만 반환하세요."""

MAIN_SYSTEM_PROMPT = f"""당신은 사용자를 돕는 어시스턴트입니다.
- 문서에 근거해야 하는 질문은 {RAG_TOOL_NAME} 도구에 맡기고, 그 답변과 근거를 그대로 전달하세요.
- 도구에 넘기는 질문은 이전 대화 맥락을 포함한 완결된 문장으로 쓰세요.
- 문서 에이전트가 되물으면 그 질문을 사용자에게 그대로 전달하세요."""


def _format_doc(doc) -> str:
    m = doc.metadata
    return f"[{m.get('source')} / p.{m.get('page')} / {m.get('chapter') or '-'}]\n{doc.page_content}"


def build_rag_subagent(
    store: QdrantVectorStore, model: str | BaseChatModel = MODEL_NAME
) -> CompiledStateGraph:
    """RRF 검색 도구를 가진 RAG 서브에이전트를 만든다.

    Args:
        store: vectorstore.get_vector_store()로 연 벡터 스토어.
        model: 모델 이름("provider:model") 또는 채팅 모델 인스턴스.

    Returns:
        `{"messages": [...]}`를 입력받는 에이전트.
    """

    @tool
    def search_documents(query: str) -> str:
        """인덱싱된 문서에서 query와 관련된 내용을 검색한다."""
        docs = search_rrf(store, query)
        if not docs:
            return NO_RESULTS
        return "\n\n".join(_format_doc(d) for d in docs)

    return create_agent(
        model,
        tools=[search_documents],
        system_prompt=RAG_SYSTEM_PROMPT,
        name="rag_agent",
    )


@wrap_model_call
def route_by_rule(
    request: ModelRequest, handler: Callable[[ModelRequest], ModelResponse]
) -> ModelResponse:
    """마지막 사용자 질문을 규칙으로 분류해 RAG 도구 사용을 제어한다.

    - 문서 질문: 이번 턴에 아직 RAG를 안 불렀으면 RAG 도구 호출을 강제한다.
    - 직전 턴이 문서 질문(되묻기에 대한 답일 수 있음): 도구를 두고 모델이 판단한다.
    - 그 외: RAG 도구를 숨겨 일반 대화로 답하게 한다.
    """
    human_idx = [i for i, m in enumerate(request.messages) if isinstance(m, HumanMessage)]
    last = human_idx[-1]
    prev = human_idx[-2] if len(human_idx) > 1 else last

    def used_rag(messages) -> bool:
        return any(
            isinstance(m, ToolMessage) and m.name == RAG_TOOL_NAME for m in messages
        )

    if is_document_question(request.messages[last].text):
        if not used_rag(request.messages[last + 1 :]):
            request = request.override(tool_choice=RAG_TOOL_NAME)
    elif not used_rag(request.messages[prev:last]):
        request = request.override(
            tools=[t for t in request.tools if getattr(t, "name", None) != RAG_TOOL_NAME]
        )
    return handler(request)


def build_main_agent(
    rag_agent: CompiledStateGraph, model: str | BaseChatModel = MODEL_NAME
) -> CompiledStateGraph:
    """RAG 서브에이전트를 도구로 쓰는 메인 에이전트를 만든다.

    대화 기록은 InMemorySaver에 thread_id별로 저장된다.

    Args:
        rag_agent: build_rag_subagent()로 만든 서브에이전트.
        model: 모델 이름("provider:model") 또는 채팅 모델 인스턴스.

    Returns:
        `{"messages": [...]}`와 `{"configurable": {"thread_id": ...}}`로 호출하는 에이전트.
    """

    @tool(RAG_TOOL_NAME)
    def ask_document_agent(question: str) -> str:
        """문서에 근거해 답해야 하는 질문을 문서 검색 에이전트에게 맡긴다."""
        result = rag_agent.invoke({"messages": [HumanMessage(question)]})
        return result["messages"][-1].text

    return create_agent(
        model,
        tools=[ask_document_agent],
        system_prompt=MAIN_SYSTEM_PROMPT,
        middleware=[route_by_rule],
        checkpointer=InMemorySaver(),
        name="main_agent",
    )


if __name__ == "__main__":
    vector_store = get_vector_store()
    for pdf in sys.argv[1:]:
        print(f"{pdf}: 새 청크 {index_documents(vector_store, load_pdf(pdf))}개 인덱싱")

    agent = build_main_agent(build_rag_subagent(vector_store))
    config = {"configurable": {"thread_id": "demo"}}

    print("종료하려면 아무것도 입력하지 않고 Enter를 누르세요.")
    while question := input("\n나: ").strip():
        result = agent.invoke({"messages": [HumanMessage(question)]}, config)
        print("봇:", result["messages"][-1].text)

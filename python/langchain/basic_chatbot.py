"""
용도: LangChain 1.x의 LCEL로 대화 기록을 기억하는 기본 OpenAI 챗봇을 만든다.
의존성: langchain-core>=1.0, langchain-openai>=1.0
    - 환경변수 OPENAI_API_KEY가 필요하다 (ChatOpenAI가 자동으로 읽는다).
    - LCEL은 langchain-core에 있으므로 `langchain` 패키지는 없어도 된다.
    - RunnableWithMessageHistory / InMemoryChatMessageHistory는 1.x에서 deprecated라
      쓰지 않고, 대화 기록을 메시지 리스트로 직접 관리한다.
사용 예:
    chain = build_chain()
    history = []
    chat(chain, history, "안녕? 내 이름은 동진이야.")
    chat(chain, history, "내 이름이 뭐라고?")   # 이전 대화를 기억한다
출처: -
"""
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import Runnable
from langchain_openai import ChatOpenAI

MODEL_NAME = "gpt-5.5"
SYSTEM_PROMPT = "당신은 친절한 한국어 어시스턴트입니다. 간결하게 답하세요."
MAX_HISTORY_MESSAGES = 20  # 프롬프트에 넣을 최근 메시지 수 (질문 + 답변 = 2개)


def build_chain(
    model: str = MODEL_NAME, system_prompt: str = SYSTEM_PROMPT
) -> Runnable[dict, str]:
    """시스템 프롬프트, 이전 대화, 질문을 받아 답변 문자열을 내는 LCEL 체인을 만든다.

    체인 구성: ChatPromptTemplate | ChatOpenAI | StrOutputParser.

    Args:
        model: 사용할 OpenAI 모델 이름.
        system_prompt: 챗봇의 역할을 정하는 시스템 프롬프트.

    Returns:
        `{"history": list[BaseMessage], "question": str}`을 입력받아 답변 문자열을
        반환하는 Runnable. invoke, stream, batch, ainvoke, astream을 모두 쓸 수 있다.
    """
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            MessagesPlaceholder(variable_name="history"),
            ("human", "{question}"),
        ]
    )
    return prompt | ChatOpenAI(model=model) | StrOutputParser()


def chat(chain: Runnable[dict, str], history: list[BaseMessage], question: str) -> str:
    """질문에 답하고, 질문과 답변을 history에 추가한다.

    Args:
        chain: build_chain()으로 만든 체인.
        history: 대화 기록. 이 함수가 직접 수정한다.
        question: 사용자 질문.

    Returns:
        챗봇의 답변.
    """
    answer = chain.invoke(
        {"history": history[-MAX_HISTORY_MESSAGES:], "question": question}
    )
    history.extend([HumanMessage(question), AIMessage(answer)])
    return answer


if __name__ == "__main__":
    chain = build_chain()
    history: list[BaseMessage] = []

    print("종료하려면 아무것도 입력하지 않고 Enter를 누르세요.")
    while question := input("\n나: ").strip():
        # 스트리밍으로 출력하면서 답변을 모은 뒤 대화 기록에 추가한다.
        print("봇: ", end="", flush=True)
        chunks = []
        for chunk in chain.stream(
            {"history": history[-MAX_HISTORY_MESSAGES:], "question": question}
        ):
            print(chunk, end="", flush=True)
            chunks.append(chunk)
        print()
        history.extend([HumanMessage(question), AIMessage("".join(chunks))])

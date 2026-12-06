# rag_agent

LangChain 1.x로 만든 RAG 에이전트 템플릿. 규칙 기반 라우팅, RAG 서브에이전트, Qdrant 하이브리드(RRF) 검색을 포함한다.

## 파일 구성

| 파일 | 내용 | 단독 사용 |
|---|---|---|
| `vectorstore.py` | Qdrant 컬렉션 생성, PDF 로드(source/page/chapter), 캐싱 인덱싱, dense + BM25 RRF 검색 | 가능 |
| `router.py` | 키워드·정규식으로 문서 관련 질문인지 판별 | 가능 |
| `agent.py` | RAG 서브에이전트, 라우팅 미들웨어, 메인 에이전트, 터미널 대화 예시 | 위 두 파일 필요 |

## 흐름

```
사용자 질문
  └─ 메인 에이전트 (create_agent + InMemorySaver)
       └─ route_by_rule 미들웨어 (router.is_document_question)
            ├─ 문서 질문        → ask_document_agent 도구 호출 강제
            ├─ 직전 턴이 문서 질문 → 도구를 두고 모델이 판단 (되묻기에 대한 답 대비)
            └─ 그 외            → 도구를 숨기고 일반 답변
                 └─ RAG 서브에이전트 (create_agent)
                      └─ search_documents → search_rrf
                           ├─ 결과 있음 → 근거 [출처 / p.페이지 / 챕터]와 함께 답변
                           └─ NO_RESULTS → 검색어 바꿔 재검색 → 그래도 없으면 사용자에게 되묻기
```

## 설치와 실행

```bash
pip install langchain langchain-openai langchain-qdrant langchain-text-splitters qdrant-client fastembed pypdf
export OPENAI_API_KEY=...
python agent.py manual.pdf
```

## 동작 메모

- **캐싱**: 청크 ID를 `출처 + 페이지 + 내용 해시`로 고정한다. 이미 Qdrant에 있는 청크는 다시 임베딩하지 않는다. 문서 내용이 바뀌면 새 청크는 추가되지만 예전 청크는 남으므로, 문서를 크게 고쳤다면 해당 source를 지우고 다시 넣는다.
- **RRF**: dense(코사인)와 BM25 결과를 각각 `CANDIDATES_PER_RETRIEVER`개 가져와 `Σ 1 / (60 + 순위)`로 합친다. dense 결과가 `DENSE_SCORE_THRESHOLD`를 하나도 넘지 못하면 "결과 없음"으로 본다. 임계값은 임베딩 모델과 문서에 맞게 조정한다.
- **챕터**: `CHAPTER_PATTERN`(제N장, Chapter N)에 맞는 줄을 찾아 다음 챕터까지 이어 붙인다. 문서 형식이 다르면 패턴을 고친다.
- **라우팅 키워드**: `router.DOC_KEYWORDS`에 인덱싱한 문서의 주제어를 추가해야 라우팅이 잘 맞는다.
- **deepagents**: `deepagents.create_deep_agent(subagents=[...])`로도 서브에이전트를 만들 수 있지만, 파일시스템·할 일 목록 도구까지 딸려 와서 이 용도에는 `create_agent`가 더 가볍다.

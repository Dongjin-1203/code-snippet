# code-snippet
내가 자주사용하는 코드들을 기록해두는 저장소

구조: `언어/세부주제/스니펫파일`

## 목차

## Python
### image
- [load_image](python/image/load_image.py) — PIL로 이미지 로드 (EXIF 회전 반영, 색상 모드 변환)
- [image_to_array](python/image/image_to_array.py) — PIL 이미지 ↔ NumPy 배열 변환 (정규화, HWC/CHW)

### langchain
- [basic_chatbot](python/langchain/basic_chatbot.py) — LangChain 1.x LCEL + OpenAI 기본 챗봇 (대화 기록, 스트리밍)
- [rag_agent/](python/langchain/rag_agent/) — 규칙 라우팅 + RAG 서브에이전트 + Qdrant RRF 하이브리드 검색 (create_agent)

## TypeScript
### react
- [design-system/](typescript/react/design-system/) — Figma 디자인 시스템 토큰(CSS 변수) + 기본 컴포넌트 5개 (버튼·입력창·모달·카드·표, Next.js)

<!-- 언어 → 세부주제 → 스니펫 순서로 추가. 형식:
## Python
### data-processing
- [fill_missing_values](python/data-processing/fill_missing_values.py) — 컬럼 타입별 결측치 채우기
-->

"""
용도: 질문이 문서와 관련 있는지 규칙(키워드, 정규식)으로 판단한다.
의존성: 없음 (표준 라이브러리)
사용 예:
    is_document_question("3장 환불 규정 알려줘")   # True
    is_document_question("오늘 점심 뭐 먹지?")      # False
출처: -
"""
import re

# 문서 관련 질문으로 볼 키워드. 인덱싱한 문서의 주제어를 추가해 쓴다.
DOC_KEYWORDS = [
    "문서",
    "자료",
    "매뉴얼",
    "규정",
    "가이드",
    "보고서",
    "챕터",
    "출처",
    "근거",
]

# 페이지, 장, 절을 가리키는 표현 (예: "12페이지", "3장", "p.5", "chapter 2").
DOC_PATTERNS = [
    re.compile(r"\d+\s*(?:페이지|쪽|장|절)"),
    re.compile(r"\bp\.?\s*\d+", re.IGNORECASE),
    re.compile(r"\bchapter\s*\d+", re.IGNORECASE),
]


def is_document_question(question: str) -> bool:
    """질문에 문서 관련 키워드나 패턴이 있으면 True를 반환한다.

    Args:
        question: 사용자 질문.

    Returns:
        문서 검색이 필요한 질문이면 True.
    """
    text = question.lower()
    if any(keyword.lower() in text for keyword in DOC_KEYWORDS):
        return True
    return any(pattern.search(question) for pattern in DOC_PATTERNS)


if __name__ == "__main__":
    for q in ["3장 환불 규정 알려줘", "매뉴얼에 설치 방법 있어?", "오늘 점심 뭐 먹지?"]:
        print(f"{is_document_question(q)!s:5}  {q}")

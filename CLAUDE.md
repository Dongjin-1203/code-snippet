# CLAUDE.md

자주 쓰는 코드 스니펫을 모아두는 개인 레퍼런스 저장소. 개발할 때 직접 찾아보거나 AI에게 참고 자료로 주는 용도다. 앱이나 라이브러리가 아니므로 빌드, 패키징, 테스트, CI 설정을 추가하지 않는다. 동작 검증용 테스트 코드도 만들지 않는다.

## 디렉터리 구조

`언어/세부주제/스니펫파일` 3단계로 고정한다.

```
python/
  data-processing/
    fill_missing_values.py
  file-io/
  api/
bash/
  git/
  docker/
sql/
  window-functions/
```

- 1단계 = 언어 또는 도구(`python`, `bash`, `sql`, `javascript`, `git`, `docker` …). 소문자.
  - Git, Docker 같은 도구는 셸 명령이라도 `bash/` 아래가 아닌 별도 1단계 폴더(`git/`, `docker/`)에 둔다.
  - 코드가 아닌 설정 파일(`.gitignore` 템플릿, `pyproject.toml`, 에디터 설정 등)은 `config/<세부주제>/`에 둔다.
- 2단계 = 세부 주제. 소문자 `kebab-case`. 기존 주제에 맞으면 새로 만들지 말고 거기에 넣는다.
- 3단계 = 스니펫 파일. 파일 하나에 기능 하나. 이름만 보고 무엇을 하는지 알 수 있게 짓는다.
  - 파일명은 그 언어의 관례를 따른다 (Python은 `snake_case.py`, 그 외는 `kebab-case`).
- 이보다 깊게 중첩하지 않는다. 단, 파일 여러 개가 한 세트인 스니펫(예: FastAPI 앱 뼈대)은 `언어/세부주제/스니펫이름/` 폴더로 묶고, 그 안에 `README.md`로 용도와 파일 구성을 적는다.

## 스니펫 파일 규칙

파일 맨 위에 그 언어의 주석 문법으로 헤더를 단다.

```python
"""
용도: DataFrame의 결측치를 컬럼 타입별로 채운다.
의존성: pandas>=2.0
사용 예:
    df = fill_missing(df)
출처: (참고한 URL이 있으면)
"""
```

- 붙여넣어 바로 쓸 수 있게 혼자 동작하는 형태로 쓴다. Python이면 `if __name__ == "__main__":` 아래에 짧은 실행 예시를 둔다.
- API 키, 토큰, 실제 경로, 개인정보는 넣지 않는다. `YOUR_API_KEY`, `/path/to/file` 같은 자리표시자를 쓴다.
- 의존성은 헤더에만 적는다. 레포 전체 `requirements.txt`나 `package.json`은 만들지 않는다.
- 주석과 설명은 한국어로 쓴다. 식별자는 영어로 쓴다.

## Python 작성 규칙

### 버전

- 기준은 Python 3.12. 최소 3.10에서 돌아가야 한다.
- 3.10 문법(`match`, `X | Y` 타입 힌트 등)은 자유롭게 쓴다.
- 3.11 이상에서만 되는 기능(`tomllib`, `ExceptionGroup`, `Self` 등)을 쓰면 헤더의 의존성 칸에 `Python>=3.11`처럼 적는다.

### 파일 템플릿

```python
"""
용도: JSON 파일을 읽어 dict로 반환한다.
의존성: 없음 (표준 라이브러리)
사용 예:
    data = load_json("config.json")
출처: -
"""
import json
from pathlib import Path

DEFAULT_ENCODING = "utf-8"


def load_json(path: str | Path, encoding: str = DEFAULT_ENCODING) -> dict:
    """JSON 파일을 읽어 dict로 반환한다.

    Args:
        path: 읽을 파일 경로.
        encoding: 파일 인코딩.

    Returns:
        파싱된 JSON 객체.

    Raises:
        FileNotFoundError: 파일이 없을 때.
    """
    with open(path, encoding=encoding) as f:
        return json.load(f)


if __name__ == "__main__":
    print(load_json("/path/to/file.json"))
```

순서: 헤더 docstring → import → 상수 → 함수/클래스 → `if __name__ == "__main__":` 예시.

### 규칙

- **타입 힌트**: 모든 함수의 인자와 반환값에 붙인다. 3.10 문법(`list[str]`, `dict[str, int]`, `X | None`)을 쓰고 `typing.Optional`, `List`, `Dict`는 쓰지 않는다.
- **Docstring**: Google 스타일(`Args` / `Returns` / `Raises`), 내용은 한국어. 공개 함수에는 필수이고, `_`로 시작하는 내부 헬퍼는 한 줄 요약이면 된다.
- **스타일**: PEP 8, 한 줄 최대 88자, 문자열은 큰따옴표. 포매터·린터 설정 파일은 레포에 두지 않는다.
- **import**: 표준 라이브러리 → 서드파티 → 로컬 순으로 묶고 그룹 사이에 빈 줄을 둔다. `import *`는 쓰지 않는다.
- **출력**: 함수는 값을 반환한다. `print`는 `__main__` 예시에서만 쓴다. `logging`은 로깅 자체가 주제인 스니펫에서만 쓴다.
- **함수 vs 클래스**: 함수를 우선한다. 상태를 들고 있어야 할 때만 클래스를 쓰고, 데이터 묶음은 `@dataclass`로 만든다.
- **관용 표현**: 경로는 `pathlib`, 문자열 조립은 f-string을 쓴다. 파일을 열 때는 `encoding`을 반드시 명시한다 (Windows 기본 인코딩 문제 방지).
- **예외 처리**: `except:`나 `except Exception: pass`처럼 실패를 숨기지 않는다. 잡을 예외를 구체적으로 적는다.
- **설정값과 비밀값**: 바꿔 쓸 값은 파일 상단 대문자 상수로 둔다. API 키 같은 비밀값은 `os.environ["API_KEY"]`로 읽는다.
- **비동기**: `async` 스니펫은 `__main__`에서 `asyncio.run(main())`으로 실행 예시를 보여준다.

## 스니펫 추가/수정 절차

1. 같은 기능의 스니펫이 이미 있는지 검색한다. 있으면 새 파일을 만들지 말고 기존 파일을 고친다.
2. `언어/세부주제/`를 고른다. 맞는 주제가 없을 때만 새 디렉터리를 만든다.
3. 헤더를 붙이고 받은 코드를 다듬는다. 받은 코드의 동작을 바꾸거나 불필요하게 추상화하지 않는다.
4. `README.md`의 목차에 한 줄을 추가하거나 고친다 (스니펫을 지울 때도 목차에서 뺀다).

## README 목차 형식

```markdown
## Python
### data-processing
- [fill_missing_values](python/data-processing/fill_missing_values.py) — 컬럼 타입별 결측치 채우기
```

언어 → 세부주제 → 스니펫 순서이며, 각 항목은 한 줄 설명을 붙인 링크로 쓴다.

## 커밋 메시지

`<add|update|remove>(<언어>/<세부주제>): <한 줄 설명>`

예: `add(python/data-processing): 결측치 채우기 스니펫`

## 커밋과 push

- 커밋하면 따로 묻지 않고 바로 현재 브랜치를 `origin`에 push한다 (`git push -u origin HEAD`).
- force push는 하지 않는다. push가 거절되면 멈추고 사용자에게 알린다.

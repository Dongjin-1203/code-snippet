# AGENTS.md

자주 쓰는 코드 스니펫을 모아두는 개인 레퍼런스 저장소다. 개발할 때 직접 찾아보거나 AI에게 참고 자료로 주는 용도다. 앱이나 라이브러리가 아니므로 빌드·패키징 설정과 스니펫별 테스트 코드는 추가하지 않는다. 품질 확인은 레포 수준 최소 CI(`.github/workflows/ci.yml`: 린트 + 문법 컴파일 + 임포트 스모크) 하나로만 한다.

## 디렉터리 구조

`언어/세부주제/스니펫파일` 3단계로 고정한다.

```
python/
  image/
    load_image.py
    image_to_array.py
  langchain/
    basic_chatbot.py
    rag_agent/            # 파일 여러 개가 한 세트인 스니펫 (README.md 포함)
.github/workflows/ci.yml  # 최소 CI
AGENTS.md                 # 에이전트 공용 지침 (이 문서)
CLAUDE.md                 # @AGENTS.md + Claude 전용 내용
README.md                 # 스니펫 목차
```

- 1단계 = 언어 또는 도구(`python`, `bash`, `sql`, `javascript`, `git`, `docker` …). 소문자.
  - Git, Docker 같은 도구는 셸 명령이라도 `bash/` 아래가 아닌 별도 1단계 폴더(`git/`, `docker/`)에 둔다.
  - 코드가 아닌 설정 파일(`.gitignore` 템플릿, `pyproject.toml`, 에디터 설정 등)은 `config/<세부주제>/`에 둔다.
- 2단계 = 세부 주제. 소문자 `kebab-case`. 기존 주제에 맞으면 새로 만들지 말고 거기에 넣는다.
- 3단계 = 스니펫 파일. 파일 하나에 기능 하나. 이름만 보고 무엇을 하는지 알 수 있게 짓는다.
  - 파일명은 그 언어의 관례를 따른다 (Python은 `snake_case.py`, 그 외는 `kebab-case`).
- 이보다 깊게 중첩하지 않는다. 단, 파일 여러 개가 한 세트인 스니펫(예: FastAPI 앱 뼈대)은 `언어/세부주제/스니펫이름/` 폴더로 묶고, 그 안에 `README.md`로 용도와 파일 구성을 적는다.

## 설치·실행·검사 명령

레포 전체 의존성 파일(`requirements.txt`, `pyproject.toml`, `package.json`)은 없다. 각 스니펫의 의존성은 파일 헤더의 `의존성:` 칸에 있다. 아래 명령은 `uv`(uvx 포함)를 기준으로 하며, 2026-12-14에 Windows + uv 환경(Python 3.10.14, 3.12.3)에서 아래 블록의 명령을 그대로 실행해 모두 종료 코드 0을 확인했다.

```bash
# 스니펫 실행 예시: 헤더의 의존성을 그때그때 붙이고, 임시 폴더에 만든 합성 이미지로
# 이미지 스니펫 두 개의 함수를 실제로 호출한다 (레포에 샘플 이미지는 두지 않는다)
uv run --no-project --with pillow --with numpy python -c "
import runpy, tempfile
from pathlib import Path
from PIL import Image
path = Path(tempfile.mkdtemp()) / 'sample.png'
Image.new('RGB', (64, 48), 'red').save(path)
load = runpy.run_path('python/image/load_image.py', run_name='example')
conv = runpy.run_path('python/image/image_to_array.py', run_name='example')
img = load['load_image'](path)
x = conv['image_to_array'](img, normalize=True, channels_first=True)
print(img.size, img.mode, x.shape, x.dtype, conv['array_to_image'](x, channels_first=True).size)
"

# 린트 (CI와 동일. 린터 설정 파일을 두지 않으므로 옵션은 명령 인자로 준다)
uvx ruff check --select E4,E7,E9,F,W,UP,I --target-version py310 \
  --config "lint.isort.known-local-folder=['router','vectorstore']" .

# 문법 검사: 최소 지원 버전 3.10에서 전체 컴파일
uv run --no-project --python 3.10 python -m compileall -q python

# 임포트 스모크: 가벼운 의존성만 쓰는 스니펫을 import만 해 본다 (__main__ 예시는 실행하지 않음)
uv run --no-project --python 3.10 --with pillow --with numpy python -c "import runpy; [runpy.run_path(p, run_name='smoke') for p in ['python/image/load_image.py', 'python/image/image_to_array.py', 'python/langchain/rag_agent/router.py']]"
```

- `uv`가 없으면 `pip install ruff pillow numpy` 후 `ruff check …`, `python -m compileall -q python`으로 같은 검사를 할 수 있다.
- 테스트 프레임워크(pytest 등)는 쓰지 않는다. 위 스모크가 테스트 역할을 한다.
- 스니펫 파일을 직접 실행(`python python/image/load_image.py`)하면 `__main__` 예시가 자리표시자 경로(`/path/to/image.jpg`)를 열어 `FileNotFoundError`로 종료 코드 1이 난다. 직접 실행하려면 경로를 실제 파일로 바꾼다. 위 실행 예시와 임포트 스모크는 `__main__`을 실행하지 않는다.
- CI 임포트 스모크 대상: `python/image/load_image.py`, `python/image/image_to_array.py`, `python/langchain/rag_agent/router.py`(표준 라이브러리만 사용). 목록은 `.github/workflows/ci.yml`의 `SMOKE`와 같다.
- CI에서 import하지 않는 것: 외부 의존성(langchain·qdrant·fastembed 등)이 있는 `python/langchain/basic_chatbot.py`, `python/langchain/rag_agent/agent.py`, `python/langchain/rag_agent/vectorstore.py`. 이들은 문법 컴파일과 린트만 받는다.
- 이와 별도로 실제 API 호출(`OPENAI_API_KEY` 필요), GPU·대용량 데이터·학습이 필요한 실행은 CI에서 하지 않는다.
- 새 스니펫이 가벼운 의존성(표준 라이브러리, pillow, numpy 수준)만 쓰면 CI의 임포트 스모크 목록에 경로를 추가한다.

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

- 기준은 Python 3.12. 최소 3.10에서 돌아가야 한다 (CI가 3.10과 3.12에서 컴파일한다).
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
- **스타일**: PEP 8, 한 줄 최대 88자, 문자열은 큰따옴표. 포매터·린터 설정 파일(`ruff.toml`, `pyproject.toml`의 `[tool.*]` 등)은 레포에 두지 않는다. 린트 옵션은 CI 명령 인자로만 관리한다.
- **import**: 표준 라이브러리 → 서드파티 → 로컬 순으로 묶고 그룹 사이에 빈 줄을 둔다. `import *`는 쓰지 않는다.
- **출력**: 함수는 값을 반환한다. `print`는 `__main__` 예시에서만 쓴다. `logging`은 로깅 자체가 주제인 스니펫에서만 쓴다.
- **함수 vs 클래스**: 함수를 우선한다. 상태를 들고 있어야 할 때만 클래스를 쓰고, 데이터 묶음은 `@dataclass`로 만든다.
- **관용 표현**: 경로는 `pathlib`, 문자열 조립은 f-string을 쓴다. 파일을 열 때는 `encoding`을 반드시 명시한다 (Windows 기본 인코딩 문제 방지).
- **예외 처리**: `except:`나 `except Exception: pass`처럼 실패를 숨기지 않는다. 잡을 예외를 구체적으로 적는다.
- **설정값과 비밀값**: 바꿔 쓸 값은 파일 상단 대문자 상수로 둔다. API 키 같은 비밀값은 `os.environ["API_KEY"]`로 읽는다.
- **비동기**: `async` 스니펫은 `__main__`에서 `asyncio.run(main())`으로 실행 예시를 보여준다.

현재 CI 린트는 기존 코드가 통과하는 수준(`E4,E7,E9,F,W,UP,I`)으로 시작했다. 한 줄 88자(`E501`)와 `ruff format`은 기존 스니펫 일부가 아직 맞지 않아 CI에서 강제하지 않는다. 새로 쓰는 코드는 이 규칙을 지킨다.

## 금지사항

- 비밀값(API 키, 토큰, 비밀번호), `.env` 파일, 실제 경로·개인정보를 커밋하지 않는다. `.env`는 읽거나 복사하지도 않는다.
- 대용량 산출물을 커밋하지 않는다: 모델 체크포인트·가중치(`*.ckpt`, `*.pt`, `*.pth`, `*.safetensors`), 벡터 DB 데이터(`qdrant_data/`), 데이터셋, 이미지·PDF 샘플, 빌드 결과물, `__pycache__/`.
- 레포 전체 의존성 파일, 빌드·패키징 설정, 포매터·린터 설정 파일, 스니펫별 테스트 파일을 추가하지 않는다.
- 린트 오류를 없애려고 규칙을 끄거나 `# noqa`를 남발하지 않는다.
- 받은 스니펫의 동작을 바꾸거나 불필요하게 추상화하지 않는다.
- force push 하지 않는다.

## 스니펫 추가/수정 절차

1. 같은 기능의 스니펫이 이미 있는지 검색한다. 있으면 새 파일을 만들지 말고 기존 파일을 고친다.
2. `언어/세부주제/`를 고른다. 맞는 주제가 없을 때만 새 디렉터리를 만든다.
3. 헤더를 붙이고 받은 코드를 다듬는다. 받은 코드의 동작을 바꾸거나 불필요하게 추상화하지 않는다.
4. `README.md`의 목차에 한 줄을 추가하거나 고친다 (스니펫을 지울 때도 목차에서 뺀다).

## 작업 완료 전 검증 절차

1. 위 "설치·실행·검사 명령"의 린트, 3.10 컴파일, 임포트 스모크를 실행해 모두 종료 코드 0인지 확인한다.
2. 가벼운 스니펫을 추가했다면 CI 임포트 스모크 목록에 넣었는지 확인한다.
3. `README.md` 목차에 링크가 있고 경로가 실제 파일과 맞는지 확인한다.
4. `git status`와 `git diff`로 의도한 파일만 바뀌었는지, 비밀값·대용량 파일·`__pycache__`가 섞이지 않았는지 확인한다.
5. 실행하지 못한 검사가 있으면 이유와 함께 보고한다. 성공을 추측해서 보고하지 않는다.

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

스니펫이 아닌 문서·CI 변경은 `docs: …`, `ci: …`를 쓴다.

## 커밋과 push

- 커밋하면 따로 묻지 않고 바로 현재 브랜치를 `origin`에 push한다 (`git push -u origin HEAD`).
- force push는 하지 않는다. push가 거절되면 멈추고 사용자에게 알린다.

## PR 규칙

- `main`에 직접 커밋하지 않고 브랜치에서 작업해 PR을 연다. 머지는 사용자가 한다.
- PR 하나에는 한 가지 목적만 담는다.
- PR 설명에는 다음을 쓴다.
  - **목적**: 왜 바꾸는지.
  - **변경 사항**: 바뀐 파일과 내용.
  - **검증 명령과 결과**: 실제로 실행한 명령과 종료 코드·출력 요약.
  - **미실행 검사와 이유**: 돌리지 못한 검사(예: API 키가 필요한 실행)와 그 이유.
- CI가 통과해야 머지 대상이 된다. 실패하면 원인을 고치고 다시 push한다.
- 작성자의 자기 검사는 독립 검수가 아니다. 검수는 작성에 참여하지 않은 별도 세션이 한다.

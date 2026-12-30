# Python 프로젝트 구성

AI 기술을 공부하면서 함께 알게 된 Python 내용을 따로 모아둔 문서입니다 :)

## 폴더 구조
입구와 로직을 나눠 두면, 나중에 웹 API나 MCP 서버를 붙일 때 입구만 새로 만들면 됩니다.

| 위치 | 역할 |
|---|---|
| `main.py` | 진입점. Spring의 controllers 자리 (웹이면 보통 `api/`, `routers/`) |
| `config.py` | 설정값 |
| `schemas.py` | 입출력 형태 (Pydantic) |
| `services/` | 핵심 로직 |
| `repositories/` | 데이터 읽기·쓰기 |
| `utils.py` | 어디서든 쓰는 작은 도우미 함수 |
| `tests/` | 테스트 |

설정 파일의 위치는 프레임워크마다 다릅니다. FastAPI 공식 템플릿은 `app/core/config.py`, Django는 `settings.py`, Flask는 `config.py`를 씁니다. 작은 프로젝트라면 `app/` 바로 아래에 두어도 충분합니다.

## 패키지와 실행
- **`__init__.py`**: 폴더가 패키지라는 표시입니다. Python 3.3부터는 없어도 import되지만, 같은 이름의 폴더와 섞이는 것을 막고 도구가 패키지 범위를 알 수 있게 넣습니다.
- **`python -m app.main`**: 파일을 직접 실행하면 `app`을 찾지 못할 수 있어서 모듈로 실행합니다.

## 경로 다루기 (pathlib)
경로를 글자로 이어 붙이지 않고 `Path`로 다루면, 운영체제마다 다른 구분자(`\`, `/`)를 신경 쓰지 않아도 됩니다.

| 쓰는 법 | 하는 일 |
|---|---|
| `Path(__file__)` | 지금 이 코드가 적힌 파일의 위치 |
| `folder / "a.md"` | 경로 이어 붙이기 |
| `path.parent` | 파일이 들어 있는 폴더 (한 번 더 붙이면 그 위 폴더) |
| `path.name` | 파일이나 폴더의 이름 |
| `path.resolve()` | `..`을 풀어낸 실제 절대 경로 |
| `path.is_file()` | 파일이 있는지 |
| `path.is_relative_to(folder)` | `folder` 안쪽인지 (Python 3.9부터) |
| `folder.glob("*/a.md")` | 바로 아래 폴더마다 `a.md` 찾기 |
| `path.read_text(encoding="utf-8")` | 내용 읽기. Windows에서는 `encoding`을 빼면 한글이 깨질 수 있음 |

`"data/a.csv"` 같은 상대 경로는 **프로그램을 실행한 폴더**가 기준이라 실행 위치에 따라 못 찾을 수 있습니다. `Path(__file__).resolve().parent`에서 시작하면 어디서 실행해도 같은 곳을 가리킵니다.

**`is_relative_to`: 이 폴더 안에 있나?**

`A.is_relative_to(B)`는 A가 B 안쪽이면 `True`, 아니면 `False`입니다. 밖일 때 막으려면 앞에 `not`을 붙입니다.

```python
folder = Path("/app/skills")

Path("/app/skills/note.md").is_relative_to(folder)      # True
Path("/app/main.py").is_relative_to(folder)             # False
Path("/app/skills-old/note.md").is_relative_to(folder)  # False
```

세 번째처럼 이름이 비슷한 폴더도 구분합니다. 글자로 비교하는 `startswith`였다면 안쪽으로 잘못 봤을 경우입니다. 실제로 파일이 있는지는 확인하지 않으므로, 그건 `is_file()`로 따로 봅니다.

**정해 둔 폴더 밖을 읽지 못하게 막기**

사용자나 AI 모델이 정한 경로를 그대로 열면, `../../.env`처럼 폴더 밖의 파일까지 읽힐 수 있습니다. 그래서 읽기 **전에** 실제 경로가 안쪽인지 확인합니다.

```python
base = Path("docs").resolve()
target = (base / user_input).resolve()

if not target.is_relative_to(base):
    ...  # 폴더 밖이므로 읽지 않는다
```

- `is_relative_to`는 글자만 비교하고 `..`을 풀지 않습니다. `resolve()`를 빼면 `docs/../.env`도 안쪽으로 보여서 통과합니다.
- `/` 뒤에 절대 경로가 오면 앞의 폴더는 무시됩니다. 이 경우도 위의 확인으로 걸러집니다.

## 테스트 (pytest)
- `test_`로 시작하는 파일과 함수를 찾아 대신 호출합니다. 그래서 함수를 실행하는 코드가 따로 없어도 됩니다.
- `tmp_path` 같은 인자도 이름을 보고 알아서 넣어 줍니다(fixture).

## 반올림
- `round()`는 사사오입이 아니라 은행가 반올림이라 `round(2.5)`는 2입니다.
- 사사오입이 필요하면 `decimal`의 `ROUND_HALF_UP`을 씁니다.
- 반올림은 표시할 때만 하고, 비교나 판단에는 원래 값을 씁니다.

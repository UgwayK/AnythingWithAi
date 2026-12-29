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

## 테스트 (pytest)
- `test_`로 시작하는 파일과 함수를 찾아 대신 호출합니다. 그래서 함수를 실행하는 코드가 따로 없어도 됩니다.
- `tmp_path` 같은 인자도 이름을 보고 알아서 넣어 줍니다(fixture).

## 반올림
- `round()`는 사사오입이 아니라 은행가 반올림이라 `round(2.5)`는 2입니다.
- 사사오입이 필요하면 `decimal`의 `ROUND_HALF_UP`을 씁니다.
- 반올림은 표시할 때만 하고, 비교나 판단에는 원래 값을 씁니다.

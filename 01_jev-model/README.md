# 01. 리뷰-별점 일치도 확인 서비스 (TypeSafe Jev)

> 토이 프로젝트: 리뷰 내용과 별점이 실제로 맞는지 Jev로 판단합니다.
> 예) 리뷰 이벤트 때문에 별점 5개를 줬지만 내용은 불만인 경우,
>     해외 숙소에 별점 5개를 주고 "절대 가지 마세요!!"라고 쓴 경우

## 서비스 명세
- **입력**: 리뷰 CSV (`id, stars, text`) → [data/reviews.csv](data/reviews.csv)
- **출력**: 리뷰별 판단 결과 (`is_mismatch`, `reason`, `details`) → 콘솔 출력, `output/results.csv`
- **핵심 함수**: `check_review(client, review) -> CheckResult`
  나중에 미니 웹이나 MCP 서버에서 이 함수만 불러 쓰면 되도록 만듭니다.

## 구조
```
01_jev-model/
├── app/
│   ├── main.py                        ✅ 진입점 (controller 역할): CSV 읽기 → 판단 → 출력·저장
│   ├── config.py                      ✅ 설정값 (모델 이름, 경로, 판단 기준값)
│   ├── schemas.py                     ✅ 입출력 형태 (Review, CheckResult — Pydantic)
│   ├── services/
│   │   ├── questions.py               ✏️ 직접 작성: Jev 질문 정의
│   │   └── review_checker.py          ✏️ 직접 작성: 판단 로직 check_review()
│   └── repositories/
│       └── review_repository.py       ✅ CSV 읽기·쓰기
├── tests/                             ✅ 테스트 (uv run pytest)
├── data/reviews.csv                   ✅ 샘플 리뷰 (자유롭게 추가)
└── output/                            실행 결과 (git에 올라가지 않음)
```
✅ 완성된 뼈대 · ✏️ 직접 작성할 부분

| 층 | 하는 일 | 다른 층과의 관계 |
|---|---|---|
| `main.py` (controller) | 입력을 받아 서비스를 부르고 결과를 보여 줌 | 나중에 웹을 붙이면 `app/api/`가 이 역할을 맡음 |
| `services/` | 비즈니스 로직 (Jev 판단) | 입출력 방식(CSV, 웹)을 몰라도 됨 |
| `repositories/` | 데이터 읽기·쓰기 | CSV를 DB로 바꿔도 이 층만 수정 |
| `schemas.py` | 층 사이에 주고받는 데이터 형태 | 모든 층이 공유 |

## 실행하기
```powershell
cd 01_jev-model
$env:TYPESAFE_API_KEY = "발급받은_키"
uv run python -m app.main      # 서비스 실행
uv run pytest                  # 테스트 (API 키 없이도 동작)
```
`check_review()`를 구현하기 전에는 `NotImplementedError`가 납니다. 정상입니다.

## 진행 단계
- [ ] 1. `questions.py`: 질문 1개로 시작 (예: 글만 보고 매긴 점수) → `checker.py`에서 호출하고 결과를 `details`에 담아 출력해 보기
- [ ] 2. 실제 별점과 비교해 `is_mismatch` 판단하기 (어디까지 Jev, 어디부터 코드?)
- [ ] 3. 질문 추가: "가지 마세요" 같은 경고 여부, 불일치 이유
- [ ] 4. 별점을 state에 넣을 때와 뺄 때 결과 비교해 보기
- [ ] 5. confidence가 낮은 판단을 처리하기 (예: "확인 필요")
- [ ] 6. 샘플 리뷰를 늘려 잘 맞는지와 틀리는 경우 관찰하기 (→ model-jaggedness 문서)

## Jev 핵심 개념
- **State**: 판단할 입력 (문자열, 구조화된 객체, 이미지)
- **Question 타입**: `choice`(하나 고르기) · `score`(단계 평가) · `noul`(참일 확률 0~1) · `box`(이미지 위치)
- **Confidence**: 답을 믿고 행동해도 되는지 알려 주는 값 (probability와 다름)
- 질문은 원자 단위로 잘게 나누고, 결과는 코드에서 조합하는 것이 권장됩니다 (질문들은 병렬로 평가됩니다).
- API 키: https://console.typesafe.ai/keys · Playground: https://console.typesafe.ai/playground

## 참고 문서
- https://docs.typesafe.ai/introduction/quickstart
- https://docs.typesafe.ai/primitives
- https://docs.typesafe.ai/confidence
- https://docs.typesafe.ai/patterns
- https://docs.typesafe.ai/model-jaggedness (알려진 한계)

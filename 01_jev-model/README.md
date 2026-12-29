# 01. Jev — 판단 모델로 리뷰-별점 일치도 확인하기

[TypeSafe](https://docs.typesafe.ai/introduction)의 Jev는 글을 생성하지 않고 **판단만 하는 모델**(System One)입니다. 판단할 대상(state)과 타입이 정해진 질문을 보내면, 파싱할 필요 없이 타입이 있는 값과 확률을 돌려줍니다.

## 배운 것

### 질문 타입 고르기
| 타입 | 묻는 것 | 돌려주는 값 | 이럴 때 |
|---|---|---|---|
| Choice | 선택지 중 하나 | `choice`, `probabilities`, `confidence` | 답이 정확히 하나일 때 |
| Score | 순서가 있는 단계 | `score`(실수), `probabilities`, `legend`, `confidence` | 정도를 매길 때 |
| Noul | 이 문장이 참인가 | `noul`(0~1) | 예/아니오일 때 |

- 답이 여러 개일 수 있으면(예: 리뷰가 다루는 주제들) Choice 하나 대신 **항목마다 Noul**을 씁니다. Choice의 확률은 합이 1이라 "각각 해당하는가"를 알려 주지 않습니다.
- `questions.py`는 시스템 프롬프트가 아닙니다. 질문마다 지시문과 답의 형태를 함께 가진 **설문지**에 가깝습니다.

### Noul 작성법
- 문서 지침: 높은 값이 "예"가 되도록, 한 Noul에 질문 하나, 예와 아니오의 경계를 분명하게. 부정형은 성능이 떨어집니다. ([Noul](https://docs.typesafe.ai/primitives/noul), [Model jaggedness](https://docs.typesafe.ai/model-jaggedness))
- 평서문(`"The reviewer is satisfied."`)으로 쓰면 이 지침을 지키기 쉽습니다. 문서의 규칙이 아니라 추론이라, 질문형과 비교 실험이 필요합니다.

### Score 값 해석
- `score`는 단계 번호(0부터)의 실수 값입니다. 단계별 확률의 기댓값으로 보입니다 (추정).
- 숫자 비교에는 실수 그대로 쓰고, 단계 이름이 필요하면 `probabilities`에서 확률이 가장 높은 단계를 고릅니다. 반올림하면 확률이 양 끝으로 갈린 경우에 엉뚱한 중간 단계가 나옵니다.

### 호출 구조
- 한 호출에 질문 여러 개를 넣으면 같은 state에 **각각 독립적으로** 적용됩니다. 질문끼리 서로의 답을 모르고, 질문이 늘어도 호출은 한 번입니다.
- **멀티턴은 없습니다.** 매 호출이 독립이라, 여러 단계가 필요하면 코드가 호출을 이어 붙입니다. 대화 자체를 판단하려면 대화 기록을 state에 통째로 넣습니다.
- state에 dict를 넘기면 SDK가 JSON 객체 그대로 전송합니다. 키 이름이 의미를 전달하므로 `star_rating`처럼 알아볼 수 있게 짓습니다.

### 질문 언어
- 커뮤니티 평가 한 건([jev-calibration-audit](https://github.com/jujumilk3/jev-calibration-audit/blob/main/FINDINGS.md))에서는 질문을 영어로 쓰든 한국어로 쓰든 정확도가 같았습니다. 정확도를 가른 것은 내용(state)의 언어였습니다.
- 그래서 질문은 영어로 쓰고 한국어 설명은 주석으로 달았습니다. 비교용 한국어 질문 세트(`_KO`)도 남겨 두었습니다.

## 만든 것

### 리뷰-별점 일치도 확인
별점과 리뷰 내용이 어긋나는 리뷰를 찾고 이유를 분류합니다. 판단은 Jev가, 비교와 결정은 코드가 맡습니다.

<img src="docs/review_check_flow.png" alt="리뷰-별점 일치도 판단 흐름" width="520">

- 1차 호출에서는 **별점을 숨깁니다.** 별점을 보여 주면 판단이 별점에 끌려갈 수 있기 때문입니다.
- 2차 호출은 불일치일 때만 합니다. 이때는 별점과 글을 함께 보내 이유를 묻습니다.
- 2차에서 `consistent`(사실은 일치)가 나오면 1차 판단 기준을 조정하라는 신호로 따로 표시합니다.

실행 결과 (샘플 리뷰 8건, 직접 만든 예시, 2026-12-29):

| 리뷰 | 별점 → 글 기준 | 판단 |
|---|---|---|
| R1 이벤트 참여용 별 5개 | 5 → 1.39 | 불일치 · 보상성 별점 |
| R2 "Do NOT stay here!!" | 5 → 1.03 | 불일치 · 별점 오입력 |
| R3 일본어 칭찬 | 5 → 4.95 | 일치 |
| R4 칭찬인데 별 1개 | 1 → 4.94 | 불일치 · 별점 오입력 |
| R5 "그냥 그랬다" | 2 → 2.64 | 일치 |
| R6 "최고의 서비스네요^^" (비꼬기) | 5 → 1.04 | 불일치 · 비꼬는 리뷰 |
| R7 영어 4점 리뷰 | 4 → 3.84 | 일치 |
| R8 적립금 받으려고 쓴 리뷰 | 5 → 2.75 | 불일치 · 보상성 별점 |

이 실행 뒤에 `is_satisfied` 지시문을 "장소에 만족한다"에서 "리뷰 대상을 전반적으로 긍정적으로 평가한다"로 바꿨습니다.

## 남은 실험
- [ ] 별점을 state에 넣을 때와 뺄 때 결과 비교
- [ ] Noul 평서문과 질문형 비교, 영어와 한국어 질문 비교 (답, confidence, `input_tokens`)
- [ ] confidence가 낮은 판단을 "확인 필요"로 처리

## 구조
```
01_jev-model/
├── app/
│   ├── main.py                    진입점: 서비스 선택 → 읽기 → 판단 → 출력·저장
│   ├── config.py                  설정값 (모델, 경로, 판단 기준값)
│   ├── schemas.py                 입출력 형태 (Pydantic)
│   ├── utils.py                   사사오입 반올림
│   ├── questions/                 Jev에게 보낼 질문 (서비스별 설문지)
│   │   └── review.py
│   ├── services/                  판단 로직
│   │   └── review_checker.py      check_review()
│   └── repositories/              데이터 읽기·쓰기
│       └── review_repository.py
├── tests/                         pytest (API 키 없이 동작)
├── data/                          샘플 리뷰
├── docs/                          흐름도
└── output/                        실행 결과 (git 제외)
```

## 실행
API 키는 `.env`에 넣습니다 (`.env.example` 참고, git 제외).
```powershell
cd 01_jev-model
uv run --env-file .env python -m app.main reviews    # 리뷰-별점 일치도
uv run pytest
```

## 참고 문서
- [Quick start](https://docs.typesafe.ai/introduction/quickstart) · [Primitives](https://docs.typesafe.ai/primitives) · [Confidence](https://docs.typesafe.ai/confidence) · [Patterns](https://docs.typesafe.ai/patterns) · [Model jaggedness](https://docs.typesafe.ai/model-jaggedness)
- API 키: [console.typesafe.ai/keys](https://console.typesafe.ai/keys) · [Playground](https://console.typesafe.ai/playground)

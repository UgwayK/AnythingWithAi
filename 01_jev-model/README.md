# 01. TypeSafe Jev (System One 모델)

Jev는 글을 생성하는 LLM이 아니라 **판단 모델**입니다. **state**(판단할 입력)와 타입이 있는 **question**을 보내면, 파싱할 필요 없이 타입이 있는 값, 확률, confidence를 돌려줍니다.

## 핵심 개념
- **State**: 판단할 입력 (문자열, 구조화된 객체, 이미지)
- **Question 타입(primitive)**: `choice`(하나 고르기) · `score`(단계 평가) · `noul`(참일 확률 0~1) · `box`(이미지 위치)
- **Confidence**: 답을 믿고 행동해도 되는지 알려주는 값 (probability와 다름)
- 질문은 원자 단위로 잘게 나누고, 결과는 코드에서 조합하는 것을 권장합니다 (질문들은 병렬로 평가됩니다).

## 호출 방법
- `POST https://api.typesafe.ai/v1/systemone`, 헤더 `Authorization: Bearer $TYPESAFE_API_KEY`
- 모델: `jev-latest`
- SDK: Python `pip install typesafe-sdk` / JS·TS `npm install @typesafe-ai/sdk`
- API 키: https://console.typesafe.ai/keys · Playground: https://console.typesafe.ai/playground

## 실행하기
```powershell
cd 01_jev-model
$env:TYPESAFE_API_KEY = "발급받은_키"
uv run python 파일이름.py
```

## 학습 체크리스트
- [ ] Introduction / Quick start 읽기
- [ ] Playground에서 choice, score, noul 각각 실행해 보기
- [ ] SDK로 Quick start 예제 (지원 티켓 라우팅) 재현하기
- [ ] Confidence 페이지를 읽고 confidence 기반 라우팅 실습하기

## 참고 문서
- https://docs.typesafe.ai/introduction
- https://docs.typesafe.ai/introduction/quickstart
- https://docs.typesafe.ai/primitives
- https://docs.typesafe.ai/confidence
- https://docs.typesafe.ai/patterns
- https://docs.typesafe.ai/model-jaggedness (알려진 한계)

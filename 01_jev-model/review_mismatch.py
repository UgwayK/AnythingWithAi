"""리뷰 내용과 별점이 실제로 맞는지 확인하기 (직접 작성 연습용)

목표
  - 리뷰 이벤트 때문에 별점 5개를 줬지만 내용은 불만인 경우
  - 해외 숙소에 별점 5개를 주고 "절대 가지 마세요!!"라고 쓴 경우
  같은 '별점-내용 불일치' 리뷰를 찾아낸다.

실행
  $env:TYPESAFE_API_KEY = "발급받은_키"
  uv run python review_mismatch.py
"""

# ─────────────────────────────────────────────────────────────────────────
# [참고] 호출 예제 (주석) — 필요한 부분을 골라 아래에 직접 작성해 보세요
# ─────────────────────────────────────────────────────────────────────────
#
# 1) 불러오기
# from typesafe_sdk import TypeSafeClient, Choice, Score, Noul, TypeSafeAPIError
#
# 2) 질문 정의 — dict의 키(ID)는 답을 꺼낼 때 그대로 씁니다
# questions = {
#     # Choice: 목록 중 하나 고르기  (criteria = {라벨: 설명})
#     "my_choice": Choice(
#         instructions="질문 문장",
#         criteria={"label_a": "A에 대한 설명", "label_b": "B에 대한 설명"},
#     ),
#     # Score: 순서가 있는 단계로 평가  (리스트 인덱스 0, 1, 2 ... 가 점수)
#     "my_score": Score(
#         instructions="질문 문장",
#         criteria=["0단계 설명", "1단계 설명", "2단계 설명"],
#     ),
#     # Noul: 이 문장이 참일 확률 (0~1)
#     "my_noul": Noul(instructions="참/거짓을 판단할 문장"),
# }
#
# 3) 호출 — state는 문자열 또는 dict 모두 가능
# with TypeSafeClient(model="jev-latest") as client:      # TYPESAFE_API_KEY를 읽음
#     response = client.system_one(state="판단할 텍스트", questions=questions)
#     # response = client.system_one(state={"key": "value", ...}, questions=questions)
#
# 4) 답 꺼내기
# c = response.choices["my_choice"]   # c.choice, c.confidence, c.probabilities
# s = response.scores["my_score"]     # s.score, s.confidence, s.legend, s.probabilities
# n = response.nouls["my_noul"]       # n.noul
# response.usage.input_tokens, response.usage.output_tokens
#
# 5) 오류 처리
# try:
#     ...
# except TypeSafeAPIError as error:
#     print(error.status, error.request_id)
#
# 6) Windows 콘솔에서 한글·일본어 출력 오류가 나면
# import sys; sys.stdout.reconfigure(encoding="utf-8")
#
# ─────────────────────────────────────────────────────────────────────────
# [생각해 볼 것]
#  - 별점을 state에 같이 넣을까, 빼고 글만 보여 줄까? 결과가 어떻게 달라질까?
#  - 어떤 타입(Choice / Score / Noul)이 어떤 판단에 어울릴까?
#  - 모델이 판단할 부분과 코드가 계산할 부분을 어떻게 나눌까?
# ─────────────────────────────────────────────────────────────────────────


# 샘플 리뷰 (stars = 사용자가 준 실제 별점). 자유롭게 추가·수정하세요.
REVIEWS = [
    {"id": "R1", "stars": 5,
     "text": "리뷰 이벤트 참여하려고 별 5개 줍니다. 솔직히 배송 2주 걸렸고 포장도 찢어져서 왔어요. 다시는 안 삽니다."},
    {"id": "R2", "stars": 5,
     "text": "Do NOT stay here!! Cockroaches in the bathroom and the front desk ignored us. Never again."},
    {"id": "R3", "stars": 5,
     "text": "部屋は清潔で、スタッフもとても親切でした。駅から近くて便利です。また泊まりたいです。"},
    {"id": "R4", "stars": 1,
     "text": "음식 정말 맛있고 사장님도 친절하세요! 재방문 의사 100%입니다."},
    {"id": "R5", "stars": 2,
     "text": "방은 좁고 소음이 좀 있었어요. 가격 생각하면 그냥 그랬습니다."},
    {"id": "R6", "stars": 5,
     "text": "와 정말 최고의 서비스네요^^ 한 시간 기다려서 식은 음식 받았습니다. 대단해요."},
]


def main() -> None:
    # TODO: 여기에 직접 작성해 보세요
    pass


if __name__ == "__main__":
    main()

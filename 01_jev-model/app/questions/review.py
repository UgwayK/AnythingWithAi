"""Jev에게 물어볼 질문 정의 (직접 작성).

─────────────────────────────────────────────────────────────────────────
[참고] 질문 정의 예제 — dict의 키(ID)는 답을 꺼낼 때 그대로 씁니다
─────────────────────────────────────────────────────────────────────────
from typesafe_sdk import Choice, Score, Noul

EXAMPLE_QUESTIONS = {
    # Choice: 목록 중 하나 고르기  (criteria = {라벨: 설명})
    "my_choice": Choice(
        instructions="질문 문장",
        criteria={"label_a": "A에 대한 설명", "label_b": "B에 대한 설명"},
    ),
    # Score: 순서가 있는 단계로 평가  (리스트 인덱스 0, 1, 2 ... 가 점수)
    "my_score": Score(
        instructions="질문 문장",
        criteria=["0단계 설명", "1단계 설명", "2단계 설명"],
    ),
    # Noul: 이 문장이 참일 확률 (0~1)
    "my_noul": Noul(instructions="참/거짓을 판단할 문장"),
}

[생각해 볼 것]
 - 어떤 판단에 Choice / Score / Noul 중 무엇이 어울릴까?
 - 질문은 원자 단위로 잘게 나누는 것이 권장됩니다. 한 질문에 여러 가지를 묻고 있지 않은가?
 - 질문 세트를 하나만 둘까, 상황별로 여러 개(예: 1차 판단용, 이유 분석용) 둘까?
─────────────────────────────────────────────────────────────────────────
"""

from typesafe_sdk import Choice, Noul, Score

# ═════════════════════════════════════════════════════════════════════════
# 별점-내용 일치도 확인용 질문 세트
# ═════════════════════════════════════════════════════════════════════════

# ── 첫 호출: 별점을 숨기고 리뷰 글만 state로 보냄 ──────────────────────
#   response = client.system_one(state=review.text, questions=REVIEW_CHECKER_QUESTIONS)
REVIEW_CHECKER_QUESTIONS = {
    # Score: 글만 보고 매긴 별점. 5단계 → 인덱스 0~4 이므로 코드에서 +1 해서 1~5로 사용
    # 리뷰 글만 보고 별점을 매긴다면 몇 점일까? (비꼬는 말투는 실제 뜻으로 해석)
    "text_rating": Score(
        instructions=(
            "Based only on the review text, what star rating would this review deserve? "
            "Read sarcasm as its real meaning."
        ),
        criteria=[
            "1 star: very dissatisfied",     # 1점 (가장 낮음)
            "2 stars: dissatisfied",         # 2점
            "3 stars: mixed or neutral",     # 3점
            "4 stars: satisfied",            # 4점
            "5 stars: very satisfied",       # 5점 (가장 높음)
        ],
    ),
    # Noul: "작성자가 리뷰 대상(장소·상품·음식·서비스 등)을 전반적으로 긍정적으로 평가한다"가 참일 확률
    #   대상을 '장소'로 한정하지 않아서 쇼핑몰·음식점 리뷰에도 그대로 쓸 수 있음
    #   '전반적으로': 장단점이 섞인 리뷰에서 일부 칭찬에 끌려가지 않도록
    "is_satisfied": Noul(
        instructions=(
            "Overall, the reviewer evaluates what they reviewed positively, "
            "whether it is a place, product, food, or service."
        ),
    ),
}

# ── 두 번째 호출: 불일치로 판단된 리뷰만, 별점 + 글을 함께 state로 보냄 ──
#   response = client.system_one(
#       state={"star_rating": ..., "review_text": ...},
#       questions=MISMATCH_REASON_QUESTIONS,
#   )
MISMATCH_REASON_QUESTIONS = {
    # Choice: 별점과 글이 어긋난 가장 유력한 이유 1개
    "mismatch_reason": Choice(
        # 별점과 리뷰 글이 어긋난 가장 유력한 이유는?
        instructions=(
            "The star rating and the review text seem to disagree. "
            "What is the most likely reason?"
        ),
        criteria={
            # 이벤트·적립금 등 보상 때문에 별점을 줌
            "incentive": "Gave the rating because of a review event, coupon, points, or other reward",
            # 칭찬처럼 보이지만 비꼬는 글
            "sarcasm": "The text sounds like praise but is actually sarcastic",
            # 별점을 잘못 누름
            "wrong_rating": "Probably clicked the wrong number of stars by mistake",
            # 별점과 글이 서로 다른 부분을 평가함
            "other_aspect": "The rating and the text are about different aspects of the experience",
            # 실제로는 별점과 글이 맞음 (안전장치)
            "consistent": "The rating and the text actually agree",
            # 이유를 알 수 없음
            "unclear": "No clear reason can be found",
        },
    ),
}
# 답 꺼내기:
#   response.scores["text_rating"].score            (+1 해서 1~5)
#   response.nouls["is_satisfied"].noul
#   response.choices["mismatch_reason"].choice

# ═════════════════════════════════════════════════════════════════════════
# 한국어 버전 (영어 버전과 결과 비교용)
#   질문 ID와 라벨(key)은 영어 버전과 똑같이 두고, 문장만 한국어로 바꿨습니다.
#   → 답 꺼내는 코드를 그대로 쓰고 questions 인자만 바꿔 넣으면 비교할 수 있습니다.
#   비교 포인트: 답(score/noul/choice), confidence, response.usage.input_tokens
# ═════════════════════════════════════════════════════════════════════════

REVIEW_CHECKER_QUESTIONS_KO = {
    "text_rating": Score(
        instructions=(
            "리뷰 글만 보고 판단할 때, 이 리뷰는 별점 몇 점에 해당하나요? "
            "비꼬는 말투는 실제 뜻으로 해석하세요."
        ),
        criteria=[
            "별 1개: 매우 불만족",
            "별 2개: 불만족",
            "별 3개: 보통 또는 장단점이 섞임",
            "별 4개: 만족",
            "별 5개: 매우 만족",
        ],
    ),
    "is_satisfied": Noul(
        instructions="작성자는 리뷰 대상(장소, 상품, 음식, 서비스 등)을 전반적으로 긍정적으로 평가한다.",
    ),
}

MISMATCH_REASON_QUESTIONS_KO = {
    "mismatch_reason": Choice(
        instructions="별점과 리뷰 글이 서로 맞지 않는 것 같습니다. 가장 유력한 이유는 무엇인가요?",
        criteria={
            "incentive": "리뷰 이벤트, 쿠폰, 적립금 등 보상 때문에 별점을 줌",
            "sarcasm": "칭찬처럼 보이지만 실제로는 비꼬는 글",
            "wrong_rating": "별점 개수를 실수로 잘못 누른 것으로 보임",
            "other_aspect": "별점과 글이 경험의 서로 다른 부분을 평가함",
            "consistent": "실제로는 별점과 글이 서로 맞음",
            "unclear": "뚜렷한 이유를 찾을 수 없음",
        },
    ),
}


# ═════════════════════════════════════════════════════════════════════════
# 라벨 → 한글 표시명 (저장·화면 표시용)
#   코드 안에서는 영어 라벨을 그대로 쓰고, 사람이 보는 곳에서만 이 표로 바꿉니다.
#   MISMATCH_REASON_QUESTIONS에 라벨을 추가하면 여기에도 함께 추가하세요.
# ═════════════════════════════════════════════════════════════════════════
MISMATCH_REASON_LABELS_KO = {
    "incentive": "보상성 별점",
    "sarcasm": "비꼬는 리뷰",
    "wrong_rating": "별점 오입력",
    "other_aspect": "다른 측면 평가",
    "consistent": "(사실상 일치) 1차 판단 기준 수정 필요",
    "unclear": "이유 불명",
}

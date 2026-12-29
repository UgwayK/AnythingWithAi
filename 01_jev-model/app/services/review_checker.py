"""리뷰 한 건의 별점-내용 일치 여부를 판단하는 핵심 로직 (직접 작성).

─────────────────────────────────────────────────────────────────────────
[참고] 호출과 답 꺼내기 예제
─────────────────────────────────────────────────────────────────────────
response = client.system_one(state="판단할 텍스트", questions=QUESTIONS)
# state는 dict도 가능: state={"star_rating": "5 out of 5", "review_text": "..."}

c = response.choices["my_choice"]   # c.choice, c.confidence, c.probabilities
s = response.scores["my_score"]     # s.score, s.confidence, s.legend, s.probabilities
n = response.nouls["my_noul"]       # n.noul
response.usage.input_tokens, response.usage.output_tokens

#   text_rating.score       → 0.0 ~ 4.0 (criteria 인덱스 기준 소수)
#   text_rating.confidence  → 이 점수를 얼마나 믿을 수 있는지
#   is_satisfied.noul       → 0.0 ~ 1.0 (만족한다가 참일 확률)

[생각해 볼 것]
 - 별점을 state에 같이 넣을까, 빼고 글만 보여 줄까? 결과가 어떻게 달라질까?
 - Jev가 판단할 부분과 코드가 계산할 부분을 어떻게 나눌까?
 - confidence가 낮을 때는 어떻게 처리할까?
─────────────────────────────────────────────────────────────────────────
"""

from typesafe_sdk import TypeSafeClient

from app.schemas import CheckResult, Review
from app.services.questions import REVIEW_CHECKER_QUESTIONS, MISMATCH_REASON_QUESTIONS
from app.config import HIGH_STAR_THRESHOLD, MISMATCH_GAP, SATISFIED_THRESHOLD
from app.utils import round_half_up


def check_review(client: TypeSafeClient, review: Review) -> CheckResult:
    """리뷰 한 건을 판단해 CheckResult로 돌려준다.

    client는 app/main.py에서 한 번 만들어 넘겨 줍니다 (리뷰마다 새로 만들지 않도록).
    """
    # ═══════════════════════════════════════════════════════════════════
    # 전체 흐름
    #   [1] 첫 호출 (별점 숨김)  →  [2] 값 꺼내기·변환  →  [3] 코드로 불일치 판단
    #   →  [4] 불일치면 두 번째 호출 (이유)  →  [5] CheckResult 만들어 반환
    # ═══════════════════════════════════════════════════════════════════

    review_txt = review.text
    review_id = review.id
    review_stars = review.stars

    # ── [1] 첫 호출: 별점은 빼고 리뷰 글만 state로 보낸다 ─────────────
    response = client.system_one(state=review_txt, questions=REVIEW_CHECKER_QUESTIONS)

    # ── [2] 답 꺼내기와 변환 ──────────────────────────────────────────
    text_rating = response.scores["text_rating"]
    score = text_rating.score + 1 # 실제 모델이 판단한 점수
    score_confidence = text_rating.confidence # 점수에 대한 신뢰도
    satisfied_prob = response.nouls["is_satisfied"].noul # 만족정도 

    # ── [3] 코드로 불일치 판단 (Jev 호출 없음) ─────────────────────────

    # [3-1] 차이 계산: 실제 별점 - 글 기준 별점
    #       +면 별점이 글보다 후함 (예: 이벤트용 별 5개), -면 별점이 박함
    #       예) gap = ...
    star_gap = review_stars - score


    # [3-2] 불일치 조건 정하기 (둘 중 하나라도 해당하면 불일치)
    #       조건 A: 차이의 절댓값이 MISMATCH_GAP 이상          (abs() 사용)
    #       조건 B: 별점은 높은데(예: 4 이상) 만족 확률이 낮음  (SATISFIED_THRESHOLD 미만)
    #               → 조건 A가 놓치는 경우를 보완 (예: 글 점수가 애매한 3점대)
    #       예) is_mismatch = ...
    is_mismatch = False
    if abs(star_gap) >= MISMATCH_GAP:
        is_mismatch = True
    elif (review_stars >= HIGH_STAR_THRESHOLD) and (satisfied_prob < SATISFIED_THRESHOLD):
        is_mismatch = True # 애매한 경우


    # ── [4] 불일치일 때만 두 번째 호출: 어긋난 이유 묻기 ────────────────
    # [4-1] is_mismatch가 False면 reason = None 으로 두고 건너뛴다
    if is_mismatch:
        # 어긋난 이유 묻기
        # [4-2] True면 이번에는 별점과 글을 함께 dict로 state에 넣는다
        response2 = client.system_one(state={"star_rating_by_user" : f"{review_stars}/5", "review_text" : review_txt},
                                     questions=MISMATCH_REASON_QUESTIONS)

        # [4-3] 답에서 이유 꺼내기
        #       response2.choices["mismatch_reason"].choice        → "incentive" 등 라벨
        #       response2.choices["mismatch_reason"].confidence
        #       response2.choices["mismatch_reason"].probabilities → 라벨별 확률 (dict)
        mismatch_reason = response2.choices["mismatch_reason"]
        reason = mismatch_reason.choice
        reason_confidence = mismatch_reason.confidence
        reason_probs = mismatch_reason.probabilities

        # [4-4] (선택) 라벨이 "consistent"면 Jev가 '사실은 일치'라고 본 것
        #       → is_mismatch를 False로 되돌릴지 직접 정해 보기
        if reason == "consistent":
            is_mismatch = False #  TODO 사실은 일치한 케이스이나, 앞에서 잘못판단한 건데. 앞쪽 튜닝이 필요하다는 의미이므로, 별도 관리 대상 케이스로 구분

    else:
        reason = None
        reason_confidence = None
        reason_probs = None

    # ── [5] 결과 만들어 반환 ───────────────────────────────────────────
    # [5-1] details에는 객체가 아니라 '값'을 담는다 (출력·CSV 저장용)
    #       추천 항목: text_stars, gap, satisfied_prob, text_rating의 confidence,
    #                 (불일치면) 이유의 confidence
    #       소수는 사사오입으로 소수점 둘째 자리까지 (app/utils.py의 round_half_up)
    #       ※ 반올림은 표시용으로 여기서만. 위의 불일치 판단에는 원래 값을 쓴다.
    return CheckResult(
        review_id=review_id,
        stars=review_stars,
        is_mismatch=is_mismatch,
        reason=reason,
        details={
            "text_stars" : round_half_up(score),
            "score_confidence" : round_half_up(score_confidence),
            "gap" : round_half_up(star_gap),
            "satisfied_prob" : round_half_up(satisfied_prob),
            "mismatch_confidence" : round_half_up(reason_confidence)
        }
    )
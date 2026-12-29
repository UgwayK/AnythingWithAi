"""댓글 한 건이 광고성인지 판단하는 핵심 로직 (직접 작성)."""

from typesafe_sdk import TypeSafeClient

from app.schemas import Comment, CommentCheckResult
from app.utils import round_half_up  # noqa: F401  (details 반올림에 사용)

from app import config                                     
from app.questions.comment import COMMENT_QUESTIONS, AD_TYPE_QUESTIONS


def check_comment(client: TypeSafeClient, comment: Comment) -> CommentCheckResult:
    """댓글 한 건을 판단해 CommentCheckResult로 돌려준다."""
    # ═══════════════════════════════════════════════════════════════════
    # 전체 흐름 (제안 — 설계에 맞게 바꿔도 됩니다)
    #   [1] 첫 호출 (광고 여부)  →  [2] 값 꺼내기  →  [3] 코드로 광고 여부 판단
    #   →  [4] 광고면 두 번째 호출 (유형)  →  [5] CommentCheckResult 반환
    # ═══════════════════════════════════════════════════════════════════

    # ── [1] Jev 호출 ────────────────────────────────────────────────────
    comment_txt = comment.text
    response = client.system_one(state=comment_txt, questions=COMMENT_QUESTIONS)

    # ── [2] 값 꺼내기 ───────────────────────────────────────────────────
    is_ad_noul = response.nouls["is_ad_comment"].noul
    #       Noul   → response.nouls["ID"].noul
    #       Choice → response.choices["ID"].choice / .confidence / .probabilities
    #       Score  → response.scores["ID"].score / .confidence

    # ── [3] 코드로 광고 여부 판단 ───────────────────────────────────────
    # 기준값(app/config.py)과 비교해 is_ad 결정
    is_ad = is_ad_noul >= config.AD_THRESHOLD
    
    # ── [4] 광고일 때만 두 번째 호출: 광고 유형 묻기 ────────────────────
    ad_types = []
    ad_type_prob = {}
    if is_ad:
        # [4-1] AD_TYPE_QUESTIONS로 두 번째 호출 → response2 
        response2 = client.system_one(state=comment_txt, questions=AD_TYPE_QUESTIONS)

        # [4-2] response2.nouls를 for문으로 돌며 기준값 이상인 질문 ID만 ad_types에 담기
        #            for key, answer in response2.nouls.items():  → 확률은 answer.noul
        #            기준값: config.AD_TYPE_THRESHOLD
        #            광고인데 ad_types가 비어 있으면 '기타 광고'라는 뜻
        for ad_type, ad_type_noul in response2.nouls.items():
            confidence = ad_type_noul.noul
            ad_type_prob[ad_type] = confidence
            if confidence >= config.AD_TYPE_THRESHOLD:
                ad_types.append(ad_type)
        if not ad_types:
            ad_types = ["기타 광고"]

    # ── [5] 결과 반환 ───────────────────────────────────────────────────
    # details에는 값만, 소수는 round_half_up()
    return CommentCheckResult(
        comment_id = comment.id,
        is_ad=is_ad,
        ad_types=ad_types,
        details={
            "ad_prob" : is_ad_noul,
            "ad_type_prob" : ad_type_prob
        }
    )

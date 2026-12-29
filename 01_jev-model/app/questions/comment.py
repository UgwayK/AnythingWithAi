"""댓글 광고 판별용 Jev 질문 정의 (직접 작성).

─────────────────────────────────────────────────────────────────────────
[생각해 볼 것]
 - "광고인가?"는 예/아니오 → 어떤 타입이 어울릴까?
 - (다음 단계) 광고라면 어떤 종류인가? (성인·불법 사이트 유도 / 부업·투자 / 맞구독 / 프로필 유도 / 기타 …)
   → 하나만 고르면 될까, 여러 개일 수 있을까? (리뷰 서비스의 '여러 주제' 이야기 참고)
 - 광고 '정도'를 점수로 매길 필요가 있을까? (예: 단순 맞구독 vs 불법 사이트)
 - 정상 댓글 중 헷갈리는 것: "원곡은 OO 검색하세요"(C7), "광고 너무 많아요"(C8)
   → 이런 댓글을 광고로 오판하지 않도록 instructions를 어떻게 쓸까?
 - "ㅅr과티비", "ㄱ ㅏ 입" 같은 변형 글자를 Jev가 알아볼까?
   → 그대로 넣어 보고, 안 되면 코드에서 먼저 정리(전처리)하는 방법도 실험해 보기

[작성 규칙] (리뷰 서비스와 동일)
 - instructions, criteria 설명은 영어로, 한국어 설명은 주석으로
 - 질문 ID와 라벨은 짧은 영문 소문자
─────────────────────────────────────────────────────────────────────────
"""

from typesafe_sdk import Noul, NoulCriteria

# ── [참고] Noul + criteria 예시 (스포일러 댓글 판별) ───────────────────
#   criteria는 선택 사항: "예"(true)와 "아니오"(false)의 경계가 애매할 때 추가
#   → 먼저 instructions만으로 돌려 보고, 틀리는 댓글이 있으면 추가해서 비교
#   사용하려면: from typesafe_sdk import Noul, NoulCriteria
#
#   "is_spoiler": Noul(
#       # 이 댓글은 영상의 결말이나 중요한 반전을 드러낸다
#       instructions="The comment reveals the ending or a major plot twist of the video.",
#       criteria=NoulCriteria(
#           # 예: 누가 이기는지, 죽는지, 범인인지 등 결과를 구체적으로 말함
#           true="States a specific outcome, such as who wins, who dies, or who the culprit is",
#           # 아니오: 내용 없이 결말에 대한 감상만 말하거나, 스포일러를 언급·불평만 함
#           #   ("스포일러가 아님"보다 헷갈리기 쉬운 경우를 적는 것이 요령)
#           false=(
#               "Only reacts to the ending without saying what happens, "
#               "or merely mentions or complains about spoilers"
#           ),
#       ),
#   ),

# ── 첫 호출: 광고인지 아닌지 ────────────────────────────────────────────
#   response = client.system_one(state=comment.text, questions=COMMENT_QUESTIONS)
COMMENT_QUESTIONS = {
    "is_ad_comment" : Noul(
        # 이 댓글은 사람들을 특정 사이트, 채널, 프로필, 연락처, 상품으로 유도해 홍보하려는 글이다
        instructions=(
            "The comment tries to promote something by directing people to "
            "a site, channel, profile, contact, or product."
        ),
    )
}

# ── 두 번째 호출: 광고로 판별된 댓글만, 어떤 유형인지 (여러 개 가능) ────
#   response2 = client.system_one(state=comment.text, questions=AD_TYPE_QUESTIONS)
#   질문 ID는 아래 AD_TYPE_LABELS_KO의 key와 똑같이 짓기
AD_TYPE_QUESTIONS: dict[str, Noul] = {
    # 이 댓글은 사람들을 불법 스트리밍, 도박, 성인 사이트로 유도한다
    "illegal_site": Noul(
        instructions="The comment directs people to a piracy, gambling, or adult site or service.",
    ),
    # 이 댓글은 부업, 투자 등 돈 버는 방법을 홍보한다
    "money_making": Noul(
        instructions="The comment promotes a side job, an investment, or another way to make money.",
    ),
    # 이 댓글은 서로 구독해 주자고(맞구독) 요청한다
    "sub_for_sub": Noul(
        instructions="The comment asks others to subscribe back in exchange for a subscription.",
    ),
    # 이 댓글은 작성자의 프로필이나 채널을 방문하라고 유도한다
    "profile_visit": Noul(
        instructions="The comment urges people to visit the commenter's profile or channel.",
        criteria=NoulCriteria(
            # 예: 프로필이나 채널을 확인하거나 방문하라고 직접 말함
            true="Explicitly tells people to check or visit the commenter's profile or channel",
            # 아니오: 메신저 아이디·연락처만 남기거나, 맞구독만 요청하거나, 프로필·채널 언급이 없음
            false=(
                "Only gives a messenger ID or other contact, only asks for mutual subscriptions, "
                "or does not mention a profile or channel"
            ),
        ),
    ),
    # 이 댓글은 카카오톡, 텔레그램 같은 메신저나 연락처로 연락하라고 유도한다
    "contact": Noul(
        instructions=(
            "The comment urges people to contact someone through a messenger such as "
            "KakaoTalk or Telegram, or by phone or email."
        ),
    ),
}


# ── 광고 유형 라벨 → 한글 표시명 (저장·화면 표시용) ─────────────────────
AD_TYPE_LABELS_KO: dict[str, str] = {
    "illegal_site": "불법·성인 사이트 유도",
    "money_making": "부업·투자 홍보",
    "sub_for_sub": "맞구독 요청",
    "profile_visit": "프로필·채널 방문 유도",
    "contact": "메신저 연락 유도",
}

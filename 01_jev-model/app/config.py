"""설정값 (완성됨). 판단 기준값처럼 바꿔 가며 실험할 값도 여기에 모아 두세요."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent  # 01_jev-model/

JEV_MODEL = "jev-latest"                            # API 키는 환경 변수 TYPESAFE_API_KEY에서 읽음

# ── 서비스 1: 리뷰-별점 일치도 ──────────────────────────────────────────
REVIEW_INPUT_PATH = BASE_DIR / "data" / "reviews.csv"
REVIEW_OUTPUT_PATH = BASE_DIR / "output" / "review_results.csv"

MISMATCH_GAP = 2.0           # |실제 별점 - 글 기준 별점|이 이 값 이상이면 불일치
SATISFIED_THRESHOLD = 0.7    # is_satisfied가 이 값 이상이면 '만족'으로 봄
HIGH_STAR_THRESHOLD = 4      # 실제 별점이 이 값 이상이면 '높은 별점'으로 봄 (조건 B)

# ── 서비스 2: 댓글 광고 판별 ─────────────────────────────────────
COMMENT_INPUT_PATH = BASE_DIR / "data" / "comments_test.csv"  # 기존 샘플 16건은 data/comments.csv
COMMENT_OUTPUT_PATH = BASE_DIR / "output" / "comment_results.csv"
AD_THRESHOLD = 0.6          # is_ad_comment가 이 값 이상이면 광고로 봄
AD_TYPE_THRESHOLD = 0.5      # 유형별 Noul이 이 값 이상이면 해당 유형으로 봄

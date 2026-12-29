"""설정값 (완성됨). 판단 기준값처럼 바꿔 가며 실험할 값도 여기에 모아 두세요."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent  # 01_jev-model/

JEV_MODEL = "jev-latest"                            # API 키는 환경 변수 TYPESAFE_API_KEY에서 읽음
DEFAULT_INPUT_PATH = BASE_DIR / "data" / "reviews.csv"
OUTPUT_PATH = BASE_DIR / "output" / "results.csv"

# 판단 기준값 (바꿔 가며 실험해 보세요)
MISMATCH_GAP = 2.0           # |실제 별점 - 글 기준 별점|이 이 값 이상이면 불일치
SATISFIED_THRESHOLD = 0.7    # is_satisfied가 이 값 이상이면 '만족'으로 봄
HIGH_STAR_THRESHOLD = 4      # 실제 별점이 이 값 이상이면 '높은 별점'으로 봄 (조건 B)

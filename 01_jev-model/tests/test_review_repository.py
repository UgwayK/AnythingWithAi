"""CSV 읽기·쓰기 테스트 (Jev 호출 없이 돌아감).

실행: uv run pytest
"""

from app import config
from app.repositories.review_repository import load_reviews, save_results
from app.schemas import CheckResult


def test_load_sample_reviews():
    reviews = load_reviews(config.DEFAULT_INPUT_PATH)
    assert len(reviews) >= 1
    assert all(1 <= r.stars <= 5 for r in reviews)


def test_save_results_roundtrip(tmp_path):
    out = tmp_path / "results.csv"
    save_results([CheckResult(review_id="T1", stars=5, is_mismatch=True, reason="incentive", details={"점수": 1.0})], out)
    content = out.read_text(encoding="utf-8-sig")
    assert "T1" in content and "점수" in content
    assert "incentive" in content and "보상성 별점" in content   # 영어 라벨 + 한글 표시명


# TODO(선택): check_review()를 구현한 뒤, 판단 로직 테스트도 추가해 보세요.
#   Jev를 실제로 부르는 테스트는 API 키가 있을 때만 돌도록 하는 것이 좋습니다. 예)
#   import os, pytest
#   @pytest.mark.skipif(not os.getenv("TYPESAFE_API_KEY"), reason="API 키 없음")
#   def test_incentive_review_is_mismatch(): ...

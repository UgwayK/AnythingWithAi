"""댓글 CSV 읽기·쓰기 테스트 (Jev 호출 없이 돌아감). 실행: uv run pytest"""

from app import config
from app.repositories.comment_repository import load_comments, save_comment_results
from app.schemas import CommentCheckResult


def test_load_sample_comments():
    comments = load_comments(config.COMMENT_INPUT_PATH)
    assert len(comments) >= 1
    assert all(c.id and c.text for c in comments)


def test_save_comment_results_roundtrip(tmp_path):
    out = tmp_path / "comment_results.csv"
    save_comment_results([CommentCheckResult(comment_id="C1", is_ad=True, ad_types=["label_a", "label_b"], details={"확률": 0.9})], out)
    content = out.read_text(encoding="utf-8-sig")
    assert "C1" in content and "label_a | label_b" in content and "확률" in content

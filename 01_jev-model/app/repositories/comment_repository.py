"""댓글 CSV 읽기와 쓰기 (완성됨)."""

import csv
import json
from pathlib import Path

from app.schemas import Comment, CommentCheckResult
from app.questions.comment import AD_TYPE_LABELS_KO


def load_comments(path: str | Path) -> list[Comment]:
    """id,text 열이 있는 CSV를 읽는다. (샘플의 expected 열은 사람이 참고하는 용도라 읽지 않음)"""
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [Comment(id=row["id"], text=row["text"]) for row in csv.DictReader(f)]


def save_comment_results(results: list[CommentCheckResult], path: str | Path) -> None:
    """판단 결과를 CSV로 저장한다. ad_types는 영어 라벨과 한글 표시명(ad_types_ko) 두 열로, 여러 개면 ' | '로 이어 저장한다."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["comment_id", "is_ad", "ad_types", "ad_types_ko", "details"])
        for r in results:
            ad_types_ko = [AD_TYPE_LABELS_KO.get(t, t) for t in r.ad_types]
            writer.writerow([
                r.comment_id, r.is_ad, " | ".join(r.ad_types), " | ".join(ad_types_ko),
                json.dumps(r.details, ensure_ascii=False, default=str),
            ])

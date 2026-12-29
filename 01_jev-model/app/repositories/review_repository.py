"""리뷰 CSV 읽기와 쓰기 (완성됨). 나중에 DB로 바꾸더라도 이 파일만 고치면 됩니다."""

import csv
import json
from pathlib import Path

from app.schemas import CheckResult, Review
from app.services.questions import MISMATCH_REASON_LABELS_KO


def load_reviews(path: str | Path) -> list[Review]:
    """id,stars,text 열이 있는 CSV를 읽는다."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [
            Review(id=row["id"], stars=int(row["stars"]), text=row["text"])
            for row in csv.DictReader(f)
        ]


def save_results(results: list[CheckResult], path: str | Path) -> None:
    """판단 결과를 CSV로 저장한다. details는 JSON 문자열로 한 열에 담는다.

    reason은 영어 라벨(코드용)과 한글 표시명(reason_ko) 두 열로 저장한다.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    # utf-8-sig: 엑셀에서 열어도 한글이 깨지지 않도록
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["review_id", "stars", "is_mismatch", "reason", "reason_ko", "details"])
        for r in results:
            reason_ko = MISMATCH_REASON_LABELS_KO.get(r.reason, r.reason) if r.reason else ""
            writer.writerow([
                r.review_id, r.stars, r.is_mismatch, r.reason or "", reason_ko,
                json.dumps(r.details, ensure_ascii=False, default=str),
            ])

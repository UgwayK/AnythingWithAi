"""실행 진입점 (완성됨): 서비스를 골라 CSV의 데이터를 모두 판단하고 결과를 출력·저장한다.

웹 서비스의 controller(라우터)에 해당하는 자리입니다. 나중에 웹을 붙이면 app/api/가 이 역할을 나눠 맡습니다.

실행 (01_jev-model 폴더에서):
    uv run --env-file .env python -m app.main reviews                 # 리뷰-별점 일치도
    uv run --env-file .env python -m app.main comments                # 댓글 광고 판별
    uv run --env-file .env python -m app.main reviews data/my.csv     # 다른 CSV 지정
"""

import argparse
import sys

from typesafe_sdk import TypeSafeAPIError, TypeSafeClient

from app import config
from app.questions.comment import AD_TYPE_LABELS_KO
from app.repositories.comment_repository import load_comments, save_comment_results
from app.repositories.review_repository import load_reviews, save_results
from app.services.comment_ad_checker import check_comment
from app.services.review_checker import check_review


def run_reviews(client: TypeSafeClient, args: argparse.Namespace) -> None:
    """서비스 1: 리뷰-별점 일치도 확인."""
    input_path = args.input or config.REVIEW_INPUT_PATH
    reviews = load_reviews(input_path)
    print(f"리뷰 {len(reviews)}건을 판단합니다: {input_path}\n")

    results = []
    for review in reviews:
        try:
            result = check_review(client, review)
        except TypeSafeAPIError as error:
            print(f"[{review.id}] API 오류: status={error.status}, request_id={error.request_id}")
            continue
        results.append(result)

        mark = "❌ 불일치" if result.is_mismatch else "✓ 일치"
        print(f"[{review.id}] ★{review.stars}  {mark}  {result.reason or ''}")
        print(f"    {review.text}")
        for key, value in result.details.items():
            print(f"    - {key}: {value}")
        print()

    mismatches = sum(r.is_mismatch for r in results)
    print(f"완료: {len(results)}건 중 불일치 {mismatches}건")
    save_results(results, config.REVIEW_OUTPUT_PATH)
    print(f"결과 저장: {config.REVIEW_OUTPUT_PATH}")


def run_comments(client: TypeSafeClient, args: argparse.Namespace) -> None:
    """서비스 2: 댓글 광고 판별."""
    input_path = args.input or config.COMMENT_INPUT_PATH
    comments = load_comments(input_path)
    print(f"댓글 {len(comments)}건을 판단합니다: {input_path}\n")

    results = []
    for comment in comments:
        try:
            result = check_comment(client, comment)
        except TypeSafeAPIError as error:
            print(f"[{comment.id}] API 오류: status={error.status}, request_id={error.request_id}")
            continue
        results.append(result)

        mark = "📢 광고" if result.is_ad else "💬 일반"
        ad_types_ko = [AD_TYPE_LABELS_KO.get(t, t) for t in result.ad_types]  # 영어 라벨 → 한글 표시명
        print(f"[{comment.id}] {mark}  {', '.join(ad_types_ko)}")
        print(f"    {comment.text}")
        for key, value in result.details.items():
            if key == "ad_type_prob":  # 유형별 확률도 한글 이름으로 표시
                value = {AD_TYPE_LABELS_KO.get(t, t): prob for t, prob in value.items()}
            print(f"    - {key}: {value}")
        print()

    ads = sum(r.is_ad for r in results)
    print(f"완료: {len(results)}건 중 광고 {ads}건")
    save_comment_results(results, config.COMMENT_OUTPUT_PATH)
    print(f"결과 저장: {config.COMMENT_OUTPUT_PATH}")


SERVICES = {
    "reviews": run_reviews,
    "comments": run_comments,
}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # Windows 콘솔에서 한글·일본어·이모지 출력 오류 방지
    parser = argparse.ArgumentParser(description="Jev 판단 서비스 실행")
    parser.add_argument("service", choices=SERVICES, help="reviews: 리뷰-별점 일치도 / comments: 댓글 광고 판별")
    parser.add_argument("input", nargs="?", help="입력 CSV 경로 (생략하면 data/ 의 기본 파일)")
    args = parser.parse_args()

    with TypeSafeClient(model=config.JEV_MODEL) as client:  # TYPESAFE_API_KEY를 읽음
        SERVICES[args.service](client, args)


if __name__ == "__main__":
    main()

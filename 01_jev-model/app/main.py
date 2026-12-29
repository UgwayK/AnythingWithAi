"""실행 진입점 (완성됨): CSV의 리뷰를 모두 판단하고 결과를 출력·저장한다.

웹 서비스의 controller(라우터)에 해당하는 자리입니다. 나중에 웹을 붙이면 app/api/가 이 역할을 나눠 맡습니다.

실행 (01_jev-model 폴더에서):
    $env:TYPESAFE_API_KEY = "발급받은_키"
    uv run python -m app.main                          # 기본: data/reviews.csv
    uv run python -m app.main data/my_reviews.csv      # 다른 CSV 지정
"""

import sys

from typesafe_sdk import TypeSafeAPIError, TypeSafeClient

from app import config
from app.repositories.review_repository import load_reviews, save_results
from app.services.review_checker import check_review


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # Windows 콘솔에서 한글·일본어 출력 오류 방지
    input_path = sys.argv[1] if len(sys.argv) > 1 else config.DEFAULT_INPUT_PATH
    reviews = load_reviews(input_path)
    print(f"리뷰 {len(reviews)}건을 판단합니다: {input_path}\n")

    results = []
    with TypeSafeClient(model=config.JEV_MODEL) as client:  # TYPESAFE_API_KEY를 읽음
        for review in reviews:
            try:
                result = check_review(client, review)
            except TypeSafeAPIError as error:
                print(f"[{review.id}] API 오류: status={error.status}, request_id={error.request_id}")
                continue
            results.append(result)

            mark = "❌ 불일치" if result.is_mismatch else "✓ 일치"
            print(f"[{review.id}] ★{review.stars}  {mark}  {result.reason or ''}")
            print(f"    {review.text[:50]}")
            for key, value in result.details.items():
                print(f"    - {key}: {value}")
            print()

    mismatches = sum(r.is_mismatch for r in results)
    print(f"완료: {len(results)}건 중 불일치 {mismatches}건")
    save_results(results, config.OUTPUT_PATH)
    print(f"결과 저장: {config.OUTPUT_PATH}")


if __name__ == "__main__":
    main()

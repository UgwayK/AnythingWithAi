"""서비스의 입력과 출력 형태 (완성됨).

Pydantic 모델이라서 나중에 FastAPI 웹이나 MCP 서버에서 그대로 요청·응답 형태로 쓸 수 있습니다.
"""

from typing import Any

from pydantic import BaseModel, Field


class Review(BaseModel):
    """입력: 리뷰 한 건."""

    id: str
    stars: int = Field(ge=1, le=5)  # 사용자가 준 실제 별점 (1~5)
    text: str                       # 리뷰 본문


class CheckResult(BaseModel):
    """출력: 리뷰 한 건에 대한 판단 결과.

    is_mismatch, reason은 꼭 채워 주세요.
    그 밖에 보여 주고 싶은 값(글 기준 점수, 확률, confidence 등)은 details에 자유롭게 담으세요.
    """

    review_id: str
    stars: int
    is_mismatch: bool
    reason: str | None = None                          # 불일치 이유 (일치하면 None)
    details: dict[str, Any] = Field(default_factory=dict)

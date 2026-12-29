"""여러 곳에서 함께 쓰는 작은 도우미 함수."""

from decimal import ROUND_HALF_UP, Decimal


def round_half_up(value: float | None, digits: int = 2) -> float | None:
    """사사오입 반올림. None은 그대로 돌려준다.

    Python의 round()는 은행가 반올림이라 round(2.5) == 2 이지만,
    이 함수는 round_half_up(2.5, 0) == 3.0 이다.
    str()을 거쳐 Decimal로 바꾸는 이유: 0.125 같은 소수가 float 안에서
    0.12499...로 저장되어 내림되는 것을 막기 위해서.
    """
    if value is None:
        return None
    quantum = Decimal(1).scaleb(-digits)  # digits=2 → Decimal("0.01")
    return float(Decimal(str(value)).quantize(quantum, rounding=ROUND_HALF_UP))

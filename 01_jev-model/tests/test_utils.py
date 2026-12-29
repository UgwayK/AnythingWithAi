"""사사오입 반올림 테스트. 실행: uv run pytest"""

from app.utils import round_half_up


def test_half_rounds_up():
    assert round_half_up(2.5, 0) == 3.0      # 내장 round(2.5)는 2
    assert round_half_up(0.125, 2) == 0.13   # 내장 round(0.125, 2)는 0.12
    assert round_half_up(-2.5, 0) == -3.0    # 음수는 0에서 먼 쪽으로


def test_float_noise_is_cleaned():
    assert round_half_up(0.7999999999999998) == 0.8


def test_none_passes_through():
    assert round_half_up(None) is None

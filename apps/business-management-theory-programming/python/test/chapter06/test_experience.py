import pytest

from lib.chapter06.experience import experience_curve_cost


def test_最初の1個のコストはそのまま() -> None:
    assert experience_curve_cost(100, learning_rate=0.8, cumulative_units=1) == 100


def test_累積生産量が2倍になるとコストは習熟率の倍になる() -> None:
    assert experience_curve_cost(100, 0.8, 2) == pytest.approx(80)
    assert experience_curve_cost(100, 0.8, 4) == pytest.approx(64)


def test_2のべき乗でない累積生産量でも求められる() -> None:
    assert experience_curve_cost(100, 0.8, 3) == pytest.approx(70.21, abs=0.01)


def test_習熟率が1ならコストは下がらない() -> None:
    assert experience_curve_cost(100, 1.0, 8) == 100


def test_習熟率は0より大きく1以下() -> None:
    with pytest.raises(ValueError, match="習熟率は 0 より大きく 1 以下"):
        experience_curve_cost(100, 0.0, 2)
    with pytest.raises(ValueError, match="習熟率は 0 より大きく 1 以下"):
        experience_curve_cost(100, 1.01, 2)


def test_累積生産量は1以上() -> None:
    with pytest.raises(ValueError, match="累積生産量は 1 以上"):
        experience_curve_cost(100, 0.8, 0)

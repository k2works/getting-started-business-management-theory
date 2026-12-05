import dataclasses
from decimal import Decimal

import pytest

from lib.chapter15.premium import PremiumRates, premium_pay, round_yen


def test_時間外は2割5分() -> None:
    assert premium_pay(Decimal(2000), overtime_minutes=60) == 500


def test_休日は3割5分で深夜は2割5分を重ねる() -> None:
    assert premium_pay(Decimal(2000), holiday_minutes=60) == 700
    assert premium_pay(Decimal(2000), night_minutes=60) == 500
    assert premium_pay(Decimal(2000), overtime_minutes=60, night_minutes=60) == 1000


def test_月60時間を超えた時間外は5割() -> None:
    assert premium_pay(Decimal(2000), overtime_minutes=3600) == 30000
    assert premium_pay(Decimal(2000), overtime_minutes=3601) == 30017
    assert premium_pay(Decimal(2000), overtime_minutes=3660) == 31000


def test_率は引数で差し替えられる() -> None:
    rates = PremiumRates(overtime=Decimal("0.3"))
    assert premium_pay(Decimal(2000), overtime_minutes=60, rates=rates) == 600


def test_円未満は50銭未満を切り捨て50銭以上を切り上げる() -> None:
    assert round_yen(Decimal("100.49")) == 100
    assert round_yen(Decimal("100.5")) == 101


def test_1分単位で計算する() -> None:
    # 2,000 円 × 25% × 1/60 時間 = 8.33… 円
    assert premium_pay(Decimal(2000), overtime_minutes=1) == 8
    # 2 分は 16.66… 円で、50 銭以上なので切り上げる
    assert premium_pay(Decimal(2000), overtime_minutes=2) == 17


def test_時間は負にならない() -> None:
    with pytest.raises(ValueError, match="時間は 0 分以上"):
        premium_pay(Decimal(2000), overtime_minutes=-1)


def test_法律の最低の率を下回る率は作れない() -> None:
    with pytest.raises(ValueError, match="時間外の率は 0.25 以上"):
        PremiumRates(overtime=Decimal("0.2"))
    with pytest.raises(ValueError, match="休日の率は 0.35 以上"):
        PremiumRates(holiday=Decimal("0.3"))
    with pytest.raises(ValueError, match="深夜の率は 0.25 以上"):
        PremiumRates(night=Decimal("0.2"))
    with pytest.raises(ValueError, match="月 60 時間超の率は 0.5 以上"):
        PremiumRates(over_60_hours=Decimal("0.4"))
    PremiumRates(Decimal("0.25"), Decimal("0.35"), Decimal("0.25"), Decimal("0.5"))


def test_率は変えられない() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        PremiumRates().overtime = Decimal("0.5")  # type: ignore[misc]

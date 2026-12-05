from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

MONTHLY_THRESHOLD_MINUTES = 60 * 60


@dataclass(frozen=True)
class PremiumRates:
    """割増賃金の率"""

    overtime: Decimal = Decimal("0.25")
    holiday: Decimal = Decimal("0.35")
    night: Decimal = Decimal("0.25")
    over_60_hours: Decimal = Decimal("0.5")

    def __post_init__(self) -> None:
        minimums = [
            ("時間外", self.overtime, "0.25"),
            ("休日", self.holiday, "0.35"),
            ("深夜", self.night, "0.25"),
            ("月 60 時間超", self.over_60_hours, "0.5"),
        ]
        for name, rate, minimum in minimums:
            if rate < Decimal(minimum):
                raise ValueError(f"{name}の率は {minimum} 以上でなければならない")


def round_yen(amount: Decimal) -> int:
    """円未満は、50 銭未満を切り捨て、50 銭以上を切り上げる。"""
    return int(amount.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def premium_pay(
    hourly_wage: Decimal,
    overtime_minutes: int = 0,
    holiday_minutes: int = 0,
    night_minutes: int = 0,
    rates: PremiumRates = PremiumRates(),
) -> int:
    """1 か月の割増の分（通常の賃金に上乗せする額）。深夜の割増は重ねる。"""
    if min(overtime_minutes, holiday_minutes, night_minutes) < 0:
        raise ValueError("時間は 0 分以上でなければならない")
    normal = min(overtime_minutes, MONTHLY_THRESHOLD_MINUTES)
    over = overtime_minutes - normal
    weighted = (
        normal * rates.overtime
        + over * rates.over_60_hours
        + holiday_minutes * rates.holiday
        + night_minutes * rates.night
    )
    return round_yen(hourly_wage * weighted / 60)

from collections.abc import Sequence
from dataclasses import dataclass

HOUR = 60  # 時間は、すべて分で持つ


@dataclass(frozen=True)
class Violation:
    """違反"""

    rule: str
    detail: str


@dataclass(frozen=True)
class MonthlyHours:
    """月の時間外と休日労働"""

    overtime_minutes: int
    holiday_minutes: int = 0

    @property
    def total_minutes(self) -> int:
        return self.overtime_minutes + self.holiday_minutes


@dataclass(frozen=True)
class OvertimeLimit:
    """36 協定の上限"""

    monthly: int = 45 * HOUR
    annual: int = 360 * HOUR
    special_annual: int = 720 * HOUR
    monthly_total_below: int = 100 * HOUR
    average: int = 80 * HOUR
    times_over_monthly: int = 6


def _hours(minutes: float) -> str:
    return f"{round(minutes / HOUR, 1):g} 時間"


def _monthly(months: Sequence[MonthlyHours], limit: OvertimeLimit) -> list[Violation]:
    return [
        Violation(
            f"月 {_hours(limit.monthly)}", f"{n} か月目: {_hours(m.overtime_minutes)}"
        )
        for n, m in enumerate(months, start=1)
        if m.overtime_minutes > limit.monthly
    ]


def _annual(months: Sequence[MonthlyHours], cap: int) -> list[Violation]:
    total = sum(m.overtime_minutes for m in months)
    return [Violation(f"年 {_hours(cap)}", _hours(total))] if total > cap else []


def _total_below(
    months: Sequence[MonthlyHours], limit: OvertimeLimit
) -> list[Violation]:
    return [
        Violation(
            f"月 {_hours(limit.monthly_total_below)}未満",
            f"{n} か月目: {_hours(m.total_minutes)}",
        )
        for n, m in enumerate(months, start=1)
        if m.total_minutes >= limit.monthly_total_below
    ]


def _averages(months: Sequence[MonthlyHours], limit: OvertimeLimit) -> list[Violation]:
    """連続した 2〜6 か月のどの平均も上限以下か調べる。"""
    violations = []
    for end in range(2, len(months) + 1):
        for start in range(max(0, end - 6), end - 1):
            window = months[start:end]
            average = sum(m.total_minutes for m in window) / len(window)
            if average > limit.average:
                violations.append(
                    Violation(
                        f"平均 {_hours(limit.average)}",
                        f"{start + 1}〜{end} か月目の平均: {_hours(average)}",
                    )
                )
    return violations


def _times_over(
    months: Sequence[MonthlyHours], limit: OvertimeLimit
) -> list[Violation]:
    times = sum(1 for m in months if m.overtime_minutes > limit.monthly)
    if times <= limit.times_over_monthly:
        return []
    return [Violation(f"月 {_hours(limit.monthly)}を超える回数", f"{times} 回")]


def check_overtime(
    months: Sequence[MonthlyHours],
    special_clause: bool,
    limit: OvertimeLimit = OvertimeLimit(),
) -> list[Violation]:
    """1 年分の時間外・休日労働が 36 協定の上限に収まるか調べる。"""
    if len(months) > 12:
        raise ValueError("1 年は 12 か月まで")
    always = _total_below(months, limit) + _averages(months, limit)
    if special_clause:
        return (
            _annual(months, limit.special_annual) + always + _times_over(months, limit)
        )
    return _monthly(months, limit) + _annual(months, limit.annual) + always

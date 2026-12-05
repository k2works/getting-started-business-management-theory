from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date

DAILY_LIMIT_MINUTES = 8 * 60
WEEKLY_LIMIT_MINUTES = 40 * 60


def required_break_minutes(worked_minutes: int) -> int:
    """休憩の最低の長さ。6 時間を超えると 45 分、8 時間を超えると 1 時間。"""
    if worked_minutes < 0:
        raise ValueError("労働時間は 0 分以上でなければならない")
    if worked_minutes > 8 * 60:
        return 60
    if worked_minutes > 6 * 60:
        return 45
    return 0


@dataclass(frozen=True)
class WorkRecord:
    """勤務の記録"""

    day: date
    worked_minutes: int
    break_minutes: int
    night_minutes: int = 0
    legal_holiday: bool = False

    def __post_init__(self) -> None:
        if self.night_minutes > self.worked_minutes:
            raise ValueError("深夜の時間は労働時間を超えない")

    @property
    def holiday_minutes(self) -> int:
        """法定休日の労働の時間。法定休日でなければ 0。"""
        return self.worked_minutes if self.legal_holiday else 0


def has_enough_break(record: WorkRecord) -> bool:
    return record.break_minutes >= required_break_minutes(record.worked_minutes)


def daily_overtime_minutes(record: WorkRecord) -> int:
    """1 日 8 時間を超えた時間。法定休日の労働は、時間外ではなく休日労働。"""
    if record.legal_holiday:
        return 0
    return max(0, record.worked_minutes - DAILY_LIMIT_MINUTES)


def weekly_overtime_minutes(week: Sequence[WorkRecord]) -> int:
    """1 週 40 時間を超えた時間。1 日の時間外と法定休日の労働は除いて数える。"""
    within_daily = sum(
        min(r.worked_minutes, DAILY_LIMIT_MINUTES) for r in week if not r.legal_holiday
    )
    return max(0, within_daily - WEEKLY_LIMIT_MINUTES)

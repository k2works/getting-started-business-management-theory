NORMAL_DAYS = (10, 11, 12, 14, 16, 18, 20)  # 勤続 6 か月、1 年 6 か月、…
PROPORTIONAL_DAYS = {  # 週の所定労働日数ごとの比例付与
    4: (7, 8, 9, 10, 12, 13, 15),
    3: (5, 6, 6, 8, 9, 10, 11),
    2: (3, 4, 4, 5, 6, 6, 7),
    1: (1, 2, 2, 2, 3, 3, 3),
}
REQUIRED_ATTENDANCE = 0.8
DESIGNATE_FROM_DAYS = 10


def _table(weekly_days: int, weekly_hours: float) -> tuple[int, ...]:
    if not 1 <= weekly_days <= 7:
        raise ValueError("週の所定労働日数は 1〜7 日")
    if weekly_hours < 30 and weekly_days in PROPORTIONAL_DAYS:
        return PROPORTIONAL_DAYS[weekly_days]
    return NORMAL_DAYS


def paid_leave_days(
    service_months: int,
    attendance_rate: float,
    weekly_days: int = 5,
    weekly_hours: float = 40,
) -> int:
    """年次有給休暇の日数。8 割以上出勤した人に、勤続に応じて与える。"""
    table = _table(weekly_days, weekly_hours)
    if service_months < 6 or attendance_rate < REQUIRED_ATTENDANCE:
        return 0
    step = min((service_months - 6) // 12, len(table) - 1)
    return table[step]


def must_designate_five_days(days: int) -> bool:
    """10 日以上与えるなら、年 5 日は使用者が時季を指定して取らせる。"""
    return days >= DESIGNATE_FROM_DAYS

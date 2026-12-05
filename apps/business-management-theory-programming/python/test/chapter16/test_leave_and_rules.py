import pytest

from lib.chapter16.leave import must_designate_five_days, paid_leave_days
from lib.chapter16.norms import (
    Norm,
    effective_condition,
    notice_allowance_days,
    requires_work_rules,
)
from lib.chapter16.overtime_limit import Violation


def test_6か月継続して8割以上出勤すると10日() -> None:
    assert paid_leave_days(service_months=5, attendance_rate=1.0) == 0
    assert paid_leave_days(service_months=6, attendance_rate=0.8) == 10
    assert paid_leave_days(service_months=6, attendance_rate=0.79) == 0


def test_勤続が延びると増え6年6か月以上は20日() -> None:
    days = [paid_leave_days(6 + 12 * n, 1.0) for n in range(8)]
    assert days == [10, 11, 12, 14, 16, 18, 20, 20]
    assert paid_leave_days(17, 1.0) == 10


def test_週30時間未満で週4日以下なら比例付与() -> None:
    assert paid_leave_days(6, 1.0, weekly_days=4, weekly_hours=29.5) == 7
    assert paid_leave_days(78, 1.0, weekly_days=4, weekly_hours=29.5) == 15
    assert paid_leave_days(6, 1.0, weekly_days=1, weekly_hours=8) == 1
    assert paid_leave_days(78, 1.0, weekly_days=1, weekly_hours=8) == 3


@pytest.mark.parametrize(
    ("weekly_days", "expected"),
    [
        (4, [7, 8, 9, 10, 12, 13, 15]),
        (3, [5, 6, 6, 8, 9, 10, 11]),
        (2, [3, 4, 4, 5, 6, 6, 7]),
        (1, [1, 2, 2, 2, 3, 3, 3]),
    ],
)
def test_比例付与の表(weekly_days: int, expected: list[int]) -> None:
    days = [paid_leave_days(6 + 12 * n, 1.0, weekly_days, 20) for n in range(7)]
    assert days == expected


def test_週30時間以上なら週4日でも通常の日数() -> None:
    assert paid_leave_days(6, 1.0, weekly_days=4, weekly_hours=30) == 10


def test_週30時間未満でも週5日以上なら通常の日数() -> None:
    assert paid_leave_days(6, 1.0, weekly_days=5, weekly_hours=20) == 10


def test_週の所定労働日数は1日から7日() -> None:
    with pytest.raises(ValueError, match="週の所定労働日数は 1〜7 日"):
        paid_leave_days(6, 1.0, weekly_days=0)
    with pytest.raises(ValueError, match="週の所定労働日数は 1〜7 日"):
        paid_leave_days(6, 1.0, weekly_days=8)
    assert paid_leave_days(6, 1.0, weekly_days=7) == 10


def test_10日以上与えるなら年5日は時季を指定して取らせる() -> None:
    assert must_designate_five_days(10)
    assert not must_designate_five_days(9)


def test_常時10人以上なら就業規則を作る() -> None:
    assert requires_work_rules(10)
    assert not requires_work_rules(9)


def test_予告の日数が30日に足りない分は平均賃金を払う() -> None:
    assert notice_allowance_days(30) == 0
    assert notice_allowance_days(40) == 0
    assert notice_allowance_days(10) == 20
    assert notice_allowance_days(0) == 30


def test_効力の順は法令労働協約就業規則労働契約() -> None:
    assert list(Norm) == [Norm.LAW, Norm.COLLECTIVE, Norm.WORK_RULES, Norm.CONTRACT]


def test_上の決まりを下回る下の決まりは無効になり上の基準による() -> None:
    conditions = {Norm.LAW: 10, Norm.WORK_RULES: 12, Norm.CONTRACT: 11}
    value, violations = effective_condition(conditions)
    assert value == 12
    assert violations == [Violation("労働契約", "11 は 就業規則 の 12 を下回る")]


def test_上の決まりより有利な下の決まりはそのまま効く() -> None:
    conditions = {Norm.LAW: 10, Norm.COLLECTIVE: 12, Norm.CONTRACT: 15}
    assert effective_condition(conditions) == (15, [])


def test_すぐ下の決まりが下回っても上の基準による() -> None:
    conditions = {Norm.LAW: 10, Norm.CONTRACT: 9}
    assert effective_condition(conditions) == (
        10,
        [Violation("労働契約", "9 は 法令 の 10 を下回る")],
    )


def test_同じ水準ならそのまま効く() -> None:
    assert effective_condition({Norm.LAW: 10, Norm.CONTRACT: 10}) == (10, [])


def test_決まりがひとつもなければ求められない() -> None:
    with pytest.raises(ValueError, match="決まりがない"):
        effective_condition({})

import dataclasses

import pytest

from lib.chapter16.overtime_limit import (
    MonthlyHours,
    OvertimeLimit,
    Violation,
    check_overtime,
)

H = 60  # 1 時間の分


def months(overtime_hours: list[int], holiday_hours: int = 0) -> list[MonthlyHours]:
    return [MonthlyHours(h * H, holiday_hours * H) for h in overtime_hours]


def test_上限の中なら違反はない() -> None:
    assert check_overtime(months([45] * 8), special_clause=False) == []


def test_特別条項がなければ月45時間を超えると違反() -> None:
    violations = check_overtime(months([30, 46]), special_clause=False)
    assert violations == [Violation("月 45 時間", "2 か月目: 46 時間")]


def test_特別条項がなければ年360時間を超えると違反() -> None:
    violations = check_overtime(months([30] * 11 + [31]), special_clause=False)
    assert Violation("年 360 時間", "361 時間") in violations


def test_時間外と休日労働の合計は月100時間未満() -> None:
    assert check_overtime(months([80], holiday_hours=19), special_clause=True) == []
    violations = check_overtime(months([80], holiday_hours=20), special_clause=True)
    assert Violation("月 100 時間未満", "1 か月目: 100 時間") in violations


def test_2から6か月の平均は80時間以下() -> None:
    assert check_overtime(months([90, 70]), special_clause=True) == []
    violations = check_overtime(months([90, 71]), special_clause=True)
    assert violations == [Violation("平均 80 時間", "1〜2 か月目の平均: 80.5 時間")]


def test_平均はどの連続した2から6か月でも調べる() -> None:
    violations = check_overtime(months([0, 90, 71]), special_clause=True)
    assert violations == [Violation("平均 80 時間", "2〜3 か月目の平均: 80.5 時間")]


def test_平均は小数第1位まで示す() -> None:
    violations = check_overtime(months([81, 79, 81]), special_clause=True)
    assert violations == [Violation("平均 80 時間", "1〜3 か月目の平均: 80.3 時間")]


def test_平均は分の端数も切り捨てずに比べる() -> None:
    hours = [MonthlyHours(80 * H + 1), MonthlyHours(80 * H)]
    violations = check_overtime(hours, special_clause=True)
    assert violations == [Violation("平均 80 時間", "1〜2 か月目の平均: 80 時間")]


def test_特別条項がなくても月100時間と平均80時間は守る() -> None:
    violations = check_overtime(months([40], holiday_hours=60), special_clause=False)
    assert violations == [Violation("月 100 時間未満", "1 か月目: 100 時間")]


def test_1年は12か月まで() -> None:
    with pytest.raises(ValueError, match="1 年は 12 か月まで"):
        check_overtime(months([0] * 13), special_clause=False)


def test_特別条項があっても年720時間を超えると違反() -> None:
    violations = check_overtime(months([60] * 11 + [61]), special_clause=True)
    assert Violation("年 720 時間", "721 時間") in violations


def test_特別条項があっても月45時間を超えるのは年6回まで() -> None:
    assert check_overtime(months([46] * 6 + [45] * 6), special_clause=True) == []
    violations = check_overtime(months([46] * 7), special_clause=True)
    assert Violation("月 45 時間を超える回数", "7 回") in violations


def test_上限は引数で差し替えられる() -> None:
    limit = OvertimeLimit(monthly=30 * H)
    violations = check_overtime(months([31]), special_clause=False, limit=limit)
    assert violations == [Violation("月 30 時間", "1 か月目: 31 時間")]


def test_違反と上限は変えられない() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        Violation("a", "b").rule = "c"  # type: ignore[misc]
    with pytest.raises(dataclasses.FrozenInstanceError):
        OvertimeLimit().monthly = 0  # type: ignore[misc]


def test_月の時間は変えられず休日労働は既定で0() -> None:
    month = MonthlyHours(60)
    assert month.holiday_minutes == 0
    with pytest.raises(dataclasses.FrozenInstanceError):
        month.overtime_minutes = 0  # type: ignore[misc]

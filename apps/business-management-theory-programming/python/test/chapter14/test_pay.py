from datetime import date

import pytest

from lib.chapter14.history import Grade, History
from lib.chapter14.pay import (
    GRADE_POINTS,
    BasePay,
    Rating,
    RetirementPlan,
    bonus,
    months_between,
    point_retirement_allowance,
)


def test_基本給の種類はそれぞれ別のものに応じて決まる() -> None:
    assert BasePay.SENIORITY.basis == "年齢・勤続年数"
    assert BasePay.ABILITY.basis == "職務遂行能力"
    assert BasePay.JOB.basis == "職務の価値"
    assert BasePay.PERFORMANCE.basis == "仕事の成果"


def test_賞与は基本給と支給月数と評価の係数の積() -> None:
    assert bonus(300_000, 2.0, Rating.B) == 600_000
    assert bonus(300_000, 2.0, Rating.A) == 660_000
    assert bonus(300_000, 2.0, Rating.D) == 480_000


def test_賞与の円未満は切り捨てる() -> None:
    assert bonus(100_001, 1.5, Rating.B) == 150_001


def test_小数の掛け算の誤差で1円少なくならない() -> None:
    # 100,000 × 2.3 × 1.2 は 276,000。浮動小数点では 275,999.99… になる
    assert bonus(100_000, 2.3, Rating.S) == 276_000


def test_支給月数が0なら賞与は0() -> None:
    assert bonus(300_000, 0, Rating.S) == 0


def test_支給月数が負なら賞与は計算しない() -> None:
    with pytest.raises(ValueError, match="支給月数"):
        bonus(300_000, -1.0, Rating.B)


def test_評価の係数() -> None:
    assert [r.coefficient for r in Rating] == [1.2, 1.1, 1.0, 0.9, 0.8]


def test_ポイント表は等級が上がるほど1年に付くポイントが多い() -> None:
    assert [GRADE_POINTS[grade] for grade in Grade] == [10, 20, 30, 40]


def test_満了した月の数を数える() -> None:
    assert months_between(date(2020, 4, 1), date(2021, 4, 1)) == 12
    assert months_between(date(2020, 4, 15), date(2020, 5, 14)) == 0
    assert months_between(date(2020, 4, 15), date(2020, 5, 15)) == 1


def test_ポイント制の退職金は等級ごとのポイントの累計に単価を掛ける() -> None:
    grades: History[Grade] = History()
    grades.change(Grade.G1, date(2010, 4, 1))
    grades.change(Grade.G2, date(2015, 4, 1))
    # G1 を 5 年（10 × 5 = 50）、G2 を 3 年（20 × 3 = 60）で 110 ポイント
    assert point_retirement_allowance(grades, date(2018, 4, 1), 10_000) == 1_100_000


def test_退職事由の係数を掛ける() -> None:
    grades: History[Grade] = History()
    grades.change(Grade.G1, date(2010, 4, 1))
    allowance = point_retirement_allowance(grades, date(2020, 4, 1), 10_000, 0.5)
    assert allowance == 500_000


def test_1年に満たない期間は月割りでポイントを数える() -> None:
    grades: History[Grade] = History()
    grades.change(Grade.G3, date(2020, 4, 1))
    # G3 は 1 年に 30 ポイント。6 か月なら 15 ポイント
    assert point_retirement_allowance(grades, date(2020, 10, 1), 1_000) == 15_000


def test_月割りのポイントは端数を残して単価を掛ける() -> None:
    grades: History[Grade] = History()
    grades.change(Grade.G1, date(2020, 4, 1))
    # 1 か月は 10 / 12 ポイント。単価 1,200 円で 1,000 円
    assert point_retirement_allowance(grades, date(2020, 5, 1), 1_200) == 1_000


def test_退職金も小数の掛け算の誤差で1円少なくならない() -> None:
    grades: History[Grade] = History()
    grades.change(Grade.G3, date(2020, 4, 1))
    # 7.5 ポイント × 3,000 円 × 0.7 は 15,750 円
    assert point_retirement_allowance(grades, date(2020, 7, 1), 3_000, 0.7) == 15_750


def test_退職日より後の履歴は数えない() -> None:
    grades: History[Grade] = History()
    grades.change(Grade.G1, date(2010, 4, 1))
    grades.change(Grade.G2, date(2030, 4, 1))
    assert point_retirement_allowance(grades, date(2011, 4, 1), 1_000) == 10_000


def test_運用の結果を負うのは確定給付なら会社で確定拠出なら社員() -> None:
    assert RetirementPlan.DEFINED_BENEFIT.risk_bearer == "会社"
    assert RetirementPlan.DEFINED_CONTRIBUTION.risk_bearer == "社員"

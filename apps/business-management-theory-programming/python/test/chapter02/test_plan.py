import dataclasses

import pytest

from lib.chapter02.plan import ManagementPlan, Money, PlanPeriod, Strategy


def test_同じ金額の金額は等しい() -> None:
    assert Money(500) == Money(500)
    assert Money(500) != Money(400)


def test_金額は0以上でなければならない() -> None:
    with pytest.raises(ValueError, match="金額は 0 以上"):
        Money(-1)


def test_金額は0でもよい() -> None:
    assert Money(0).amount == 0


def test_金額は作った後で変えられない() -> None:
    money = Money(500)
    with pytest.raises(dataclasses.FrozenInstanceError):
        money.amount = 600  # type: ignore[misc]


def test_計画期間の終わりの年は始まりの年に年数を足して1を引いた年() -> None:
    assert PlanPeriod(start_year=2027, years=3).end_year == 2029


def test_計画期間は1年以上でなければならない() -> None:
    with pytest.raises(ValueError, match="1 年以上"):
        PlanPeriod(start_year=2027, years=0)


def test_1年の計画は短期() -> None:
    assert PlanPeriod(start_year=2027, years=1).horizon() == "短期"


def test_2年から5年の計画は中期() -> None:
    assert PlanPeriod(start_year=2027, years=2).horizon() == "中期"
    assert PlanPeriod(start_year=2027, years=5).horizon() == "中期"


def test_6年以上の計画は長期() -> None:
    assert PlanPeriod(start_year=2027, years=6).horizon() == "長期"


def test_ローリングすると期間の長さを保ったまま1年後ろにずれる() -> None:
    period = PlanPeriod(start_year=2027, years=3)
    assert period.rolled() == PlanPeriod(start_year=2028, years=3)
    assert period == PlanPeriod(start_year=2027, years=3)


def test_戦略の階層は全社と事業と機能のどれか() -> None:
    strategy = Strategy(level="事業戦略", statement="家庭用で首位になる")
    assert strategy.level == "事業戦略"
    with pytest.raises(ValueError, match="戦略の階層"):
        Strategy(level="部門戦略", statement="家庭用で首位になる")


def test_計画期間と戦略も作った後で変えられない() -> None:
    period = PlanPeriod(start_year=2027, years=3)
    with pytest.raises(dataclasses.FrozenInstanceError):
        period.years = 5  # type: ignore[misc]
    strategy = Strategy(level="全社戦略", statement="調理家電に集中する")
    with pytest.raises(dataclasses.FrozenInstanceError):
        strategy.level = "事業戦略"  # type: ignore[misc]


def _plan() -> ManagementPlan:
    return ManagementPlan(
        philosophy="食の時間を、もっと楽しく",
        vision="家庭の台所の定番になる",
        strategies=(Strategy(level="全社戦略", statement="調理家電に集中する"),),
        period=PlanPeriod(start_year=2027, years=3),
        sales_target=Money(9000),
    )


def test_経営計画をローリングすると理念とビジョンと戦略はそのまま() -> None:
    rolled = _plan().rolled(sales_target=Money(9500))
    assert rolled.philosophy == "食の時間を、もっと楽しく"
    assert rolled.vision == "家庭の台所の定番になる"
    assert rolled.strategies == _plan().strategies


def test_経営計画をローリングすると期間がずれて目標が新しくなる() -> None:
    plan = _plan()
    rolled = plan.rolled(sales_target=Money(9500))
    assert rolled.period == PlanPeriod(start_year=2028, years=3)
    assert rolled.sales_target == Money(9500)
    assert plan.sales_target == Money(9000)


def test_経営計画も作った後で変えられない() -> None:
    plan = _plan()
    with pytest.raises(dataclasses.FrozenInstanceError):
        plan.vision = "世界一になる"  # type: ignore[misc]

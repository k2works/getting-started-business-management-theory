from dataclasses import dataclass, replace

STRATEGY_LEVELS = ("全社戦略", "事業戦略", "機能戦略")


@dataclass(frozen=True)
class Money:
    """金額"""

    amount: int

    def __post_init__(self) -> None:
        if self.amount < 0:
            raise ValueError("金額は 0 以上でなければならない")


@dataclass(frozen=True)
class PlanPeriod:
    """計画期間"""

    start_year: int
    years: int

    def __post_init__(self) -> None:
        if self.years < 1:
            raise ValueError("計画期間は 1 年以上でなければならない")

    @property
    def end_year(self) -> int:
        return self.start_year + self.years - 1

    def horizon(self) -> str:
        """短期（1 年）・中期（2〜5 年）・長期（6 年以上）を返す。この記事の定義。"""
        if self.years <= 1:
            return "短期"
        if self.years <= 5:
            return "中期"
        return "長期"

    def rolled(self) -> "PlanPeriod":
        """期間の長さを保ったまま、1 年後ろにずらした期間を返す。"""
        return PlanPeriod(self.start_year + 1, self.years)


@dataclass(frozen=True)
class Strategy:
    """戦略"""

    level: str
    statement: str

    def __post_init__(self) -> None:
        if self.level not in STRATEGY_LEVELS:
            raise ValueError(f"戦略の階層は {STRATEGY_LEVELS} のどれか")


@dataclass(frozen=True)
class ManagementPlan:
    """経営計画"""

    philosophy: str
    vision: str
    strategies: tuple[Strategy, ...]
    period: PlanPeriod
    sales_target: Money

    def rolled(self, sales_target: Money) -> "ManagementPlan":
        """期間を 1 年ずらし、売上高の目標を見直した、新しい計画を返す。"""
        return replace(self, period=self.period.rolled(), sales_target=sales_target)

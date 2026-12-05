from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum


class Need(Enum):
    """欲求の段階"""

    PHYSIOLOGICAL = "生理的欲求"
    SAFETY = "安全の欲求"
    SOCIAL = "社会的欲求"
    ESTEEM = "承認の欲求"
    SELF_ACTUALIZATION = "自己実現の欲求"


def dominant_need(satisfied: set[Need]) -> Need | None:
    """低い段階から見て、最初に満たされていない欲求。すべて満たされていれば None。"""
    for need in Need:
        if need not in satisfied:
            return need
    return None


@dataclass(frozen=True)
class Outcome:
    """成果"""

    name: str
    instrumentality: float
    valence: float

    def __post_init__(self) -> None:
        if not 0 <= self.instrumentality <= 1:
            raise ValueError("道具性は 0 以上 1 以下でなければならない")
        if not -1 <= self.valence <= 1:
            raise ValueError("誘意性は -1 以上 1 以下でなければならない")


def expectancy_motivation(expectancy: float, outcomes: Sequence[Outcome]) -> float:
    """動機づけの強さ = 期待 × Σ（道具性 × 誘意性）"""
    if not 0 <= expectancy <= 1:
        raise ValueError("期待は 0 以上 1 以下でなければならない")
    return expectancy * sum(o.instrumentality * o.valence for o in outcomes)

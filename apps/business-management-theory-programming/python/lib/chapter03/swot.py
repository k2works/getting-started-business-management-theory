from dataclasses import dataclass
from enum import Enum


class SwotKind(Enum):
    """SWOT の区分"""

    STRENGTH = "強み"
    WEAKNESS = "弱み"
    OPPORTUNITY = "機会"
    THREAT = "脅威"

    def is_internal(self) -> bool:
        """内部環境（自社）の区分なら True。"""
        return self in (SwotKind.STRENGTH, SwotKind.WEAKNESS)

    def is_favorable(self) -> bool:
        """目標の達成にプラスの区分なら True。"""
        return self in (SwotKind.STRENGTH, SwotKind.OPPORTUNITY)


class ThreeC(Enum):
    """3C"""

    CUSTOMER = "顧客"
    COMPETITOR = "競合"
    COMPANY = "自社"


@dataclass(frozen=True)
class SwotItem:
    """SWOT の項目"""

    kind: SwotKind
    source: ThreeC
    text: str

    def __post_init__(self) -> None:
        if self.kind.is_internal() and self.source is not ThreeC.COMPANY:
            raise ValueError("強みと弱みは自社から見つける")
        if not self.kind.is_internal() and self.source is ThreeC.COMPANY:
            raise ValueError("機会と脅威は顧客と競合から見つける")


@dataclass
class SwotAnalysis:
    """SWOT 分析"""

    items: list[SwotItem]

    def of(self, kind: SwotKind) -> list[SwotItem]:
        return [item for item in self.items if item.kind is kind]

    def counts(self) -> dict[SwotKind, int]:
        return {kind: len(self.of(kind)) for kind in SwotKind}


class CrossStrategy(Enum):
    """クロス SWOT の戦略"""

    AGGRESSIVE = "積極化"
    DIFFERENTIATION = "差別化"
    TURNAROUND = "弱点強化"
    DEFENSIVE = "防衛・撤退"


# クロス SWOT の戦略ごとの、（内部の区分, 外部の区分）
CROSS_PAIRS = {
    CrossStrategy.AGGRESSIVE: (SwotKind.STRENGTH, SwotKind.OPPORTUNITY),
    CrossStrategy.DIFFERENTIATION: (SwotKind.STRENGTH, SwotKind.THREAT),
    CrossStrategy.TURNAROUND: (SwotKind.WEAKNESS, SwotKind.OPPORTUNITY),
    CrossStrategy.DEFENSIVE: (SwotKind.WEAKNESS, SwotKind.THREAT),
}


def cross_swot(
    analysis: SwotAnalysis,
) -> dict[CrossStrategy, list[tuple[SwotItem, SwotItem]]]:
    """戦略ごとに、内部の項目と外部の項目の、すべての組み合わせを返す。"""
    return {
        strategy: [
            (inner, outer)
            for inner in analysis.of(internal)
            for outer in analysis.of(external)
        ]
        for strategy, (internal, external) in CROSS_PAIRS.items()
    }

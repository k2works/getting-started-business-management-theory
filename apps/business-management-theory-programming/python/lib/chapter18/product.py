from dataclasses import dataclass, replace
from enum import Enum

from lib.chapter17.consumer import AdopterCategory


class ProductLayer(Enum):
    """製品の 3 層"""

    CORE = "製品の核"
    ACTUAL = "製品の形態"
    AUGMENTED = "製品の付随機能"


class ProductClass(Enum):
    """消費財の分類"""

    CONVENIENCE = "最寄品"
    SHOPPING = "買回品"
    SPECIALTY = "専門品"


@dataclass(frozen=True)
class ProductItem:
    """製品品目"""

    name: str
    line: str
    product_class: ProductClass


@dataclass(frozen=True)
class ProductMix:
    """プロダクト・ミックス"""

    products: tuple[ProductItem, ...]

    def __post_init__(self) -> None:
        names = [product.name for product in self.products]
        if len(names) != len(set(names)):
            raise ValueError("同じ名前の品目は 2 つ持てない")

    @property
    def width(self) -> int:
        """幅: 製品ラインの数。"""
        return len({product.line for product in self.products})

    def depth(self, line: str) -> int:
        """深さ: 製品ラインの中の品目の数。"""
        return sum(1 for product in self.products if product.line == line)

    def add(self, product: ProductItem) -> "ProductMix":
        return replace(self, products=(*self.products, product))


class PlcStage(Enum):
    """製品ライフサイクルの段階"""

    INTRODUCTION = "導入期"
    GROWTH = "成長期"
    MATURITY = "成熟期"
    DECLINE = "衰退期"


class PlcEvent(Enum):
    """製品ライフサイクルの出来事"""

    TAKE_OFF = "売上が急に伸び始める"
    SLOW_DOWN = "伸びが鈍る"
    DECLINE = "売上が減り始める"
    NEW_USE = "新しい用途が見つかる"


PLC_TRANSITIONS = {
    PlcStage.INTRODUCTION: {PlcEvent.TAKE_OFF: PlcStage.GROWTH},
    PlcStage.GROWTH: {PlcEvent.SLOW_DOWN: PlcStage.MATURITY},
    PlcStage.MATURITY: {
        PlcEvent.DECLINE: PlcStage.DECLINE,
        PlcEvent.NEW_USE: PlcStage.GROWTH,
    },
}


@dataclass(frozen=True)
class StagePolicy:
    """段階別の方針"""

    objective: str
    customers: tuple[AdopterCategory, ...]
    price: str
    channel: str


_A = AdopterCategory
PLC_POLICIES = {
    PlcStage.INTRODUCTION: StagePolicy(
        "製品を知ってもらい、試してもらう", (_A.INNOVATORS,), "コストに上乗せ", "選択的"
    ),
    PlcStage.GROWTH: StagePolicy(
        "シェアを最大にする", (_A.EARLY_ADOPTERS,), "市場浸透の価格", "開放的に広げる"
    ),
    PlcStage.MATURITY: StagePolicy(
        "シェアを守り、利益を最大にする",
        (_A.EARLY_MAJORITY, _A.LATE_MAJORITY),
        "競合に対抗する",
        "さらに開放的に",
    ),
    PlcStage.DECLINE: StagePolicy(
        "支出を減らし、収穫する", (_A.LAGGARDS,), "値下げ", "採算の悪い店を減らす"
    ),
}


def plc_policy(stage: PlcStage) -> StagePolicy:
    """製品ライフサイクルの段階ごとの、マーケティングの方針。"""
    return PLC_POLICIES[stage]


class BrandStrategy(Enum):
    """ブランド戦略"""

    LINE_EXTENSION = "ライン拡張"
    BRAND_EXTENSION = "ブランド拡張"
    MULTIBRAND = "マルチブランド"
    NEW_BRAND = "新ブランド"


def brand_strategy(new_category: bool, new_brand: bool) -> BrandStrategy:
    """製品カテゴリとブランド名が、それぞれ既存か新規かで、戦略を決める。"""
    match (new_category, new_brand):
        case (False, False):
            return BrandStrategy.LINE_EXTENSION
        case (True, False):
            return BrandStrategy.BRAND_EXTENSION
        case (False, True):
            return BrandStrategy.MULTIBRAND
        case _:
            return BrandStrategy.NEW_BRAND

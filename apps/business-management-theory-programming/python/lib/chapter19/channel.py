from dataclasses import dataclass
from enum import Enum

from lib.chapter18.product import ProductClass


def transaction_count(makers: int, retailers: int, wholesalers: int = 0) -> int:
    """取引の数。卸がなければ メーカー × 小売、あれば 卸 × (メーカー ＋ 小売)。"""
    if makers < 1 or retailers < 1:
        raise ValueError("メーカーと小売は 1 以上でなければならない")
    if wholesalers < 0:
        raise ValueError("卸は 0 以上でなければならない")
    if wholesalers == 0:
        return makers * retailers
    return wholesalers * (makers + retailers)


@dataclass(frozen=True)
class Trader:
    """取引の相手"""

    name: str
    trades_with: tuple["Trader", ...] = ()


def direct_channel(
    makers: tuple[Trader, ...], retailers: tuple[Trader, ...]
) -> tuple[Trader, ...]:
    """卸を通さず、小売がすべてのメーカーと取引する。"""
    return tuple(Trader(retailer.name, makers) for retailer in retailers)


def wholesale_channel(
    makers: tuple[Trader, ...], retailers: tuple[Trader, ...], name: str
) -> Trader:
    """卸が、すべてのメーカーとすべての小売と取引する。"""
    return Trader(name, (*makers, *retailers))


def transactions(traders: tuple[Trader, ...]) -> int:
    """取引の線の数。"""
    return sum(len(trader.trades_with) for trader in traders)


class ChannelWidth(Enum):
    """チャネルの幅"""

    INTENSIVE = "開放的チャネル"
    SELECTIVE = "選択的チャネル"
    EXCLUSIVE = "排他的チャネル"


CHANNEL_FOR_CLASS = {
    ProductClass.CONVENIENCE: ChannelWidth.INTENSIVE,
    ProductClass.SHOPPING: ChannelWidth.SELECTIVE,
    ProductClass.SPECIALTY: ChannelWidth.EXCLUSIVE,
}


def channel_width(product_class: ProductClass) -> ChannelWidth:
    """製品の分類に合う、チャネルの幅。"""
    return CHANNEL_FOR_CLASS[product_class]


class VmsType(Enum):
    """垂直的マーケティング・システム"""

    ADMINISTERED = ("管理型", 1)
    CONTRACTUAL = ("契約型", 2)
    CORPORATE = ("企業型", 3)

    def __init__(self, label: str, control: int) -> None:
        self.label = label
        self.control = control

    def stronger_than(self, other: "VmsType") -> bool:
        """統制（チャネルを支配する力）が強いか。"""
        return self.control > other.control

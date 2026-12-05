from enum import Enum
from fractions import Fraction


def price_elasticity(
    old_price: int, new_price: int, old_quantity: int, new_quantity: int
) -> float:
    """需要の価格弾力性 = |需要の変化率 ÷ 価格の変化率|（この記事は大きさで表す）。"""
    if min(old_price, new_price, old_quantity, new_quantity) <= 0:
        raise ValueError("価格と需要は正でなければならない")
    if old_price == new_price:
        raise ValueError("価格が変わっていないので、弾力性は求められない")
    quantity_rate = Fraction(new_quantity - old_quantity, old_quantity)
    price_rate = Fraction(new_price - old_price, old_price)
    return float(abs(quantity_rate / price_rate))


def revenue_ratio(price_cut: float, elasticity: float) -> float:
    """値下げの後の売上 ÷ 値下げの前の売上（弾力性が一定とみた見積もり）。

    価格は (1 − 値下げ幅) 倍、需要は (1 + 弾力性 × 値下げ幅) 倍になる。
    """
    if not 0 <= price_cut < 1:
        raise ValueError("値下げ幅は 0 以上 1 未満")
    if elasticity < 0:
        raise ValueError("弾力性は 0 以上（この記事は大きさで表す）")
    return (1 - price_cut) * (1 + elasticity * price_cut)


class PricingPolicy(Enum):
    """新製品の価格の方針"""

    SKIMMING = "上澄み吸収価格"
    PENETRATION = "市場浸透価格"


def pricing_policy(
    price_sensitive: bool, scale_economies: bool, easy_to_imitate: bool
) -> PricingPolicy:
    """3 つの条件のうち 2 つ以上が当てはまれば、市場浸透価格にする（この記事の決め方）。

    価格に敏感な市場、量でコストが下がる、まねされやすい、は低い価格で早く広げる理由になる。
    """
    reasons = [price_sensitive, scale_economies, easy_to_imitate]
    if sum(reasons) >= 2:
        return PricingPolicy.PENETRATION
    return PricingPolicy.SKIMMING

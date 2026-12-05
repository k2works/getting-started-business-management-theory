from enum import Enum


class PromotionStrategy(Enum):
    """プロモーションの戦略"""

    PUSH = "プッシュ戦略"
    PULL = "プル戦略"


class PromotionTool(Enum):
    """プロモーション・ミックスの手段"""

    ADVERTISING = "広告"
    PUBLICITY = "パブリシティ"
    PERSONAL_SELLING = "人的販売"
    SALES_PROMOTION = "販売促進"


def promotion_strategy(chosen_before_store: bool) -> PromotionStrategy:
    """店に来る前にブランドを決める製品はプル、店で決める製品はプッシュ。"""
    return PromotionStrategy.PULL if chosen_before_store else PromotionStrategy.PUSH


PROMOTION_TOOLS = {
    PromotionStrategy.PUSH: (
        PromotionTool.PERSONAL_SELLING,
        PromotionTool.SALES_PROMOTION,
    ),
    PromotionStrategy.PULL: (PromotionTool.ADVERTISING, PromotionTool.PUBLICITY),
}


def gross_rating_points(reach_percent: float, frequency: float) -> float:
    """延べ視聴率（GRP）= リーチ（%）× フリークエンシー（平均の接触回数）。"""
    if not 0 <= reach_percent <= 100:
        raise ValueError("リーチは 0 以上 100 以下の %")
    if frequency < 0:
        raise ValueError("フリークエンシーは 0 以上")
    return reach_percent * frequency


def lifetime_value(
    annual_profit: float, retention: float, discount: float, years: int
) -> float:
    """顧客生涯価値（LTV）。t 年目（0 から）の利益に、続く確率と割引を掛けて足す。

    続く確率は継続率の t 乗、割引は (1 + 割引率) の t 乗で割る（この記事の定義）。
    """
    if not 0 <= retention <= 1:
        raise ValueError("継続率は 0 以上 1 以下")
    if discount < 0:
        raise ValueError("割引率は 0 以上")
    if years < 1:
        raise ValueError("年数は 1 以上")
    return sum(annual_profit * retention**t / (1 + discount) ** t for t in range(years))

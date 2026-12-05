from enum import Enum


class PpmCell(Enum):
    """PPM のセル"""

    STAR = "花形"
    CASH_COW = "金のなる木"
    QUESTION_MARK = "問題児"
    DOG = "負け犬"


def relative_market_share(own_share: float, largest_rival_share: float) -> float:
    """相対的市場シェア = 自社のシェア ÷ 自社を除いた最大の競合のシェア"""
    if largest_rival_share <= 0:
        raise ValueError("競合のシェアが 0 より大きくなければ、求められない")
    return own_share / largest_rival_share


def classify_ppm(
    market_growth: float,
    relative_share: float,
    growth_threshold: float = 10.0,
    share_threshold: float = 1.0,
) -> PpmCell:
    """市場成長率（%）と相対的市場シェアで、セルを決める。基準ちょうどは高い側。"""
    high_growth = market_growth >= growth_threshold
    high_share = relative_share >= share_threshold
    match (high_growth, high_share):
        case (True, True):
            return PpmCell.STAR
        case (False, True):
            return PpmCell.CASH_COW
        case (True, False):
            return PpmCell.QUESTION_MARK
        case _:
            return PpmCell.DOG


class MarketEvent(Enum):
    """市場の出来事"""

    SHARE_UP = "シェアが上がる"
    SHARE_DOWN = "シェアが下がる"
    GROWTH_SLOWS = "市場の成長が鈍る"


# 遷移の表: 今のセル -> 出来事 -> 次のセル
PPM_TRANSITIONS = {
    PpmCell.QUESTION_MARK: {
        MarketEvent.SHARE_UP: PpmCell.STAR,
        MarketEvent.GROWTH_SLOWS: PpmCell.DOG,
    },
    PpmCell.STAR: {
        MarketEvent.GROWTH_SLOWS: PpmCell.CASH_COW,
        MarketEvent.SHARE_DOWN: PpmCell.QUESTION_MARK,
    },
    PpmCell.CASH_COW: {MarketEvent.SHARE_DOWN: PpmCell.DOG},
    PpmCell.DOG: {MarketEvent.SHARE_UP: PpmCell.CASH_COW},
}


def next_cell(cell: PpmCell, event: MarketEvent) -> PpmCell:
    """遷移の表で、出来事の後のセルを返す。表にない組み合わせは ValueError。"""
    transitions = PPM_TRANSITIONS[cell]
    if event not in transitions:
        raise ValueError(f"{cell.value} に {event.value} の移り変わりはない")
    return transitions[event]

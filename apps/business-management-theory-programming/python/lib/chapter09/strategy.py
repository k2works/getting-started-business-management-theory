from enum import Enum


class GenericStrategy(Enum):
    """競争の基本戦略"""

    COST_LEADERSHIP = "コストリーダーシップ"
    DIFFERENTIATION = "差別化"
    COST_FOCUS = "コスト集中"
    DIFFERENTIATION_FOCUS = "差別化集中"


def classify_generic_strategy(broad_target: bool, low_cost: bool) -> GenericStrategy:
    """戦略の対象（市場全体か特定の市場か）と、優位の源泉（低いコストか特徴か）で決める。"""
    match (broad_target, low_cost):
        case (True, True):
            return GenericStrategy.COST_LEADERSHIP
        case (True, False):
            return GenericStrategy.DIFFERENTIATION
        case (False, True):
            return GenericStrategy.COST_FOCUS
        case _:
            return GenericStrategy.DIFFERENTIATION_FOCUS

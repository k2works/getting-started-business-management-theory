from enum import Enum


class AssaelType(Enum):
    """購買行動の類型"""

    COMPLEX = "複雑な購買行動"
    DISSONANCE_REDUCING = "不協和低減型の購買行動"
    VARIETY_SEEKING = "バラエティ・シーキング型の購買行動"
    HABITUAL = "習慣的な購買行動"


def assael_type(high_involvement: bool, brand_difference: bool) -> AssaelType:
    """関与の高さと、ブランドの間の差の大きさで、購買行動の類型を決める。"""
    match (high_involvement, brand_difference):
        case (True, True):
            return AssaelType.COMPLEX
        case (True, False):
            return AssaelType.DISSONANCE_REDUCING
        case (False, True):
            return AssaelType.VARIETY_SEEKING
        case _:
            return AssaelType.HABITUAL


class Loyalty(Enum):
    """顧客ロイヤルティ"""

    TRUE = "真のロイヤルティ"
    LATENT = "潜在的なロイヤルティ"
    SPURIOUS = "見せかけのロイヤルティ"
    NONE = "ロイヤルティなし"


def loyalty(high_attitude: bool, repeat: bool) -> Loyalty:
    """相対的な態度（好み）の高さと、くり返し買うかで、ロイヤルティを決める。"""
    match (high_attitude, repeat):
        case (True, True):
            return Loyalty.TRUE
        case (True, False):
            return Loyalty.LATENT
        case (False, True):
            return Loyalty.SPURIOUS
        case _:
            return Loyalty.NONE


class AdopterCategory(Enum):
    """採用者区分"""

    INNOVATORS = ("革新者", 0.025)
    EARLY_ADOPTERS = ("初期採用者", 0.135)
    EARLY_MAJORITY = ("前期多数採用者", 0.34)
    LATE_MAJORITY = ("後期多数採用者", 0.34)
    LAGGARDS = ("採用遅滞者", 0.16)

    def __init__(self, label: str, share: float) -> None:
        self.label = label
        self.share = share


def adopter_category(earlier_share: float) -> AdopterCategory:
    """先に採用した人の割合（0 以上 1 未満）から、採用者区分を決める。"""
    if not 0 <= earlier_share < 1:
        raise ValueError("先に採用した人の割合は 0 以上 1 未満")
    *earlier, last = AdopterCategory
    cumulative = 0.0
    for category in earlier:
        cumulative = round(cumulative + category.share, 3)
        if earlier_share < cumulative:
            return category
    return last


class TargetingType(Enum):
    """ターゲティングの型"""

    UNDIFFERENTIATED = "無差別型"
    DIFFERENTIATED = "差別型"
    CONCENTRATED = "集中型"


def targeting_type(segments: int, targeted: int, mixes: int) -> TargetingType:
    """市場の数、狙う市場の数、マーケティング・ミックスの数で、型を決める。"""
    if not 1 <= targeted <= segments:
        raise ValueError("狙う市場の数は 1 以上、市場の数以下")
    if targeted == 1 and mixes == 1:
        return TargetingType.CONCENTRATED
    if targeted == segments and mixes == 1:
        return TargetingType.UNDIFFERENTIATED
    if mixes == targeted:
        return TargetingType.DIFFERENTIATED
    raise ValueError("マーケティング・ミックスの数が、どの型にも合わない")


class DecisionStage(Enum):
    """購買意思決定の段階"""

    NEED_RECOGNITION = "問題認識"
    INFORMATION_SEARCH = "情報探索"
    EVALUATION = "代替品の評価"
    PURCHASE = "購買決定"
    POST_PURCHASE = "購買後の行動"


class DecisionEvent(Enum):
    """購買意思決定の出来事"""

    SEARCH = "情報を集める"
    COMPARE = "比べる"
    NEED_MORE = "情報が足りない"
    CHOOSE = "選んで買う"
    USE = "使って評価する"


DECISION_TRANSITIONS = {
    DecisionStage.NEED_RECOGNITION: {
        DecisionEvent.SEARCH: DecisionStage.INFORMATION_SEARCH
    },
    DecisionStage.INFORMATION_SEARCH: {DecisionEvent.COMPARE: DecisionStage.EVALUATION},
    DecisionStage.EVALUATION: {
        DecisionEvent.NEED_MORE: DecisionStage.INFORMATION_SEARCH,
        DecisionEvent.CHOOSE: DecisionStage.PURCHASE,
    },
    DecisionStage.PURCHASE: {DecisionEvent.USE: DecisionStage.POST_PURCHASE},
}

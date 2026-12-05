from enum import Enum


class LifecycleStage(Enum):
    """組織のライフサイクルの段階"""

    ENTREPRENEURIAL = "起業者段階"
    COLLECTIVITY = "共同体段階"
    FORMALIZATION = "公式化段階"
    ELABORATION = "精巧化段階"


class GrowthCrisis(Enum):
    """成長の危機"""

    NEED_FOR_LEADERSHIP = "リーダーシップの危機"
    NEED_FOR_DELEGATION = "権限委譲の危機"
    RED_TAPE = "官僚主義の危機"


LIFECYCLE_TRANSITIONS = {
    LifecycleStage.ENTREPRENEURIAL: {
        GrowthCrisis.NEED_FOR_LEADERSHIP: LifecycleStage.COLLECTIVITY
    },
    LifecycleStage.COLLECTIVITY: {
        GrowthCrisis.NEED_FOR_DELEGATION: LifecycleStage.FORMALIZATION
    },
    LifecycleStage.FORMALIZATION: {GrowthCrisis.RED_TAPE: LifecycleStage.ELABORATION},
}


class ChangePhase(Enum):
    """組織変革の段階"""

    UNFREEZING = "解凍"
    MOVING = "変化"
    REFREEZING = "再凍結"


class ChangeEvent(Enum):
    """組織変革の出来事"""

    TRY_NEW_WAYS = "新しいやり方を試す"
    EMBED_NEW_WAYS = "新しいやり方を定着させる"
    NEW_NEED = "次の変革の必要に気づく"


CHANGE_TRANSITIONS = {
    ChangePhase.UNFREEZING: {ChangeEvent.TRY_NEW_WAYS: ChangePhase.MOVING},
    ChangePhase.MOVING: {ChangeEvent.EMBED_NEW_WAYS: ChangePhase.REFREEZING},
    ChangePhase.REFREEZING: {ChangeEvent.NEW_NEED: ChangePhase.UNFREEZING},
}

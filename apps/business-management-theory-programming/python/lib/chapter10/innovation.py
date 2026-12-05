from enum import Enum


class AuPhase(Enum):
    """A-U モデルの段階"""

    FLUID = "流動期"
    TRANSITIONAL = "移行期"
    SPECIFIC = "固定期"


class InnovationEvent(Enum):
    """産業の出来事"""

    DOMINANT_DESIGN = "ドミナントデザインが現れる"
    PROCESS_FIXED = "生産の工程が定まる"


AU_TRANSITIONS = {
    AuPhase.FLUID: {InnovationEvent.DOMINANT_DESIGN: AuPhase.TRANSITIONAL},
    AuPhase.TRANSITIONAL: {InnovationEvent.PROCESS_FIXED: AuPhase.SPECIFIC},
}

INNOVATION_FOCUS = {
    AuPhase.FLUID: "製品のイノベーション",
    AuPhase.TRANSITIONAL: "工程のイノベーション",
    AuPhase.SPECIFIC: "製品と工程の小さな改良",
}

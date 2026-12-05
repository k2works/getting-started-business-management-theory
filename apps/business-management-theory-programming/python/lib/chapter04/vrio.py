from dataclasses import dataclass
from enum import Enum


class CompetitiveImplication(Enum):
    """競争上の意味"""

    DISADVANTAGE = "競争劣位"
    PARITY = "競争均衡"
    TEMPORARY_ADVANTAGE = "一時的な競争優位"
    UNEXPLOITED_ADVANTAGE = "活かしきれていない競争優位"
    SUSTAINED_ADVANTAGE = "持続的な競争優位"


@dataclass(frozen=True)
class VrioAssessment:
    """VRIO 分析"""

    resource: str
    valuable: bool
    rare: bool
    inimitable: bool
    organized: bool

    def implication(self) -> CompetitiveImplication:
        return competitive_implication(self)


def competitive_implication(assessment: VrioAssessment) -> CompetitiveImplication:
    """V → R → I → O の順に問い、最初の「いいえ」で競争上の意味を決める。"""
    if not assessment.valuable:
        return CompetitiveImplication.DISADVANTAGE
    if not assessment.rare:
        return CompetitiveImplication.PARITY
    if not assessment.inimitable:
        return CompetitiveImplication.TEMPORARY_ADVANTAGE
    if not assessment.organized:
        return CompetitiveImplication.UNEXPLOITED_ADVANTAGE
    return CompetitiveImplication.SUSTAINED_ADVANTAGE


def sustained_resources(assessments: list[VrioAssessment]) -> list[str]:
    """持続的な競争優位になる経営資源の名前を、並びの順に返す。"""
    return [
        assessment.resource
        for assessment in assessments
        if assessment.implication() is CompetitiveImplication.SUSTAINED_ADVANTAGE
    ]

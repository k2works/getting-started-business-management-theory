from collections.abc import Mapping
from dataclasses import dataclass
from enum import Enum


class Force(Enum):
    """競争要因"""

    NEW_ENTRANTS = "新規参入の脅威"
    SUBSTITUTES = "代替品の脅威"
    BUYERS = "買い手の交渉力"
    SUPPLIERS = "売り手の交渉力"
    RIVALRY = "業界内の競争"


@dataclass(frozen=True)
class FiveForcesAssessment:
    """5 つの競争要因の評価"""

    industry: str
    ratings: Mapping[Force, int]

    def __post_init__(self) -> None:
        if set(self.ratings) != set(Force):
            raise ValueError("5 つの競争要因をすべて評価する")
        if any(not 1 <= rating <= 5 for rating in self.ratings.values()):
            raise ValueError("評価は 1 以上 5 以下でなければならない")

    def strongest(self) -> list[Force]:
        top = max(self.ratings.values())
        return [force for force in Force if self.ratings[force] == top]

    def pressure(self) -> int:
        return sum(self.ratings.values())


class CompetitivePosition(Enum):
    """競争地位"""

    LEADER = "リーダー"
    CHALLENGER = "チャレンジャー"
    NICHER = "ニッチャー"
    FOLLOWER = "フォロワー"


def classify_position(
    large_resources: bool, unique_resources: bool
) -> CompetitivePosition:
    """経営資源の量（多いか）と質（独自性が高いか）で、競争地位を決める。"""
    match (large_resources, unique_resources):
        case (True, True):
            return CompetitivePosition.LEADER
        case (True, False):
            return CompetitivePosition.CHALLENGER
        case (False, True):
            return CompetitivePosition.NICHER
        case _:
            return CompetitivePosition.FOLLOWER


POSITION_POLICY = {
    CompetitivePosition.LEADER: "市場全体を広げ、全方位でシェアを守る",
    CompetitivePosition.CHALLENGER: "リーダーと違う価値で、シェアを奪う",
    CompetitivePosition.NICHER: "特定の市場に集中し、その中で首位になる",
    CompetitivePosition.FOLLOWER: "上位の企業に学び、費用を抑えて利益を出す",
}

from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum


class Favorableness(Enum):
    """状況の有利さ"""

    HIGH = "有利"
    MODERATE = "中程度"
    LOW = "不利"


class Maturity(Enum):
    """部下の成熟度"""

    M1 = "低い"
    M2 = "やや低い"
    M3 = "やや高い"
    M4 = "高い"


@dataclass(frozen=True)
class Situation:
    """リーダーの置かれた状況"""

    favorableness: Favorableness
    maturity: Maturity


class LeadershipStyle(Enum):
    """リーダーシップのスタイル"""

    TASK = "タスク志向"
    RELATIONSHIP = "人間関係志向"
    TELLING = "教示的"
    SELLING = "説得的"
    PARTICIPATING = "参加的"
    DELEGATING = "委任的"


def fiedler_style(situation: Situation) -> LeadershipStyle:
    """フィードラー: 状況が有利か不利ならタスク志向、中程度なら人間関係志向。"""
    if situation.favorableness is Favorableness.MODERATE:
        return LeadershipStyle.RELATIONSHIP
    return LeadershipStyle.TASK


SL_STYLES = {
    Maturity.M1: LeadershipStyle.TELLING,
    Maturity.M2: LeadershipStyle.SELLING,
    Maturity.M3: LeadershipStyle.PARTICIPATING,
    Maturity.M4: LeadershipStyle.DELEGATING,
}


def situational_style(situation: Situation) -> LeadershipStyle:
    """SL 理論: 部下の成熟度に合わせて、スタイルを選ぶ。"""
    return SL_STYLES[situation.maturity]


@dataclass
class Leader:
    """リーダー"""

    name: str
    policy: Callable[[Situation], LeadershipStyle]

    def style_for(self, situation: Situation) -> LeadershipStyle:
        return self.policy(situation)


class PmType(Enum):
    """PM 理論の類型"""

    PM = "PM 型"
    P = "Pm 型"
    M = "pM 型"
    NONE = "pm 型"


def pm_type(performance_high: bool, maintenance_high: bool) -> PmType:
    """目標達成（P）と集団維持（M）の働きの高さで、類型を決める。"""
    match (performance_high, maintenance_high):
        case (True, True):
            return PmType.PM
        case (True, False):
            return PmType.P
        case (False, True):
            return PmType.M
        case _:
            return PmType.NONE

from enum import Enum


class Knowledge(Enum):
    """知識の種類"""

    TACIT = "暗黙知"
    EXPLICIT = "形式知"

    def opposite(self) -> "Knowledge":
        if self is Knowledge.TACIT:
            return Knowledge.EXPLICIT
        return Knowledge.TACIT


class SeciMode(Enum):
    """知識変換の様式"""

    SOCIALIZATION = "共同化"
    EXTERNALIZATION = "表出化"
    COMBINATION = "連結化"
    INTERNALIZATION = "内面化"


# 様式 -> （変換の元の知識, 変換の先の知識）
SECI_CONVERSIONS = {
    SeciMode.SOCIALIZATION: (Knowledge.TACIT, Knowledge.TACIT),
    SeciMode.EXTERNALIZATION: (Knowledge.TACIT, Knowledge.EXPLICIT),
    SeciMode.COMBINATION: (Knowledge.EXPLICIT, Knowledge.EXPLICIT),
    SeciMode.INTERNALIZATION: (Knowledge.EXPLICIT, Knowledge.TACIT),
}


def seci_mode(source: Knowledge, target: Knowledge) -> SeciMode:
    """変換の元と先の知識の組で、様式を決める。"""
    return next(m for m, pair in SECI_CONVERSIONS.items() if pair == (source, target))


def next_mode(mode: SeciMode) -> SeciMode:
    """次の様式は、今の変換の先の知識から始まり、今の元と違う知識に変える。"""
    source, target = SECI_CONVERSIONS[mode]
    return seci_mode(target, source.opposite())

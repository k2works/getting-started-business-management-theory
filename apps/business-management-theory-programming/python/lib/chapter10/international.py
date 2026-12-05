from enum import Enum


class IrPosition(Enum):
    """I-R フレームワークの類型"""

    GLOBAL = "グローバル"
    MULTINATIONAL = "マルチナショナル"
    TRANSNATIONAL = "トランスナショナル"
    INTERNATIONAL = "インターナショナル"


def classify_ir(global_integration: bool, local_responsiveness: bool) -> IrPosition:
    """世界での統合の要請と、各国への適応の要請の強さで、類型を決める。"""
    match (global_integration, local_responsiveness):
        case (True, True):
            return IrPosition.TRANSNATIONAL
        case (True, False):
            return IrPosition.GLOBAL
        case (False, True):
            return IrPosition.MULTINATIONAL
        case _:
            return IrPosition.INTERNATIONAL

from enum import Enum


class GrowthVector(Enum):
    """成長ベクトル"""

    MARKET_PENETRATION = "市場浸透"
    MARKET_DEVELOPMENT = "市場開拓"
    PRODUCT_DEVELOPMENT = "製品開発"
    DIVERSIFICATION = "多角化"


def classify_growth(new_market: bool, new_product: bool) -> GrowthVector:
    """市場と製品が、それぞれ既存か新規かで、成長ベクトルを決める。"""
    match (new_market, new_product):
        case (False, False):
            return GrowthVector.MARKET_PENETRATION
        case (True, False):
            return GrowthVector.MARKET_DEVELOPMENT
        case (False, True):
            return GrowthVector.PRODUCT_DEVELOPMENT
        case _:
            return GrowthVector.DIVERSIFICATION

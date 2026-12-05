from dataclasses import dataclass
from enum import Enum

from lib.chapter05.ppm import PpmCell, classify_ppm


@dataclass(frozen=True)
class Domain:
    """事業ドメイン"""

    customers: str
    needs: str
    technology: str


class DiversificationType(Enum):
    """多角化の型"""

    RELATED = "関連型"
    UNRELATED = "非関連型"


def diversification_type(current: Domain, new: Domain) -> DiversificationType:
    """顧客か技術のどちらかを共有すれば関連型、どちらも共有しなければ非関連型。"""
    if current.customers == new.customers or current.technology == new.technology:
        return DiversificationType.RELATED
    return DiversificationType.UNRELATED


@dataclass
class Business:
    """事業"""

    business_id: str
    name: str
    domain: Domain
    sales: int
    market_growth: float
    relative_share: float

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Business) and other.business_id == self.business_id

    def __hash__(self) -> int:
        return hash(self.business_id)

    def ppm_cell(self) -> PpmCell:
        return classify_ppm(self.market_growth, self.relative_share)


@dataclass
class Portfolio:
    """事業ポートフォリオ"""

    company_name: str
    businesses: tuple[Business, ...] = ()

    def add(self, business: Business) -> None:
        if business in self.businesses:
            raise ValueError(f"事業 {business.business_id} は、すでにある")
        self.businesses = (*self.businesses, business)

    def find(self, business_id: str) -> Business:
        for business in self.businesses:
            if business.business_id == business_id:
                return business
        raise ValueError(f"事業 {business_id} はない")

    def change_sales(self, business_id: str, sales: int) -> None:
        if sales < 0:
            raise ValueError("売上高は 0 以上でなければならない")
        self.find(business_id).sales = sales

    def total_sales(self) -> int:
        return sum(business.sales for business in self.businesses)

    def sales_share(self, business_id: str) -> float:
        total = self.total_sales()
        if total == 0:
            raise ValueError("売上高の合計が 0 なので、構成比は求められない")
        return self.find(business_id).sales / total

    def cells(self) -> dict[PpmCell, list[str]]:
        return {
            cell: [b.name for b in self.businesses if b.ppm_cell() is cell]
            for cell in PpmCell
        }

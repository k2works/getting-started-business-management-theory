from dataclasses import dataclass


def value_added(sales: int, purchases: int) -> int:
    """付加価値 = 売上高 − 外部から買った額 を返す。企業が新しく生み出した価値。"""
    if sales < 0:
        raise ValueError("売上高は 0 以上でなければならない")
    if purchases < 0:
        raise ValueError("外部から買った額は 0 以上でなければならない")
    return sales - purchases


def value_added_ratio(sales: int, purchases: int) -> float:
    """付加価値率 = 付加価値 ÷ 売上高 を返す。売上高のうち、自社で生み出した割合。"""
    if sales <= 0:
        raise ValueError("売上高が 0 より大きくなければ、付加価値率は求められない")
    return value_added(sales, purchases) / sales


@dataclass
class Company:
    """企業"""

    name: str
    sales: int
    purchases: int

    def value_added(self) -> int:
        return value_added(self.sales, self.purchases)

    def value_added_ratio(self) -> float:
        return value_added_ratio(self.sales, self.purchases)

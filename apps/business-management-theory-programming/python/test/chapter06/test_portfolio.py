import dataclasses

import pytest

from lib.chapter05.ppm import PpmCell
from lib.chapter06.portfolio import (
    Business,
    DiversificationType,
    Domain,
    Portfolio,
    diversification_type,
)

KITCHEN = Domain("飲食店", "早く大量に調理したい", "加熱の制御")
HOME = Domain("家庭", "手軽においしく作りたい", "加熱の制御")
SERVICE = Domain("家庭", "献立を考える手間を減らしたい", "アプリと通信")
PARTS = Domain("機械の会社", "部品を安く作りたい", "金属の加工")


def test_ドメインは誰に何をどのようにの3つが同じなら等しい() -> None:
    assert Domain("家庭", "手軽においしく作りたい", "加熱の制御") == HOME


def test_ドメインは作った後で変えられない() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        HOME.customers = "飲食店"  # type: ignore[misc]


def test_技術を共有する多角化は関連型() -> None:
    assert diversification_type(KITCHEN, HOME) is DiversificationType.RELATED


def test_顧客を共有する多角化は関連型() -> None:
    assert diversification_type(HOME, SERVICE) is DiversificationType.RELATED


def test_顧客も技術も共有しない多角化は非関連型() -> None:
    assert diversification_type(KITCHEN, PARTS) is DiversificationType.UNRELATED


def _business(business_id: str = "B1", sales: int = 4800) -> Business:
    return Business(business_id, "業務用厨房機器", KITCHEN, sales, 2.0, 1.6)


def test_事業は売上高が違っても番号が同じなら同じ事業() -> None:
    assert _business("B1", sales=4800) == _business("B1", sales=5000)


def test_事業は属性が同じでも番号が違えば別の事業() -> None:
    assert _business("B1") != _business("B2")
    assert _business("B1") != "B1"


def test_同じ番号の事業は集合で1つに数える() -> None:
    assert len({_business("B1", 4800), _business("B1", 5000)}) == 1


def test_事業はPPMのセルを求められる() -> None:
    assert _business().ppm_cell() is PpmCell.CASH_COW


def _portfolio() -> Portfolio:
    portfolio = Portfolio("架空商事")
    portfolio.add(Business("B1", "業務用厨房機器", KITCHEN, 4800, 2.0, 1.6))
    portfolio.add(Business("B2", "家庭用調理家電", HOME, 2600, 12.0, 1.3))
    portfolio.add(Business("B3", "献立サービス", SERVICE, 600, 25.0, 0.4))
    portfolio.add(Business("B4", "部品の受託加工", PARTS, 1000, 1.0, 0.5))
    return portfolio


def test_事業ポートフォリオに事業を加えて番号で探せる() -> None:
    assert _portfolio().find("B3").name == "献立サービス"


def test_同じ番号の事業は加えられない() -> None:
    portfolio = _portfolio()
    with pytest.raises(ValueError, match="事業 B1 は、すでにある"):
        portfolio.add(_business("B1"))


def test_ない番号の事業は探せない() -> None:
    with pytest.raises(ValueError, match="事業 B9 はない"):
        _portfolio().find("B9")


def test_事業の売上高は集約の根を通して変える() -> None:
    portfolio = _portfolio()
    portfolio.change_sales("B3", 900)
    assert portfolio.find("B3").sales == 900


def test_売上高を負にはできない() -> None:
    with pytest.raises(ValueError, match="売上高は 0 以上"):
        _portfolio().change_sales("B3", -1)


def test_売上高は0にできる() -> None:
    portfolio = _portfolio()
    portfolio.change_sales("B3", 0)
    assert portfolio.find("B3").sales == 0


def test_事業ポートフォリオの売上高は事業の売上高の合計() -> None:
    assert _portfolio().total_sales() == 9000


def test_事業の売上高の構成比() -> None:
    assert _portfolio().sales_share("B1") == pytest.approx(4800 / 9000)


def test_事業のない事業ポートフォリオは構成比を求められない() -> None:
    with pytest.raises(ValueError, match="売上高の合計が 0"):
        Portfolio("架空商事").sales_share("B1")


def test_PPMのセルごとに事業の名前を並べる() -> None:
    assert _portfolio().cells() == {
        PpmCell.STAR: ["家庭用調理家電"],
        PpmCell.CASH_COW: ["業務用厨房機器"],
        PpmCell.QUESTION_MARK: ["献立サービス"],
        PpmCell.DOG: ["部品の受託加工"],
    }

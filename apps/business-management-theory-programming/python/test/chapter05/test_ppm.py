import pytest

from lib.chapter05.ppm import (
    MarketEvent,
    PpmCell,
    classify_ppm,
    next_cell,
    relative_market_share,
)


def test_相対的市場シェアは自社のシェアを最大の競合のシェアで割った値() -> None:
    assert relative_market_share(own_share=30, largest_rival_share=20) == 1.5


def test_割り切れない相対的市場シェアは小数になる() -> None:
    assert relative_market_share(10, 30) == pytest.approx(1 / 3)


def test_シェアを割合で渡しても求められる() -> None:
    assert relative_market_share(own_share=0.2, largest_rival_share=0.5) == 0.4


def test_競合のシェアが0より大きくなければ相対的市場シェアは求められない() -> None:
    with pytest.raises(ValueError, match="競合のシェアが 0 より大きく"):
        relative_market_share(own_share=30, largest_rival_share=0)


def test_成長率が高くシェアも高ければ花形() -> None:
    assert classify_ppm(market_growth=15, relative_share=1.5) is PpmCell.STAR


def test_成長率が低くシェアが高ければ金のなる木() -> None:
    assert classify_ppm(market_growth=3, relative_share=1.5) is PpmCell.CASH_COW


def test_成長率が高くシェアが低ければ問題児() -> None:
    assert classify_ppm(market_growth=15, relative_share=0.5) is PpmCell.QUESTION_MARK


def test_成長率が低くシェアも低ければ負け犬() -> None:
    assert classify_ppm(market_growth=3, relative_share=0.5) is PpmCell.DOG


def test_基準ちょうどの値は高い側に入れる() -> None:
    assert classify_ppm(market_growth=10, relative_share=1.0) is PpmCell.STAR
    assert classify_ppm(market_growth=9.9, relative_share=0.99) is PpmCell.DOG


def test_基準の値は引数で変えられる() -> None:
    cell = classify_ppm(market_growth=8, relative_share=1.5, growth_threshold=5)
    assert cell is PpmCell.STAR


def test_問題児はシェアが上がると花形になる() -> None:
    assert next_cell(PpmCell.QUESTION_MARK, MarketEvent.SHARE_UP) is PpmCell.STAR


def test_花形は市場の成長が鈍ると金のなる木になる() -> None:
    cell = next_cell(PpmCell.STAR, MarketEvent.GROWTH_SLOWS)
    assert cell is PpmCell.CASH_COW


def test_表にない移り変わりは起こらない() -> None:
    with pytest.raises(ValueError, match="金のなる木 に 市場の成長が鈍る"):
        next_cell(PpmCell.CASH_COW, MarketEvent.GROWTH_SLOWS)

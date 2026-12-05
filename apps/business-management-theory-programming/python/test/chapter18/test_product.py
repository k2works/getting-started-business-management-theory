import dataclasses

import pytest

from lib.chapter12.state_machine import StateMachine
from lib.chapter17.consumer import AdopterCategory
from lib.chapter18.product import (
    PLC_TRANSITIONS,
    BrandStrategy,
    PlcEvent,
    PlcStage,
    ProductClass,
    ProductItem,
    ProductLayer,
    ProductMix,
    brand_strategy,
    plc_policy,
)


def mix() -> ProductMix:
    return ProductMix(
        (
            ProductItem("電気ケトル", "湯沸かし", ProductClass.CONVENIENCE),
            ProductItem("浄水フィルター", "湯沸かし", ProductClass.CONVENIENCE),
            ProductItem("炊飯器", "調理", ProductClass.SHOPPING),
            ProductItem("スマート調理鍋", "調理", ProductClass.SHOPPING),
            ProductItem("オーブンレンジ", "調理", ProductClass.SPECIALTY),
        )
    )


def test_製品の3層は内側から核と形態と付随機能() -> None:
    assert [layer.value for layer in ProductLayer] == [
        "製品の核",
        "製品の形態",
        "製品の付随機能",
    ]


def test_幅は製品ラインの数で深さはライン内の品目の数() -> None:
    assert mix().width == 2
    assert mix().depth("調理") == 3
    assert mix().depth("湯沸かし") == 2
    assert mix().depth("掃除") == 0


def test_同じ名前の品目は2つ持てない() -> None:
    kettle = ProductItem("電気ケトル", "湯沸かし", ProductClass.CONVENIENCE)
    with pytest.raises(ValueError, match="同じ名前の品目"):
        ProductMix((kettle, kettle))


def test_ラインを足すと幅が増え品目を足すと深さが増える() -> None:
    wider = mix().add(ProductItem("掃除機", "掃除", ProductClass.SHOPPING))
    assert (wider.width, wider.depth("掃除")) == (3, 1)
    deeper = mix().add(ProductItem("電気ポット", "湯沸かし", ProductClass.CONVENIENCE))
    assert (deeper.width, deeper.depth("湯沸かし")) == (2, 3)
    assert mix().width == 2


def test_製品ライフサイクルは導入から衰退へ進む() -> None:
    machine = StateMachine(PLC_TRANSITIONS, PlcStage.INTRODUCTION)
    machine.fire(PlcEvent.TAKE_OFF)
    machine.fire(PlcEvent.SLOW_DOWN)
    assert machine.fire(PlcEvent.DECLINE) is PlcStage.DECLINE
    assert not machine.can_fire(PlcEvent.TAKE_OFF)


def test_成熟期に新しい用途が見つかると成長期に戻る() -> None:
    machine = StateMachine(PLC_TRANSITIONS, PlcStage.MATURITY)
    assert machine.fire(PlcEvent.NEW_USE) is PlcStage.GROWTH


def test_段階ごとに狙う顧客は採用者区分の順に進む() -> None:
    customers = [plc_policy(stage).customers for stage in PlcStage]
    assert customers[0] == (AdopterCategory.INNOVATORS,)
    assert customers[-1] == (AdopterCategory.LAGGARDS,)
    flat = [category for group in customers for category in group]
    assert flat == list(AdopterCategory)


def test_成長期は市場浸透の価格で開放的なチャネル() -> None:
    policy = plc_policy(PlcStage.GROWTH)
    assert policy.price == "市場浸透の価格"
    assert policy.channel == "開放的に広げる"


def test_段階別の方針は変えられない() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        plc_policy(PlcStage.GROWTH).price = "高い価格"  # type: ignore[misc]


def test_ブランド戦略は製品カテゴリとブランド名の新旧で決まる() -> None:
    assert brand_strategy(new_category=False, new_brand=False) is (
        BrandStrategy.LINE_EXTENSION
    )
    assert brand_strategy(new_category=True, new_brand=False) is (
        BrandStrategy.BRAND_EXTENSION
    )
    assert brand_strategy(new_category=False, new_brand=True) is (
        BrandStrategy.MULTIBRAND
    )
    assert brand_strategy(new_category=True, new_brand=True) is (
        BrandStrategy.NEW_BRAND
    )


def test_品目とプロダクトミックスは変えられない() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        mix().products[0].line = "調理"  # type: ignore[misc]
    with pytest.raises(dataclasses.FrozenInstanceError):
        mix().products = ()  # type: ignore[misc]

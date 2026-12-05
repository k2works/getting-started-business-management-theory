import pytest

from lib.chapter20.promotion import (
    PROMOTION_TOOLS,
    PromotionStrategy,
    PromotionTool,
    gross_rating_points,
    lifetime_value,
    promotion_strategy,
)


def test_店に来る前にブランドを決める製品はプル() -> None:
    assert promotion_strategy(chosen_before_store=True) is PromotionStrategy.PULL
    assert promotion_strategy(chosen_before_store=False) is PromotionStrategy.PUSH


def test_プッシュは流通への働きかけプルは消費者への働きかけ() -> None:
    assert PROMOTION_TOOLS[PromotionStrategy.PUSH][0] is PromotionTool.PERSONAL_SELLING
    assert PROMOTION_TOOLS[PromotionStrategy.PULL][0] is PromotionTool.ADVERTISING
    used = {tool for tools in PROMOTION_TOOLS.values() for tool in tools}
    assert used == set(PromotionTool)


def test_GRPはリーチとフリークエンシーの積() -> None:
    assert gross_rating_points(reach_percent=60, frequency=3) == 180
    assert gross_rating_points(reach_percent=45.5, frequency=2.5) == pytest.approx(
        113.75
    )


def test_リーチは0から100() -> None:
    with pytest.raises(ValueError, match="リーチ"):
        gross_rating_points(reach_percent=101, frequency=1)
    with pytest.raises(ValueError, match="リーチ"):
        gross_rating_points(reach_percent=-1, frequency=1)
    with pytest.raises(ValueError, match="フリークエンシー"):
        gross_rating_points(reach_percent=50, frequency=-1)
    assert gross_rating_points(reach_percent=100, frequency=0) == 0
    assert gross_rating_points(reach_percent=0, frequency=3) == 0


def test_LTVは続く確率と割引を掛けた利益の合計() -> None:
    # 1 年目 10,000、2 年目 5,000、3 年目 2,500
    assert lifetime_value(10_000, retention=0.5, discount=0, years=3) == 17_500
    # 割引率 10%: 10,000 + 10,000 / 1.1
    assert lifetime_value(10_000, retention=1, discount=0.1, years=2) == (
        pytest.approx(19_090.909, abs=0.001)
    )
    assert lifetime_value(10_000, retention=1, discount=0, years=1) == 10_000


def test_LTVの引数の範囲() -> None:
    with pytest.raises(ValueError, match="継続率"):
        lifetime_value(10_000, retention=1.1, discount=0, years=3)
    with pytest.raises(ValueError, match="継続率"):
        lifetime_value(10_000, retention=-0.1, discount=0, years=3)
    with pytest.raises(ValueError, match="割引率"):
        lifetime_value(10_000, retention=0.5, discount=-0.1, years=3)
    with pytest.raises(ValueError, match="年数"):
        lifetime_value(10_000, retention=0.5, discount=0, years=0)
    assert lifetime_value(10_000, retention=0, discount=0, years=3) == 10_000

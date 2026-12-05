import pytest

from lib.chapter12.state_machine import StateMachine
from lib.chapter17.consumer import (
    DECISION_TRANSITIONS,
    AdopterCategory,
    AssaelType,
    DecisionEvent,
    DecisionStage,
    Loyalty,
    TargetingType,
    adopter_category,
    assael_type,
    loyalty,
    targeting_type,
)


def test_アサエルの4類型は関与とブランド間の差で決まる() -> None:
    assert assael_type(high_involvement=True, brand_difference=True) is (
        AssaelType.COMPLEX
    )
    assert assael_type(high_involvement=True, brand_difference=False) is (
        AssaelType.DISSONANCE_REDUCING
    )
    assert assael_type(high_involvement=False, brand_difference=True) is (
        AssaelType.VARIETY_SEEKING
    )
    assert assael_type(high_involvement=False, brand_difference=False) is (
        AssaelType.HABITUAL
    )


def test_ロイヤルティは相対的な態度と再購買で決まる() -> None:
    assert loyalty(high_attitude=True, repeat=True) is Loyalty.TRUE
    assert loyalty(high_attitude=True, repeat=False) is Loyalty.LATENT
    assert loyalty(high_attitude=False, repeat=True) is Loyalty.SPURIOUS
    assert loyalty(high_attitude=False, repeat=False) is Loyalty.NONE


@pytest.mark.parametrize(
    ("earlier_share", "expected"),
    [
        (0.0, AdopterCategory.INNOVATORS),
        (0.024, AdopterCategory.INNOVATORS),
        (0.025, AdopterCategory.EARLY_ADOPTERS),
        (0.159, AdopterCategory.EARLY_ADOPTERS),
        (0.16, AdopterCategory.EARLY_MAJORITY),
        (0.499, AdopterCategory.EARLY_MAJORITY),
        (0.5, AdopterCategory.LATE_MAJORITY),
        (0.839, AdopterCategory.LATE_MAJORITY),
        (0.84, AdopterCategory.LAGGARDS),
        (0.99, AdopterCategory.LAGGARDS),
    ],
)
def test_先に採用した人の割合で採用者区分を決める(
    earlier_share: float, expected: AdopterCategory
) -> None:
    assert adopter_category(earlier_share) is expected


def test_採用者区分の割合を足すと100() -> None:
    assert sum(category.share for category in AdopterCategory) == pytest.approx(1.0)
    assert AdopterCategory.EARLY_MAJORITY.share == pytest.approx(0.34)


def test_割合は0以上1未満() -> None:
    with pytest.raises(ValueError, match="0 以上 1 未満"):
        adopter_category(-0.01)
    with pytest.raises(ValueError, match="0 以上 1 未満"):
        adopter_category(1.0)


def test_ターゲティングの3つの型() -> None:
    assert targeting_type(segments=4, targeted=4, mixes=1) is (
        TargetingType.UNDIFFERENTIATED
    )
    assert targeting_type(segments=4, targeted=3, mixes=3) is (
        TargetingType.DIFFERENTIATED
    )
    assert targeting_type(segments=4, targeted=1, mixes=1) is (
        TargetingType.CONCENTRATED
    )


def test_すべての市場をそれぞれのミックスで狙うのは差別型() -> None:
    assert targeting_type(segments=4, targeted=4, mixes=4) is (
        TargetingType.DIFFERENTIATED
    )


def test_ターゲティングの数は矛盾しない() -> None:
    with pytest.raises(ValueError, match="狙う市場"):
        targeting_type(segments=4, targeted=5, mixes=1)
    with pytest.raises(ValueError, match="狙う市場"):
        targeting_type(segments=4, targeted=0, mixes=1)
    with pytest.raises(ValueError, match="マーケティング・ミックス"):
        targeting_type(segments=4, targeted=2, mixes=3)
    with pytest.raises(ValueError, match="マーケティング・ミックス"):
        targeting_type(segments=4, targeted=2, mixes=0)
    with pytest.raises(ValueError, match="マーケティング・ミックス"):
        targeting_type(segments=4, targeted=2, mixes=1)


def test_購買意思決定は5つの段階を進み情報が足りなければ探索に戻る() -> None:
    machine = StateMachine(DECISION_TRANSITIONS, DecisionStage.NEED_RECOGNITION)
    machine.fire(DecisionEvent.SEARCH)
    machine.fire(DecisionEvent.COMPARE)
    machine.fire(DecisionEvent.NEED_MORE)
    machine.fire(DecisionEvent.COMPARE)
    machine.fire(DecisionEvent.CHOOSE)
    assert machine.fire(DecisionEvent.USE) is DecisionStage.POST_PURCHASE
    assert len(set(machine.history)) == 5

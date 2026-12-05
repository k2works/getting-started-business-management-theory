from lib.chapter09.strategy import GenericStrategy, classify_generic_strategy


def test_広い市場で低いコストならコストリーダーシップ() -> None:
    strategy = classify_generic_strategy(broad_target=True, low_cost=True)
    assert strategy is GenericStrategy.COST_LEADERSHIP


def test_広い市場で特徴を出すなら差別化() -> None:
    strategy = classify_generic_strategy(broad_target=True, low_cost=False)
    assert strategy is GenericStrategy.DIFFERENTIATION


def test_狭い市場で低いコストならコスト集中() -> None:
    strategy = classify_generic_strategy(broad_target=False, low_cost=True)
    assert strategy is GenericStrategy.COST_FOCUS


def test_狭い市場で特徴を出すなら差別化集中() -> None:
    strategy = classify_generic_strategy(broad_target=False, low_cost=False)
    assert strategy is GenericStrategy.DIFFERENTIATION_FOCUS

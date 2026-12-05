from lib.chapter05.growth import GrowthVector, classify_growth


def test_既存の市場に既存の製品なら市場浸透() -> None:
    vector = classify_growth(new_market=False, new_product=False)
    assert vector is GrowthVector.MARKET_PENETRATION


def test_新しい市場に既存の製品なら市場開拓() -> None:
    vector = classify_growth(new_market=True, new_product=False)
    assert vector is GrowthVector.MARKET_DEVELOPMENT


def test_既存の市場に新しい製品なら製品開発() -> None:
    vector = classify_growth(new_market=False, new_product=True)
    assert vector is GrowthVector.PRODUCT_DEVELOPMENT


def test_新しい市場に新しい製品なら多角化() -> None:
    vector = classify_growth(new_market=True, new_product=True)
    assert vector is GrowthVector.DIVERSIFICATION

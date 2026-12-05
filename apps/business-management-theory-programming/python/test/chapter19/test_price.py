import pytest

from lib.chapter19.price import (
    PricingPolicy,
    price_elasticity,
    pricing_policy,
    revenue_ratio,
)


def test_価格弾力性は需要の変化率を価格の変化率で割った値の大きさ() -> None:
    # 価格を 10% 下げて、需要が 30% 増えた
    assert price_elasticity(100, 90, 1000, 1300) == pytest.approx(3.0)
    # 価格を 20% 上げて、需要が 10% 減った
    assert price_elasticity(100, 120, 1000, 900) == pytest.approx(0.5)


def test_割り切れない変化率() -> None:
    assert price_elasticity(300, 200, 30, 40) == pytest.approx(1.0)
    assert price_elasticity(3, 2, 3, 4) == pytest.approx(1.0)
    assert price_elasticity(3, 4, 6, 5) == pytest.approx(0.5)


def test_価格が変わらなければ弾力性は求められない() -> None:
    with pytest.raises(ValueError, match="価格が変わっていない"):
        price_elasticity(100, 100, 1000, 1100)


def test_価格と需要は正() -> None:
    with pytest.raises(ValueError, match="正"):
        price_elasticity(0, 90, 1000, 1300)
    with pytest.raises(ValueError, match="正"):
        price_elasticity(100, 90, 0, 1300)
    assert price_elasticity(100, 90, 1000, 1000) == 0
    assert price_elasticity(1, 2, 2, 1) == pytest.approx(0.5)


def test_新製品の価格は3つの条件の多いほうで決める() -> None:
    assert (
        pricing_policy(
            price_sensitive=True, scale_economies=True, easy_to_imitate=False
        )
        is PricingPolicy.PENETRATION
    )
    assert (
        pricing_policy(
            price_sensitive=False, scale_economies=False, easy_to_imitate=True
        )
        is PricingPolicy.SKIMMING
    )
    assert (
        pricing_policy(price_sensitive=True, scale_economies=True, easy_to_imitate=True)
        is PricingPolicy.PENETRATION
    )
    assert (
        pricing_policy(
            price_sensitive=False, scale_economies=False, easy_to_imitate=False
        )
        is PricingPolicy.SKIMMING
    )


def test_値下げの後の売上の倍率を見積もる() -> None:
    # 価格を 10% 下げると、需要は 10% × 弾力性だけ増える（直線で近づけた見積もり）
    assert revenue_ratio(0.1, 3.0) == pytest.approx(0.9 * 1.3)
    assert revenue_ratio(0.1, 1.0) == pytest.approx(0.99)
    assert revenue_ratio(0.1, 0.5) == pytest.approx(0.9 * 1.05)
    assert revenue_ratio(0.0, 2.0) == 1.0


def test_売上が増える境目は弾力性が1より少し大きいところ() -> None:
    # 10% の値下げで売上が変わらない弾力性は 1 ÷ (1 − 0.1) = 10/9
    assert revenue_ratio(0.1, 10 / 9) == pytest.approx(1.0)
    assert revenue_ratio(0.1, 1.1) < 1
    assert revenue_ratio(0.1, 1.2) > 1


def test_値下げ幅と弾力性の範囲() -> None:
    with pytest.raises(ValueError, match="値下げ幅"):
        revenue_ratio(-0.1, 1.0)
    with pytest.raises(ValueError, match="値下げ幅"):
        revenue_ratio(1.0, 1.0)
    with pytest.raises(ValueError, match="弾力性"):
        revenue_ratio(0.1, -0.1)
    assert revenue_ratio(0.99, 0.0) == pytest.approx(0.01)

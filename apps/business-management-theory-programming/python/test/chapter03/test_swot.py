import dataclasses

import pytest

from lib.chapter03.swot import (
    CrossStrategy,
    SwotAnalysis,
    SwotItem,
    SwotKind,
    ThreeC,
    cross_swot,
)


def test_列挙型の値は理論の用語() -> None:
    assert SwotKind.STRENGTH.value == "強み"
    assert SwotKind("脅威") is SwotKind.THREAT


def test_強みと弱みは内部環境で機会と脅威は外部環境() -> None:
    internal = [kind for kind in SwotKind if kind.is_internal()]
    assert internal == [SwotKind.STRENGTH, SwotKind.WEAKNESS]


def test_強みと機会はプラスの要因() -> None:
    favorable = [kind for kind in SwotKind if kind.is_favorable()]
    assert favorable == [SwotKind.STRENGTH, SwotKind.OPPORTUNITY]


def test_強みと弱みは自社から見つける() -> None:
    item = SwotItem(SwotKind.STRENGTH, ThreeC.COMPANY, "調理の技術")
    assert item.source is ThreeC.COMPANY
    with pytest.raises(ValueError, match="強みと弱みは自社"):
        SwotItem(SwotKind.WEAKNESS, ThreeC.CUSTOMER, "知名度が低い")


def test_機会と脅威は顧客と競合から見つける() -> None:
    assert SwotItem(SwotKind.THREAT, ThreeC.COMPETITOR, "海外の安い製品").text
    with pytest.raises(ValueError, match="機会と脅威は顧客と競合"):
        SwotItem(SwotKind.OPPORTUNITY, ThreeC.COMPANY, "工場が新しい")


def test_SWOTの項目は作った後で変えられない() -> None:
    item = SwotItem(SwotKind.STRENGTH, ThreeC.COMPANY, "調理の技術")
    with pytest.raises(dataclasses.FrozenInstanceError):
        item.text = "販売網"  # type: ignore[misc]


S1 = SwotItem(SwotKind.STRENGTH, ThreeC.COMPANY, "調理の技術")
S2 = SwotItem(SwotKind.STRENGTH, ThreeC.COMPANY, "業務用の販売網")
W1 = SwotItem(SwotKind.WEAKNESS, ThreeC.COMPANY, "家庭での知名度が低い")
O1 = SwotItem(SwotKind.OPPORTUNITY, ThreeC.CUSTOMER, "家で料理する人が増えた")
O2 = SwotItem(SwotKind.OPPORTUNITY, ThreeC.CUSTOMER, "通信販売が広がった")
T1 = SwotItem(SwotKind.THREAT, ThreeC.COMPETITOR, "海外の安い製品")


def test_区分を指定して項目を取り出す() -> None:
    analysis = SwotAnalysis([S1, W1, O1, S2])
    assert analysis.of(SwotKind.STRENGTH) == [S1, S2]


def test_区分ごとの項目の数は項目のない区分も0で数える() -> None:
    counts = SwotAnalysis([S1, S2, O1]).counts()
    assert counts == {
        SwotKind.STRENGTH: 2,
        SwotKind.WEAKNESS: 0,
        SwotKind.OPPORTUNITY: 1,
        SwotKind.THREAT: 0,
    }


def test_クロスSWOTは内部と外部の項目のすべての組み合わせを作る() -> None:
    pairs = cross_swot(SwotAnalysis([S1, S2, W1, O1, O2, T1]))
    assert {strategy: len(found) for strategy, found in pairs.items()} == {
        CrossStrategy.AGGRESSIVE: 4,
        CrossStrategy.DIFFERENTIATION: 2,
        CrossStrategy.TURNAROUND: 2,
        CrossStrategy.DEFENSIVE: 1,
    }


def test_クロスSWOTの組は内部の項目と外部の項目の順() -> None:
    pairs = cross_swot(SwotAnalysis([S1, S2, W1, O1, O2, T1]))
    assert pairs[CrossStrategy.AGGRESSIVE][0] == (S1, O1)
    assert pairs[CrossStrategy.DEFENSIVE] == [(W1, T1)]


def test_脅威がなければ脅威を使う戦略の組はない() -> None:
    pairs = cross_swot(SwotAnalysis([S1, W1, O1]))
    assert pairs[CrossStrategy.DIFFERENTIATION] == []
    assert pairs[CrossStrategy.DEFENSIVE] == []

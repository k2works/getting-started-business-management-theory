import dataclasses

import pytest

from lib.chapter13.motivation import Need, Outcome, dominant_need, expectancy_motivation


def test_満たされていない最も低い欲求が行動を動かす() -> None:
    assert dominant_need(set()) is Need.PHYSIOLOGICAL
    satisfied = {Need.PHYSIOLOGICAL, Need.SAFETY}
    assert dominant_need(satisfied) is Need.SOCIAL


def test_低い欲求が満たされていなければ高い欲求が満たされていても低い欲求() -> None:
    assert dominant_need({Need.PHYSIOLOGICAL, Need.SOCIAL}) is Need.SAFETY


def test_すべて満たされていれば動かす欲求はない() -> None:
    assert dominant_need(set(Need)) is None


def test_動機づけの強さは期待と道具性と誘意性の積の合計() -> None:
    outcomes = [Outcome("昇給", 0.5, 1.0), Outcome("残業が増える", 0.5, -0.5)]
    assert expectancy_motivation(0.8, outcomes) == pytest.approx(0.2)


def test_期待が0なら動機づけは生まれない() -> None:
    assert expectancy_motivation(0.0, [Outcome("昇給", 1.0, 1.0)]) == 0


def test_期待は0以上1以下() -> None:
    assert expectancy_motivation(1.0, [Outcome("昇給", 1.0, 1.0)]) == 1
    with pytest.raises(ValueError, match="期待は 0 以上 1 以下"):
        expectancy_motivation(1.1, [])
    with pytest.raises(ValueError, match="期待は 0 以上 1 以下"):
        expectancy_motivation(-0.1, [])


def test_道具性は0以上1以下で誘意性はマイナス1以上1以下() -> None:
    Outcome("境界", 0.0, -1.0)
    with pytest.raises(ValueError, match="道具性は 0 以上 1 以下"):
        Outcome("昇給", 1.5, 1.0)
    with pytest.raises(ValueError, match="道具性は 0 以上 1 以下"):
        Outcome("昇給", -0.5, 1.0)
    with pytest.raises(ValueError, match="誘意性は -1 以上 1 以下"):
        Outcome("昇給", 1.0, 1.5)
    with pytest.raises(ValueError, match="誘意性は -1 以上 1 以下"):
        Outcome("昇給", 1.0, -1.5)


def test_成果は作った後で変えられない() -> None:
    outcome = Outcome("昇給", 0.5, 1.0)
    with pytest.raises(dataclasses.FrozenInstanceError):
        outcome.valence = 0.0  # type: ignore[misc]

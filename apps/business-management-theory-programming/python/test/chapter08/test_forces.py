import dataclasses

import pytest

from lib.chapter08.forces import (
    POSITION_POLICY,
    CompetitivePosition,
    FiveForcesAssessment,
    Force,
    classify_position,
)

RATINGS = {
    Force.NEW_ENTRANTS: 2,
    Force.SUBSTITUTES: 4,
    Force.BUYERS: 4,
    Force.SUPPLIERS: 1,
    Force.RIVALRY: 3,
}


def test_もっとも強い競争要因を定義の順に返す() -> None:
    assessment = FiveForcesAssessment("家庭用調理家電", RATINGS)
    assert assessment.strongest() == [Force.SUBSTITUTES, Force.BUYERS]


def test_競争の圧力は5つの評価の合計() -> None:
    assert FiveForcesAssessment("家庭用調理家電", RATINGS).pressure() == 14


def test_5つの競争要因をすべて評価する() -> None:
    ratings = dict.fromkeys(list(Force)[:4], 3)
    with pytest.raises(ValueError, match="5 つの競争要因をすべて評価する"):
        FiveForcesAssessment("家庭用調理家電", ratings)


def test_評価は1以上5以下() -> None:
    FiveForcesAssessment("低い", dict.fromkeys(Force, 1))
    FiveForcesAssessment("高い", dict.fromkeys(Force, 5))
    with pytest.raises(ValueError, match="評価は 1 以上 5 以下"):
        FiveForcesAssessment("家庭用調理家電", RATINGS | {Force.BUYERS: 0})
    with pytest.raises(ValueError, match="評価は 1 以上 5 以下"):
        FiveForcesAssessment("家庭用調理家電", RATINGS | {Force.BUYERS: 6})


def test_経営資源の量が多く質も高ければリーダー() -> None:
    position = classify_position(large_resources=True, unique_resources=True)
    assert position is CompetitivePosition.LEADER


def test_量が多く質が高くなければチャレンジャー() -> None:
    position = classify_position(large_resources=True, unique_resources=False)
    assert position is CompetitivePosition.CHALLENGER


def test_量が少なく質が高ければニッチャー() -> None:
    position = classify_position(large_resources=False, unique_resources=True)
    assert position is CompetitivePosition.NICHER


def test_量が少なく質も高くなければフォロワー() -> None:
    position = classify_position(large_resources=False, unique_resources=False)
    assert position is CompetitivePosition.FOLLOWER


def test_すべての競争地位に戦略の方針がある() -> None:
    assert set(POSITION_POLICY) == set(CompetitivePosition)


def test_評価は作った後で変えられない() -> None:
    assessment = FiveForcesAssessment("家庭用調理家電", RATINGS)
    with pytest.raises(dataclasses.FrozenInstanceError):
        assessment.industry = "業務用厨房機器"  # type: ignore[misc]

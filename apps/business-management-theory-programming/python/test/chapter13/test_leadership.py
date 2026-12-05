import dataclasses

import pytest

from lib.chapter13.leadership import (
    Favorableness,
    Leader,
    LeadershipStyle,
    Maturity,
    PmType,
    Situation,
    fiedler_style,
    pm_type,
    situational_style,
)


def test_状況が有利か不利ならタスク志向が効果的() -> None:
    for favorableness in [Favorableness.HIGH, Favorableness.LOW]:
        situation = Situation(favorableness, Maturity.M1)
        assert fiedler_style(situation) is LeadershipStyle.TASK


def test_状況が中程度なら人間関係志向が効果的() -> None:
    situation = Situation(Favorableness.MODERATE, Maturity.M1)
    assert fiedler_style(situation) is LeadershipStyle.RELATIONSHIP


def test_部下の成熟度が上がるほど教示から委任へ移る() -> None:
    styles = [
        situational_style(Situation(Favorableness.MODERATE, maturity))
        for maturity in Maturity
    ]
    assert styles == [
        LeadershipStyle.TELLING,
        LeadershipStyle.SELLING,
        LeadershipStyle.PARTICIPATING,
        LeadershipStyle.DELEGATING,
    ]


def test_リーダーの方針を差し替えると選ぶスタイルが変わる() -> None:
    situation = Situation(Favorableness.HIGH, Maturity.M4)
    leader = Leader("開発部長", fiedler_style)
    assert leader.style_for(situation) is LeadershipStyle.TASK
    leader.policy = situational_style
    assert leader.style_for(situation) is LeadershipStyle.DELEGATING


def test_目標達成と集団維持の両方が高ければPM型() -> None:
    assert pm_type(performance_high=True, maintenance_high=True) is PmType.PM


def test_目標達成だけが高ければPm型() -> None:
    assert pm_type(performance_high=True, maintenance_high=False) is PmType.P


def test_集団維持だけが高ければpM型() -> None:
    assert pm_type(performance_high=False, maintenance_high=True) is PmType.M


def test_どちらも高くなければpm型() -> None:
    assert pm_type(performance_high=False, maintenance_high=False) is PmType.NONE


def test_状況は作った後で変えられない() -> None:
    situation = Situation(Favorableness.HIGH, Maturity.M1)
    with pytest.raises(dataclasses.FrozenInstanceError):
        situation.maturity = Maturity.M2  # type: ignore[misc]

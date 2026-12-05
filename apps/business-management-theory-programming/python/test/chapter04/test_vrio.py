import dataclasses

import pytest

from lib.chapter04.vrio import (
    CompetitiveImplication,
    VrioAssessment,
    competitive_implication,
    sustained_resources,
)


def _assess(v: bool, r: bool, i: bool, o: bool) -> VrioAssessment:
    return VrioAssessment("調理の技術", valuable=v, rare=r, inimitable=i, organized=o)


def test_4つの問いがすべてはいなら持続的な競争優位() -> None:
    implication = competitive_implication(_assess(True, True, True, True))
    assert implication is CompetitiveImplication.SUSTAINED_ADVANTAGE


def test_価値がなければ競争劣位() -> None:
    implication = competitive_implication(_assess(False, False, False, False))
    assert implication is CompetitiveImplication.DISADVANTAGE


def test_価値がなければほかの問いがはいでも競争劣位() -> None:
    implication = competitive_implication(_assess(False, True, True, True))
    assert implication is CompetitiveImplication.DISADVANTAGE


def test_価値があっても希少でなければ競争均衡() -> None:
    implication = competitive_implication(_assess(True, False, True, True))
    assert implication is CompetitiveImplication.PARITY


def test_価値があり希少でも真似しやすければ一時的な競争優位() -> None:
    implication = competitive_implication(_assess(True, True, False, True))
    assert implication is CompetitiveImplication.TEMPORARY_ADVANTAGE


def test_組織が活かせなければ活かしきれていない競争優位() -> None:
    implication = competitive_implication(_assess(True, True, True, False))
    assert implication is CompetitiveImplication.UNEXPLOITED_ADVANTAGE


def test_評価のメソッドは関数と同じ結果を返す() -> None:
    assessment = _assess(True, False, False, False)
    assert assessment.implication() is competitive_implication(assessment)


def test_評価は作った後で変えられない() -> None:
    assessment = _assess(True, False, False, False)
    with pytest.raises(dataclasses.FrozenInstanceError):
        assessment.rare = True  # type: ignore[misc]


def test_持続的な競争優位の経営資源だけを名前で取り出す() -> None:
    assessments = [
        VrioAssessment("調理の技術", True, True, True, True),
        VrioAssessment("工場の立地", True, False, False, True),
        VrioAssessment("業務用の販売網", True, True, True, True),
    ]
    assert sustained_resources(assessments) == ["調理の技術", "業務用の販売網"]

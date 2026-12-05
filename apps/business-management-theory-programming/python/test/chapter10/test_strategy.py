from lib.chapter10.innovation import (
    AU_TRANSITIONS,
    INNOVATION_FOCUS,
    AuPhase,
    InnovationEvent,
)
from lib.chapter10.international import IrPosition, classify_ir


def test_統合も適応も強く求められるならトランスナショナル() -> None:
    position = classify_ir(global_integration=True, local_responsiveness=True)
    assert position is IrPosition.TRANSNATIONAL


def test_統合だけが強く求められるならグローバル() -> None:
    position = classify_ir(global_integration=True, local_responsiveness=False)
    assert position is IrPosition.GLOBAL


def test_適応だけが強く求められるならマルチナショナル() -> None:
    position = classify_ir(global_integration=False, local_responsiveness=True)
    assert position is IrPosition.MULTINATIONAL


def test_どちらも強く求められないならインターナショナル() -> None:
    position = classify_ir(global_integration=False, local_responsiveness=False)
    assert position is IrPosition.INTERNATIONAL


def test_流動期から2つの出来事で固定期に移る() -> None:
    phase = AuPhase.FLUID
    phase = AU_TRANSITIONS[phase][InnovationEvent.DOMINANT_DESIGN]
    assert phase is AuPhase.TRANSITIONAL
    phase = AU_TRANSITIONS[phase][InnovationEvent.PROCESS_FIXED]
    assert phase is AuPhase.SPECIFIC
    assert AuPhase.SPECIFIC not in AU_TRANSITIONS


def test_すべての段階に中心となるイノベーションがある() -> None:
    assert set(INNOVATION_FOCUS) == set(AuPhase)

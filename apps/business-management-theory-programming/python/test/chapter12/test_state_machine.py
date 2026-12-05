import pytest

from lib.chapter12.change import (
    CHANGE_TRANSITIONS,
    LIFECYCLE_TRANSITIONS,
    ChangeEvent,
    ChangePhase,
    GrowthCrisis,
    LifecycleStage,
)
from lib.chapter12.state_machine import StateMachine


def test_出来事で状態が移り履歴に残る() -> None:
    machine = StateMachine(LIFECYCLE_TRANSITIONS, LifecycleStage.ENTREPRENEURIAL)
    next_stage = machine.fire(GrowthCrisis.NEED_FOR_LEADERSHIP)
    assert next_stage is LifecycleStage.COLLECTIVITY
    assert machine.state is LifecycleStage.COLLECTIVITY
    assert machine.history == [
        LifecycleStage.ENTREPRENEURIAL,
        LifecycleStage.COLLECTIVITY,
    ]


def test_起こらない出来事はエラーにし状態を変えない() -> None:
    machine = StateMachine(LIFECYCLE_TRANSITIONS, LifecycleStage.ENTREPRENEURIAL)
    with pytest.raises(ValueError, match="起業者段階 で 官僚主義の危機 は起こらない"):
        machine.fire(GrowthCrisis.RED_TAPE)
    assert machine.state is LifecycleStage.ENTREPRENEURIAL
    assert machine.history == [LifecycleStage.ENTREPRENEURIAL]


def test_起こりうる出来事かを確かめられる() -> None:
    machine = StateMachine(LIFECYCLE_TRANSITIONS, LifecycleStage.ENTREPRENEURIAL)
    assert machine.can_fire(GrowthCrisis.NEED_FOR_LEADERSHIP)
    assert not machine.can_fire(GrowthCrisis.RED_TAPE)


def test_3つの危機を越えると精巧化段階に着く() -> None:
    machine = StateMachine(LIFECYCLE_TRANSITIONS, LifecycleStage.ENTREPRENEURIAL)
    for crisis in GrowthCrisis:
        machine.fire(crisis)
    assert machine.state is LifecycleStage.ELABORATION
    assert not any(machine.can_fire(crisis) for crisis in GrowthCrisis)


def test_組織変革は解凍から再凍結まで順に進み次の変革で解凍に戻る() -> None:
    machine = StateMachine(CHANGE_TRANSITIONS, ChangePhase.UNFREEZING)
    machine.fire(ChangeEvent.TRY_NEW_WAYS)
    machine.fire(ChangeEvent.EMBED_NEW_WAYS)
    machine.fire(ChangeEvent.NEW_NEED)
    assert machine.history == [
        ChangePhase.UNFREEZING,
        ChangePhase.MOVING,
        ChangePhase.REFREEZING,
        ChangePhase.UNFREEZING,
    ]


def test_組織変革は変化を飛ばして再凍結できない() -> None:
    machine = StateMachine(CHANGE_TRANSITIONS, ChangePhase.UNFREEZING)
    assert not machine.can_fire(ChangeEvent.EMBED_NEW_WAYS)

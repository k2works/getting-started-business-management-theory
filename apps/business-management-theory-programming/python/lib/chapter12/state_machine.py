from collections.abc import Mapping
from enum import Enum


class StateMachine[S: Enum, E: Enum]:
    """状態機械"""

    def __init__(self, transitions: Mapping[S, Mapping[E, S]], initial: S) -> None:
        self._transitions = transitions
        self.state = initial
        self.history = [initial]

    def can_fire(self, event: E) -> bool:
        return event in self._transitions.get(self.state, {})

    def fire(self, event: E) -> S:
        if not self.can_fire(event):
            raise ValueError(f"{self.state.value} で {event.value} は起こらない")
        self.state = self._transitions[self.state][event]
        self.history.append(self.state)
        return self.state

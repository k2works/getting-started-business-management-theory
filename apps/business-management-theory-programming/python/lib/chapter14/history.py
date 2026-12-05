from dataclasses import dataclass, field, replace
from datetime import date
from enum import Enum


@dataclass(frozen=True)
class Period:
    """有効期間"""

    start: date
    end: date | None = None

    def __post_init__(self) -> None:
        if self.end is not None and self.end <= self.start:
            raise ValueError("終わりは始まりより後でなければならない")

    def contains(self, day: date) -> bool:
        """始まりの日を含み、終わりの日を含まない。終わりがなければ続いている。"""
        return self.start <= day and (self.end is None or day < self.end)


@dataclass(frozen=True)
class Entry[T]:
    """履歴の行"""

    value: T
    period: Period


class History[T]:
    """履歴"""

    def __init__(self) -> None:
        self._entries: list[Entry[T]] = []

    @property
    def entries(self) -> tuple[Entry[T], ...]:
        return tuple(self._entries)

    def change(self, value: T, day: date) -> None:
        """day から value に変わる。いまの行は day で閉じる。"""
        if self._entries:
            last = self._entries[-1]
            if day <= last.period.start:
                raise ValueError("履歴は日付の順に足さなければならない")
            self._entries[-1] = replace(last, period=Period(last.period.start, day))
        self._entries.append(Entry(value, Period(day)))

    def as_of(self, day: date) -> T | None:
        """ある日の値。その日に行がなければ None。"""
        for entry in self._entries:
            if entry.period.contains(day):
                return entry.value
        return None


class Position(Enum):
    """職位"""

    STAFF = "一般"
    CHIEF = "主任"
    MANAGER = "課長"
    GENERAL_MANAGER = "部長"
    PRESIDENT = "社長"


class Grade(Enum):
    """職能資格の等級"""

    G1 = "1 等級"
    G2 = "2 等級"
    G3 = "3 等級"
    G4 = "4 等級"


@dataclass
class Employee:
    """社員"""

    name: str
    positions: History[Position] = field(default_factory=History)
    grades: History[Grade] = field(default_factory=History)

    @classmethod
    def hire(cls, name: str, day: date, position: Position, grade: Grade) -> "Employee":
        """入社: 職位と職能資格の等級の、最初の行を作る。"""
        employee = cls(name)
        employee.positions.change(position, day)
        employee.grades.change(grade, day)
        return employee

    def promote(self, position: Position, day: date) -> None:
        """昇進: 職位が上がる。職能資格の等級は変えない。"""
        self.positions.change(position, day)

    def upgrade(self, grade: Grade, day: date) -> None:
        """昇格: 職能資格の等級が上がる。職位は変えない。"""
        self.grades.change(grade, day)

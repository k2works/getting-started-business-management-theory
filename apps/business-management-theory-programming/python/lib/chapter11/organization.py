from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import Enum


class UnitKind(Enum):
    """組織単位の種類"""

    LINE = "ライン"
    STAFF = "スタッフ"


@dataclass(frozen=True)
class OrgUnit:
    """組織単位"""

    name: str
    kind: UnitKind = UnitKind.LINE
    children: tuple["OrgUnit", ...] = ()

    def span_of_control(self) -> int:
        return len(self.children)

    def count(self) -> int:
        return 1 + sum(child.count() for child in self.children)

    def depth(self) -> int:
        return 1 + max((child.depth() for child in self.children), default=0)

    def staff_names(self) -> list[str]:
        own = [self.name] if self.kind is UnitKind.STAFF else []
        return own + [n for child in self.children for n in child.staff_names()]

    def wide_spans(self, limit: int) -> list[str]:
        own = [self.name] if self.span_of_control() > limit else []
        return own + [n for child in self.children for n in child.wide_spans(limit)]


def violates_unity_of_command(reports: Mapping[str, Sequence[str]]) -> list[str]:
    """上司（命令を出す人）が 2 人以上いる人を、名前の順に返す。"""
    return sorted(member for member, bosses in reports.items() if len(bosses) >= 2)


def in_equilibrium(inducements: float, contributions: float) -> bool:
    """組織均衡: 組織が与える誘因が、メンバーの貢献以上なら成り立つ。"""
    return inducements >= contributions

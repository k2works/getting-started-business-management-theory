from collections.abc import Mapping
from enum import Enum

from lib.chapter16.overtime_limit import Violation

WORK_RULES_FROM_WORKERS = 10
NOTICE_DAYS = 30


class Norm(Enum):
    """労働条件の決まり"""

    LAW = "法令"
    COLLECTIVE = "労働協約"
    WORK_RULES = "就業規則"
    CONTRACT = "労働契約"


def requires_work_rules(workers: int) -> bool:
    """常時 10 人以上を使うなら就業規則を作って届け出る。"""
    return workers >= WORK_RULES_FROM_WORKERS


def notice_allowance_days(notice_days: int) -> int:
    """解雇の予告が 30 日に足りない日数。その分の平均賃金を払う。"""
    return max(0, NOTICE_DAYS - notice_days)


def effective_condition(conditions: Mapping[Norm, int]) -> tuple[int, list[Violation]]:
    """上の決まりを下回る下の決まりは無効にして、効く条件を求める。"""
    present = [norm for norm in Norm if norm in conditions]
    if not present:
        raise ValueError("決まりがない")
    floor_norm = present[0]
    violations = []
    for norm in present[1:]:
        value, floor = conditions[norm], conditions[floor_norm]
        if value < floor:
            violations.append(
                Violation(
                    norm.value, f"{value} は {floor_norm.value} の {floor} を下回る"
                )
            )
        else:
            floor_norm = norm
    return conditions[floor_norm], violations

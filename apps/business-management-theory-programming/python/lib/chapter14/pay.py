import math
from datetime import date
from enum import Enum

from lib.chapter14.history import Grade, History


class BasePay(Enum):
    """基本給の種類"""

    SENIORITY = ("年功給", "年齢・勤続年数")
    ABILITY = ("職能給", "職務遂行能力")
    JOB = ("職務給", "職務の価値")
    PERFORMANCE = ("成果給", "仕事の成果")

    def __init__(self, label: str, basis: str) -> None:
        self.label = label
        self.basis = basis


class Rating(Enum):
    """人事評価"""

    S = 1.2
    A = 1.1
    B = 1.0
    C = 0.9
    D = 0.8

    @property
    def coefficient(self) -> float:
        return self.value


def bonus(base_pay: int, months: float, rating: Rating) -> int:
    """賞与 = 基本給 × 支給月数 × 評価の係数。誤差を丸め、円未満を切り捨てる。"""
    if months < 0:
        raise ValueError("支給月数は 0 以上でなければならない")
    return math.floor(round(base_pay * months * rating.coefficient, 6))


def months_between(start: date, end: date) -> int:
    """start から end までに満了した月の数。"""
    months = (end.year - start.year) * 12 + end.month - start.month
    return months - 1 if end.day < start.day else months


# ポイント表: 等級ごとに、1 年に付くポイント
GRADE_POINTS = {Grade.G1: 10, Grade.G2: 20, Grade.G3: 30, Grade.G4: 40}


def point_retirement_allowance(
    grades: History[Grade], retired_on: date, point_value: int, reason_rate: float = 1
) -> int:
    """ポイント制の退職金 = ポイントの累計 × 1 ポイントの単価 × 退職事由の係数。

    ポイントは 1 年ごとに付き、1 年に満たない期間は月割りにする。
    """
    point_months = 0
    for entry in grades.entries:
        end = min(entry.period.end or retired_on, retired_on)
        months = max(0, months_between(entry.period.start, end))
        point_months += GRADE_POINTS[entry.value] * months
    points = point_months / 12
    return math.floor(round(points * point_value * reason_rate, 6))


class RetirementPlan(Enum):
    """退職給付の制度"""

    DEFINED_BENEFIT = ("確定給付", "会社")
    DEFINED_CONTRIBUTION = ("確定拠出", "社員")

    def __init__(self, label: str, risk_bearer: str) -> None:
        self.label = label
        self.risk_bearer = risk_bearer

import sqlite3
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class RfmScore:
    """RFM 分析の点"""

    customer_id: int
    recency_days: int
    frequency: int
    monetary: int
    r: int
    f: int
    m: int

    @property
    def total(self) -> int:
        return self.r + self.f + self.m


RFM_QUERY = """
SELECT customer_id, recency, frequency, monetary,
       CASE WHEN recency <= :r_high THEN 3 WHEN recency <= :r_mid THEN 2 ELSE 1 END,
       CASE WHEN frequency >= :f_high THEN 3 WHEN frequency >= :f_mid THEN 2 ELSE 1 END,
       CASE WHEN monetary >= :m_high THEN 3 WHEN monetary >= :m_mid THEN 2 ELSE 1 END
FROM (
    SELECT customer_id,
           CAST(julianday(:as_of) - julianday(MAX(purchased_on)) AS INTEGER) AS recency,
           COUNT(*) AS frequency,
           SUM(amount) AS monetary
    FROM purchase GROUP BY customer_id
)
"""


def rfm_scores(
    connection: sqlite3.Connection,
    as_of: date,
    recency_days: tuple[int, int] = (90, 365),
    frequency_from: tuple[int, int] = (3, 5),
    monetary_from: tuple[int, int] = (30_000, 100_000),
) -> list[RfmScore]:
    """顧客ごとの RFM の値と 1〜3 点。合計点の高い順、同点は顧客の番号の順。

    最新の購買からの日数（R）は少ないほど、回数（F）と金額（M）は多いほど高い点。
    """
    rows = connection.execute(
        RFM_QUERY,
        {
            "as_of": as_of.isoformat(),
            "r_high": recency_days[0],
            "r_mid": recency_days[1],
            "f_mid": frequency_from[0],
            "f_high": frequency_from[1],
            "m_mid": monetary_from[0],
            "m_high": monetary_from[1],
        },
    ).fetchall()
    scores = [RfmScore(*row) for row in rows]
    return sorted(scores, key=lambda s: (-s.total, s.customer_id))

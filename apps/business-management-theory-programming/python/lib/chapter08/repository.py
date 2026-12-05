import sqlite3
from dataclasses import dataclass
from typing import Protocol

from lib.chapter07.industry import herfindahl_index


@dataclass(frozen=True)
class MarketShare:
    """市場シェア"""

    company: str
    share: float


@dataclass(frozen=True)
class Industry:
    """業界"""

    name: str
    shares: tuple[MarketShare, ...]

    def hhi(self) -> float:
        return herfindahl_index([s.share for s in self.shares])

    def leader(self) -> str:
        return max(self.shares, key=lambda s: s.share).company


class IndustryRepository(Protocol):
    """業界のリポジトリ"""

    def find(self, name: str) -> Industry: ...

    def save(self, industry: Industry) -> None: ...


class InMemoryIndustryRepository(IndustryRepository):
    """業界のリポジトリ（メモリ）"""

    def __init__(self) -> None:
        self._industries: dict[str, Industry] = {}

    def find(self, name: str) -> Industry:
        if name not in self._industries:
            raise LookupError(f"業界 {name} はない")
        return self._industries[name]

    def save(self, industry: Industry) -> None:
        self._industries[industry.name] = industry


FIND_SHARES = """
SELECT company.name, market_share.share
FROM industry
JOIN market_share ON market_share.industry_id = industry.id
JOIN company ON company.id = market_share.company_id
WHERE industry.name = ?
ORDER BY market_share.share DESC, company.name
"""


class SqliteIndustryRepository(IndustryRepository):
    """業界のリポジトリ（SQLite）"""

    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection

    def find(self, name: str) -> Industry:
        rows = self._connection.execute(FIND_SHARES, (name,)).fetchall()
        if not rows:
            raise LookupError(f"業界 {name} はない")
        return Industry(name, tuple(MarketShare(c, s) for c, s in rows))

    def save(self, industry: Industry) -> None:
        db = self._connection
        db.execute("INSERT OR IGNORE INTO industry (name) VALUES (?)", (industry.name,))
        (industry_id,) = db.execute(
            "SELECT id FROM industry WHERE name = ?", (industry.name,)
        ).fetchone()
        db.execute("DELETE FROM market_share WHERE industry_id = ?", (industry_id,))
        for s in industry.shares:
            db.execute("INSERT OR IGNORE INTO company (name) VALUES (?)", (s.company,))
            db.execute(
                "INSERT INTO market_share (industry_id, company_id, share)"
                " SELECT ?, id, ? FROM company WHERE name = ?",
                (industry_id, s.share, s.company),
            )

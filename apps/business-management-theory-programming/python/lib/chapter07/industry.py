import csv
import sqlite3
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data"

SCHEMA = """
CREATE TABLE industry (  -- 業界
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE company (  -- 企業
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE market_share (  -- 市場シェア
    industry_id INTEGER NOT NULL REFERENCES industry (id),
    company_id INTEGER NOT NULL REFERENCES company (id),
    share REAL NOT NULL CHECK (share BETWEEN 0 AND 100),
    PRIMARY KEY (industry_id, company_id)
);
"""


def herfindahl_index(shares: list[float]) -> float:
    """ハーフィンダール指数 = シェア（%）の 2 乗の合計。0〜10,000。"""
    if any(share < 0 or share > 100 for share in shares):
        raise ValueError("シェアは 0 以上 100 以下でなければならない")
    if sum(shares) > 100:
        raise ValueError("シェアの合計が 100 を超えている")
    return sum(share * share for share in shares)


def connect() -> sqlite3.Connection:
    """メモリ上のデータベースを作り、外部キーの検査を有効にして、表を作る。"""
    connection = sqlite3.connect(":memory:")
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(SCHEMA)
    return connection


def load_csv(connection: sqlite3.Connection, table: str, path: Path) -> None:
    """CSV の 1 行目を列の名前とし、2 行目からを表に入れる。空の値は NULL にする。"""
    with path.open(encoding="utf-8", newline="") as file:
        header, *records = csv.reader(file)
    columns = ", ".join(header)
    marks = ", ".join("?" for _ in header)
    sql = f"INSERT INTO {table} ({columns}) VALUES ({marks})"
    connection.executemany(sql, [[value or None for value in r] for r in records])


def load_sample(connection: sqlite3.Connection) -> None:
    """共通データ（業界・企業・市場シェア）を、参照される表から順に入れる。"""
    for table in ["industry", "company", "market_share"]:
        load_csv(connection, table, DATA_DIR / f"{table}.csv")


def industry_hhi(connection: sqlite3.Connection, industry_id: int) -> float:
    """業界のハーフィンダール指数を、SQL の集約で求める。シェアがなければ 0。"""
    row = connection.execute(
        "SELECT COALESCE(SUM(share * share), 0) FROM market_share"
        " WHERE industry_id = ?",
        (industry_id,),
    ).fetchone()
    return float(row[0])

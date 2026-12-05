import sqlite3

from lib.chapter07.industry import DATA_DIR, load_csv
from lib.chapter17.consumer import AdopterCategory, Loyalty, adopter_category, loyalty

MARKET_SCHEMA = """
CREATE TABLE customer (  -- 顧客
    id INTEGER PRIMARY KEY,
    age_group TEXT NOT NULL,
    attitude INTEGER NOT NULL CHECK (attitude BETWEEN 1 AND 5)
);
CREATE TABLE product (  -- 製品
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    product_class TEXT NOT NULL CHECK (product_class IN ('最寄品', '買回品', '専門品'))
);
CREATE TABLE purchase (  -- 購買
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customer (id),
    product_id INTEGER NOT NULL REFERENCES product (id),
    purchased_on TEXT NOT NULL,
    amount INTEGER NOT NULL CHECK (amount >= 0)
);
"""


def connect_market() -> sqlite3.Connection:
    connection = sqlite3.connect(":memory:")
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(MARKET_SCHEMA)
    return connection


def load_market_sample(connection: sqlite3.Connection) -> None:
    """共通データ（顧客 12 人・製品 5 つ・購買 40 件）を入れる。"""
    for table in ["customer", "product", "purchase"]:
        load_csv(connection, table, DATA_DIR / f"{table}.csv")


def sales_by_segment(connection: sqlite3.Connection) -> list[tuple[str, int, int]]:
    """年代（セグメント）ごとの、買った顧客の数と売上。売上の多い順。"""
    return connection.execute(
        "SELECT c.age_group, COUNT(DISTINCT c.id), SUM(p.amount)"
        " FROM purchase p JOIN customer c ON c.id = p.customer_id"
        " GROUP BY c.age_group ORDER BY SUM(p.amount) DESC"
    ).fetchall()


ADOPTION_ORDER = """
SELECT customer_id,
       (ROW_NUMBER() OVER (ORDER BY first_day, customer_id) - 1) * 1.0
       / COUNT(*) OVER ()
FROM (
    SELECT customer_id, MIN(purchased_on) AS first_day
    FROM purchase WHERE product_id = ? GROUP BY customer_id
)
ORDER BY first_day, customer_id
"""


def adopters(
    connection: sqlite3.Connection, product_id: int
) -> list[tuple[int, AdopterCategory]]:
    """製品を初めて買った日の順に、顧客の採用者区分を決める。"""
    rows = connection.execute(ADOPTION_ORDER, (product_id,)).fetchall()
    return [(customer, adopter_category(share)) for customer, share in rows]


LOYALTY_FACTS = """
SELECT c.id,
       CASE WHEN c.attitude >= :attitude_from THEN 1 ELSE 0 END,
       CASE WHEN COUNT(p.id) >= :repeat_from THEN 1 ELSE 0 END
FROM customer c LEFT JOIN purchase p ON p.customer_id = c.id
GROUP BY c.id
"""


def loyalty_by_customer(
    connection: sqlite3.Connection, repeat_from: int = 3, attitude_from: int = 4
) -> dict[int, Loyalty]:
    """態度（1〜5）と購買の回数から、顧客ごとのロイヤルティを決める。"""
    rows = connection.execute(
        LOYALTY_FACTS, {"repeat_from": repeat_from, "attitude_from": attitude_from}
    ).fetchall()
    return {c: loyalty(bool(high), bool(repeat)) for c, high, repeat in rows}

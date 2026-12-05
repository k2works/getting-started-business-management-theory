import sqlite3
from collections.abc import Mapping
from enum import Enum


class ActivityKind(Enum):
    """活動の区分"""

    PRIMARY = "主活動"
    SUPPORT = "支援活動"


class Activity(Enum):
    """価値連鎖の活動"""

    INBOUND_LOGISTICS = "購買物流"
    OPERATIONS = "製造"
    OUTBOUND_LOGISTICS = "出荷物流"
    MARKETING_AND_SALES = "販売・マーケティング"
    SERVICE = "サービス"
    FIRM_INFRASTRUCTURE = "全般管理"
    HUMAN_RESOURCES = "人事・労務管理"
    TECHNOLOGY = "技術開発"
    PROCUREMENT = "調達"

    @property
    def kind(self) -> ActivityKind:
        if self in PRIMARY_ACTIVITIES:
            return ActivityKind.PRIMARY
        return ActivityKind.SUPPORT


PRIMARY_ACTIVITIES = frozenset(
    {
        Activity.INBOUND_LOGISTICS,
        Activity.OPERATIONS,
        Activity.OUTBOUND_LOGISTICS,
        Activity.MARKETING_AND_SALES,
        Activity.SERVICE,
    }
)


def margin(sales: int, costs: Mapping[Activity, int]) -> int:
    """マージン = 売上高 − 活動の費用の合計"""
    if any(cost < 0 for cost in costs.values()):
        raise ValueError("活動の費用は 0 以上でなければならない")
    return sales - sum(costs.values())


SHEET_SCHEMA = """
CREATE TABLE activity_cost_sheet (  -- 活動の費用の表（正規化の前）
    business_name TEXT NOT NULL,
    business_sales INTEGER NOT NULL,
    activity_name TEXT NOT NULL,
    activity_kind TEXT NOT NULL,
    cost INTEGER NOT NULL
);
"""

VALUE_CHAIN_SCHEMA = """
CREATE TABLE business (  -- 事業
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    sales INTEGER NOT NULL CHECK (sales >= 0)
);
CREATE TABLE activity (  -- 価値連鎖の活動
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    kind TEXT NOT NULL
);
CREATE TABLE activity_cost (  -- 活動の費用
    business_id INTEGER NOT NULL REFERENCES business (id),
    activity_id INTEGER NOT NULL REFERENCES activity (id),
    cost INTEGER NOT NULL CHECK (cost >= 0),
    PRIMARY KEY (business_id, activity_id)
);
"""


def connect_value_chain() -> sqlite3.Connection:
    """正規化した表を作り、9 つの活動を、定義の順に入れる。"""
    connection = sqlite3.connect(":memory:")
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(VALUE_CHAIN_SCHEMA)
    connection.executemany(
        "INSERT INTO activity (name, kind) VALUES (?, ?)",
        [(activity.value, activity.kind.value) for activity in Activity],
    )
    return connection


def add_business(
    connection: sqlite3.Connection,
    name: str,
    sales: int,
    costs: Mapping[Activity, int],
) -> None:
    """事業を 1 行と、活動の費用を活動ごとに 1 行ずつ入れる。"""
    cursor = connection.execute(
        "INSERT INTO business (name, sales) VALUES (?, ?)", (name, sales)
    )
    connection.executemany(
        "INSERT INTO activity_cost (business_id, activity_id, cost)"
        " SELECT ?, id, ? FROM activity WHERE name = ?",
        [(cursor.lastrowid, cost, activity.value) for activity, cost in costs.items()],
    )


MARGIN_QUERY = """
SELECT business.name, business.sales - COALESCE(SUM(activity_cost.cost), 0)
FROM business
LEFT JOIN activity_cost ON activity_cost.business_id = business.id
GROUP BY business.id
ORDER BY business.id
"""


def business_margins(connection: sqlite3.Connection) -> dict[str, int]:
    """事業ごとのマージンを、表に持たずに、SQL で導く。"""
    return dict(connection.execute(MARGIN_QUERY).fetchall())

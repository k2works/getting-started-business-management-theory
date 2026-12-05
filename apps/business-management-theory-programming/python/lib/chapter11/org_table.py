import sqlite3

from lib.chapter07.industry import DATA_DIR, load_csv
from lib.chapter11.organization import OrgUnit, UnitKind

ORG_SCHEMA = """
CREATE TABLE org_unit (  -- 組織単位
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    kind TEXT NOT NULL CHECK (kind IN ('ライン', 'スタッフ')),
    parent_id INTEGER REFERENCES org_unit (id)
);
CREATE TABLE employee (  -- 社員
    id INTEGER PRIMARY KEY,
    org_unit_id INTEGER NOT NULL REFERENCES org_unit (id)
);
"""


def connect_organization() -> sqlite3.Connection:
    connection = sqlite3.connect(":memory:")
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(ORG_SCHEMA)
    return connection


def load_organization_sample(connection: sqlite3.Connection) -> None:
    """共通データ（組織単位・社員）を入れる。上位の組織単位が先に並んでいる。"""
    for table in ["org_unit", "employee"]:
        load_csv(connection, table, DATA_DIR / f"{table}.csv")


SUBTREE_QUERY = """
WITH RECURSIVE subtree (id, name, level) AS (
    SELECT id, name, 1 FROM org_unit WHERE name = ?
    UNION ALL
    SELECT child.id, child.name, subtree.level + 1
    FROM org_unit AS child
    JOIN subtree ON child.parent_id = subtree.id
)
"""


def subtree(connection: sqlite3.Connection, name: str) -> list[tuple[str, int]]:
    """組織単位と、その下のすべての組織単位を、（名前, 段）で返す。"""
    sql = SUBTREE_QUERY + "SELECT name, level FROM subtree ORDER BY level, id"
    return connection.execute(sql, (name,)).fetchall()


def headcount(connection: sqlite3.Connection, name: str) -> int:
    """組織単位とその下のすべての組織単位に属する、社員の数。"""
    sql = SUBTREE_QUERY + (
        "SELECT COUNT(*) FROM employee"
        " JOIN subtree ON employee.org_unit_id = subtree.id"
    )
    return int(connection.execute(sql, (name,)).fetchone()[0])


def load_tree(connection: sqlite3.Connection, name: str) -> OrgUnit:
    """表から、組織単位の木（ドメインモデル）を、上から再帰で組み立てる。"""
    row = connection.execute(
        "SELECT id, kind FROM org_unit WHERE name = ?", (name,)
    ).fetchone()
    if row is None:
        raise LookupError(f"組織単位 {name} はない")
    children = connection.execute(
        "SELECT name FROM org_unit WHERE parent_id = ? ORDER BY id", (row[0],)
    ).fetchall()
    return OrgUnit(
        name,
        UnitKind(row[1]),
        tuple(load_tree(connection, child) for (child,) in children),
    )

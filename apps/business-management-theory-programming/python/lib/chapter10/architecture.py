import sqlite3
from dataclasses import dataclass
from enum import Enum


@dataclass(frozen=True)
class Component:
    """部品"""

    name: str


@dataclass(frozen=True)
class Interface:
    """インターフェース"""

    name: str
    standardized: bool


@dataclass(frozen=True)
class Connection:
    """部品のつながり"""

    a: Component
    b: Component
    interface: Interface

    def __post_init__(self) -> None:
        if self.a == self.b:
            raise ValueError("同じ部品どうしは、つながらない")


class ArchitectureType(Enum):
    """製品アーキテクチャ"""

    INTEGRAL = "インテグラル型"
    MODULAR = "モジュール型"


@dataclass(frozen=True)
class Product:
    """製品"""

    name: str
    connections: tuple[Connection, ...]

    def modularity(self) -> float:
        if not self.connections:
            raise ValueError("部品のつながりがないので、求められない")
        standard = [c for c in self.connections if c.interface.standardized]
        return len(standard) / len(self.connections)

    def architecture_type(self, threshold: float = 0.5) -> ArchitectureType:
        if self.modularity() >= threshold:
            return ArchitectureType.MODULAR
        return ArchitectureType.INTEGRAL


ARCHITECTURE_SCHEMA = """
CREATE TABLE component (  -- 部品
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE interface (  -- インターフェース
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    standardized INTEGER NOT NULL CHECK (standardized IN (0, 1))
);
CREATE TABLE connection (  -- 部品のつながり
    a_id INTEGER NOT NULL REFERENCES component (id),
    b_id INTEGER NOT NULL REFERENCES component (id),
    interface_id INTEGER NOT NULL REFERENCES interface (id),
    PRIMARY KEY (a_id, b_id),
    CHECK (a_id < b_id)
);
"""


def connect_architecture() -> sqlite3.Connection:
    connection = sqlite3.connect(":memory:")
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(ARCHITECTURE_SCHEMA)
    return connection


def _component_id(db: sqlite3.Connection, component: Component) -> int:
    db.execute("INSERT OR IGNORE INTO component (name) VALUES (?)", (component.name,))
    sql = "SELECT id FROM component WHERE name = ?"
    return int(db.execute(sql, (component.name,)).fetchone()[0])


def save_product(db: sqlite3.Connection, product: Product) -> None:
    """つながりを 1 行ずつ入れる。2 つの部品は、id の小さい方を a にする。"""
    for c in product.connections:
        ids = sorted([_component_id(db, c.a), _component_id(db, c.b)])
        db.execute(
            "INSERT OR IGNORE INTO interface (name, standardized) VALUES (?, ?)",
            (c.interface.name, c.interface.standardized),
        )
        db.execute(
            "INSERT INTO connection (a_id, b_id, interface_id)"
            " SELECT ?, ?, id FROM interface WHERE name = ?",
            (*ids, c.interface.name),
        )


LOAD_CONNECTIONS = """
SELECT a.name, b.name, interface.name, interface.standardized
FROM connection
JOIN component AS a ON a.id = connection.a_id
JOIN component AS b ON b.id = connection.b_id
JOIN interface ON interface.id = connection.interface_id
"""


def load_product(db: sqlite3.Connection, name: str) -> Product:
    """表は 1 つの製品だけを持つ。つながりをすべて読み、製品に組み立てる。"""
    rows = db.execute(LOAD_CONNECTIONS).fetchall()
    connections = tuple(
        Connection(Component(a), Component(b), Interface(i, bool(s)))
        for a, b, i, s in rows
    )
    return Product(name, connections)


def sql_modularity(db: sqlite3.Connection) -> float:
    """標準のインターフェースのつながりの割合を、SQL の平均で求める。"""
    sql = (
        "SELECT AVG(interface.standardized) FROM connection"
        " JOIN interface ON interface.id = connection.interface_id"
    )
    return float(db.execute(sql).fetchone()[0])

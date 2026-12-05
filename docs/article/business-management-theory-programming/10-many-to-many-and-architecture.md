---
type: Article
title: "第 10 章: 多対多と関連クラス（製品アーキテクチャと国際化の戦略）"
description: "部品とインターフェースのつながりを関連クラスと中間の表で表し、製品アーキテクチャの型を判定する。A-U モデルを状態機械図に、I-R フレームワークを 2 軸の分類にする。第 2 部の到達チェックつき。"
tags: [article,business-management-theory-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-05T00:00:00Z }
---

# 第 10 章: 多対多と関連クラス（製品アーキテクチャと国際化の戦略）

## 10.1 この章の地図

第 7 章の業界と企業は、市場シェアの表を挟んで **多対多** でした。1 つの業界に複数の企業が、1 つの企業が複数の業界にいます。そして、「業界と企業の組」ごとに、シェアという値がありました。

この章では、多対多の関係と、組ごとの値を、正面から扱います。組ごとの値を持つクラスを **関連クラス**、表では **中間の表** といいます。題材は、製品を部品のつながりとして見る **製品アーキテクチャ** です。部品と部品は多対多につながり、つながりごとに「どのインターフェースでつながるか」が決まります。

あわせて、イノベーションの段階を表す **A-U モデル**（状態機械図）と、国際化の戦略の型を表す **I-R フレームワーク**（2 軸の分類）を扱います。第 2 部（データモデル）の最後の章です。

| 項目 | 内容 |
| :--- | :--- |
| 企業経営理論の題材 | 製品アーキテクチャ（インテグラル型・モジュール型）、A-U モデル、イノベーション（持続的・破壊的）、デファクトとデジュリ、戦略的提携と M&A、I-R フレームワーク |
| 新しく使う Python | SQL の表の別名（`AS`）と `JOIN` の連鎖、`AVG`、`sorted` |
| 新しく使うモデリング | 多対多、関連クラス、中間の表、自分の表どうしの多対多 |
| 完成形 | `Component`・`Interface`・`Connection`・`ArchitectureType`・`Product`、`ARCHITECTURE_SCHEMA`・`connect_architecture`・`save_product`・`load_product`・`sql_modularity`、`AuPhase`・`AU_TRANSITIONS`、`IrPosition`・`classify_ir`。そのテスト |
| ファイル | 実装: `lib/chapter10/architecture.py`・`lib/chapter10/innovation.py`・`lib/chapter10/international.py`／テスト: `test/chapter10/`（自分で書くときは `practice/chapter10/`） |
| 前提 | 第 5 章（状態機械図、2 軸の分類）、第 7〜9 章（表・`JOIN`・集約関数） |

### 用語とコードの対応

| 企業経営理論の言葉 | 意味 | コードの名前 |
| :--- | :--- | :--- |
| 部品 | 製品を組み立てる単位 | `Component`、`component` テーブル |
| インターフェース | 部品と部品のつなぎ方。業界で標準になっているかどうか | `Interface`、`interface` テーブル |
| 部品のつながり | 2 つの部品と、そのつなぎ方の組（関連クラス） | `Connection`、`connection` テーブル |
| 製品アーキテクチャ | 部品のつなぎ方の設計思想 | `ArchitectureType`、`Product.architecture_type` |
| A-U モデルの段階 | 流動期・移行期・固定期 | `AuPhase`、`AU_TRANSITIONS` |
| I-R フレームワーク | 世界での統合と各国への適応の要請で、国際化の戦略を分ける | `IrPosition`、`classify_ir` |

## 10.2 予想する

架空商事の新しい調理家電は、4 つの部品からなります（構成は架空のものです）。

| 部品 | 部品 | つなぎ方 | 業界の標準か |
| :--- | :--- | :--- | :--- |
| 本体 | 加熱部 | 専用の配線 | 標準ではない |
| 本体 | 操作パネル | USB 給電 | 標準 |
| 操作パネル | アプリ | 無線通信 | 標準 |

1. 3 つのつながりのうち、標準のインターフェースでつながる割合はいくつですか。この記事では、その割合が 0.5 以上ならモジュール型、未満ならインテグラル型とします。どちらですか
2. 架空商事は、業務用厨房機器で海外に出ます。国ごとに厨房の規格や料理が違い、各国に合わせる必要が大きく、世界で部品や設計を共通にする必要は小さい、と考えています。I-R フレームワークのどの型ですか
3. ある製品の業界で、多くの企業が同じ基本の設計（ドミナントデザイン）を採るようになりました。A-U モデルのどの段階に移りましたか。その段階で中心になるのは、製品と工程のどちらのイノベーションですか
4. **図を描く**: 製品・部品のつながり・部品・インターフェースのクラス図を描いてください。つながりは、2 つの部品と、1 つのインターフェースを指します。部品どうしの多対多を、つながりのクラスでどう表すかがポイントです

クラス図の枠の例です。

<!-- diagram: manual -->
```plantuml
@startuml
hide empty members
class "Product「製品」" as P
class "?「部品のつながり」" as C
class "Component「部品」" as A
P --> "*" C : ?
C --> "?" A : ?
@enduml
```

## 10.3 製品アーキテクチャと国際化の考え方

### 製品アーキテクチャ

**製品アーキテクチャ** は、製品を部品に分け、部品どうしをどうつなぐかの設計思想です。

| 型 | つなぎ方 | 例 |
| :--- | :--- | :--- |
| モジュール型（組み合わせ型） | 部品どうしを、標準のインターフェースでつなぐ。部品を取り替えても、ほかの部品を設計し直さなくてよい | パソコン（USB や業界標準の規格でつなぐ） |
| インテグラル型（擦り合わせ型） | 部品どうしを、その製品のためだけに調整してつなぐ。部品の設計が互いに強く依存する | 自動車のエンジンと車体 |

モジュール型は、部品を組み合わせるだけで製品を作れるので、新しい企業が参入しやすく、価格の競争になりやすい、とされます。インテグラル型は、擦り合わせの技術が強みになり、模倣されにくい、とされます。

この章では、つながりのうち標準のインターフェースでつながる割合を **モジュール度** とし、0.5 以上をモジュール型とします。割合と基準は **この記事の簡単な定義** で、基準は引数で変えられるようにします。

インターフェースの標準には、市場の競争の結果として決まる **デファクトスタンダード**（事実上の標準）と、標準化の機関が決める **デジュリスタンダード**（公的な標準）があります。利用者が増えるほど価値が上がる性質（**ネットワーク外部性**）があると、デファクトスタンダードの争いは、1 つの規格に急速に集まりやすくなります。この章では、標準かどうかを `bool` の値だけで表します。

### A-U モデル

アバナシーとアッターバックの **A-U モデル** は、産業の発展とともに、イノベーションの中心が移ることを表します。

| 段階 | 様子 | 中心となるイノベーション |
| :--- | :--- | :--- |
| 流動期 | さまざまな設計の製品が試される | 製品のイノベーション |
| 移行期 | ドミナントデザイン（業界の基本の設計）が現れ、作り方の改善に移る | 工程（作り方）のイノベーション |
| 固定期 | 生産の工程が定まり、効率を競う | 製品と工程の小さな改良 |

段階は、出来事によって一方向に移ります。第 5 章と同じく、遷移の表にして、状態機械図を生成します。既存の顧客の求める性能を高める **持続的イノベーション** と、性能の低い安い製品から既存の市場を崩す **破壊的イノベーション**、そして優良な企業ほど破壊的イノベーションに対応しにくい **イノベーションのジレンマ** は、この章ではモデルにしません。

### 提携と国際化

企業どうしが資源を持ち寄る **戦略的提携**（業務提携・資本提携・合弁）は、企業と企業の多対多の関係です（練習問題で表にします）。企業を買う・合わせる **M&A** は、提携より強く、速く資源を得られる一方で、統合の費用がかかります。

国際化の戦略の型は、**I-R フレームワーク** で、世界での統合（Integration）の要請と、各国への適応（Responsiveness）の要請の 2 軸で分けます。4 つの型の名前は、バートレットとゴシャールの類型によります。

| | 適応の要請が強い | 適応の要請が強くない |
| :--- | :--- | :--- |
| 統合の要請が強い | トランスナショナル | グローバル |
| 統合の要請が強くない | マルチナショナル（マルチドメスティック） | インターナショナル |

### 多対多と関連クラス

部品と部品は、多対多につながります。本体は加熱部と操作パネルに、操作パネルは本体とアプリにつながります。そして、つながりごとに、インターフェースが決まります。

このように、**関係そのものが値を持つ** ときは、関係をクラスにします。これが **関連クラス** です。表では、2 つの外部キー（つなぐ 2 つの部品）と、関係の値（インターフェース）を持つ **中間の表** にします。第 7 章の市場シェアの表も、業界と企業の中間の表で、シェアが関係の値でした。

## 10.4 ドメインモデル

### Red: 部品のつながりのテストを書く

`practice/chapter10/` を作り、`practice/chapter10/test_architecture.py` に次の内容を書きます。

<!-- replay: set practice/chapter10/test_architecture.py -->
```python
import dataclasses

import pytest

from practice.chapter10.architecture import (
    ArchitectureType,
    Component,
    Connection,
    Interface,
    Product,
)

BODY = Component("本体")
HEATER = Component("加熱部")
PANEL = Component("操作パネル")
APP = Component("アプリ")
USB = Interface("USB 給電", standardized=True)
WIRELESS = Interface("無線通信", standardized=True)
CUSTOM = Interface("専用の配線", standardized=False)

COOKER = Product(
    "調理家電",
    (
        Connection(BODY, HEATER, CUSTOM),
        Connection(BODY, PANEL, USB),
        Connection(PANEL, APP, WIRELESS),
    ),
)


def test_モジュール度は標準のインターフェースでつながる割合() -> None:
    assert COOKER.modularity() == pytest.approx(2 / 3)


def test_すべて標準ならモジュール型で標準がなければインテグラル型() -> None:
    assert COOKER.architecture_type() is ArchitectureType.MODULAR
    custom = Product("専用機", (Connection(BODY, HEATER, CUSTOM),))
    assert custom.architecture_type() is ArchitectureType.INTEGRAL


def test_モジュール度が基準ちょうどならモジュール型() -> None:
    half = Product(
        "半分", (Connection(BODY, HEATER, CUSTOM), Connection(BODY, PANEL, USB))
    )
    assert half.architecture_type() is ArchitectureType.MODULAR
    assert half.architecture_type(threshold=0.6) is ArchitectureType.INTEGRAL


def test_つながりのない製品のモジュール度は求められない() -> None:
    with pytest.raises(ValueError, match="部品のつながりがない"):
        Product("部品 1 つ", ()).modularity()


def test_同じ部品どうしはつながらない() -> None:
    with pytest.raises(ValueError, match="同じ部品どうしは、つながらない"):
        Connection(BODY, BODY, USB)


def test_製品とつながりは作った後で変えられない() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        COOKER.name = "専用機"  # type: ignore[misc]
    with pytest.raises(dataclasses.FrozenInstanceError):
        COOKER.connections[0].interface = USB  # type: ignore[misc]
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter10.architecture'
```

### Green: つながりを関連クラスにする

`practice/chapter10/architecture.py` を作ります。

<!-- replay: set practice/chapter10/architecture.py -->
```python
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
```

<!-- replay: run -->
```text
6 passed
```

- `Connection` は、2 つの部品（`a` と `b`）と、1 つのインターフェースを持つ、関連クラスです。部品どうしの多対多を、「つながり」という 1 つのクラスの並びで表します
- 部品やインターフェースの中に、つながりの並びを持たせていません。部品の側に「つながる部品の一覧」を持たせると、本体と加熱部のつながりを、本体と加熱部の両方に書くことになり、インターフェースをどちらに書くかも決まりません
- `__post_init__` は、同じ部品どうしのつながりを、作るときに止めます
- `modularity` は、標準のつながりの数 ÷ すべてのつながりの数です。`architecture_type` は、第 5 章と同じく、基準ちょうどを「高い」側（モジュール型）に入れます

## 10.5 データモデル

### Red: 中間の表のテストを書く

部品・インターフェース・つながりの 3 つの表にします。`import` の行を書き換えて、テストを足します。

<!-- replay: imports practice/chapter10/test_architecture.py -->
```python
import dataclasses
import sqlite3

import pytest

from practice.chapter10.architecture import (
    ArchitectureType,
    Component,
    Connection,
    Interface,
    Product,
    connect_architecture,
    load_product,
    save_product,
    sql_modularity,
)
```

<!-- replay: add practice/chapter10/test_architecture.py -->
```python
def test_保存した製品の部品のつながりを取り出せる() -> None:
    connection = connect_architecture()
    save_product(connection, COOKER)
    loaded = load_product(connection, "調理家電")
    assert set(loaded.connections) == set(COOKER.connections)


def test_モジュール度をSQLで求める() -> None:
    connection = connect_architecture()
    save_product(connection, COOKER)
    assert sql_modularity(connection) == pytest.approx(COOKER.modularity())


def test_同じ2つの部品のつながりは向きを変えても2行にできない() -> None:
    connection = connect_architecture()
    twice = Product(
        "重複", (Connection(BODY, PANEL, USB), Connection(PANEL, BODY, CUSTOM))
    )
    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE"):
        save_product(connection, twice)
```

- 1 つ目のテストは、つながりを `set` にして比べます。表から取り出す行の順は、決まっていないからです
- 3 つ目のテストは、「本体と操作パネル」と「操作パネルと本体」を、同じつながりとして扱うことを確かめます。部品のつながりには向きがないので、向きを変えて 2 回入れられると、同じつながりが 2 つになります

<!-- replay: run -->
```text
ImportError: cannot import name 'connect_architecture'
```

### Green: 中間の表と JOIN の連鎖

`import` の行を書き換えて、末尾に足します。

<!-- replay: imports practice/chapter10/architecture.py -->
```python
import sqlite3
from dataclasses import dataclass
from enum import Enum
```

<!-- replay: add practice/chapter10/architecture.py -->
```python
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
```

<!-- replay: run -->
```text
9 passed
```

スキーマを読みます。

- `connection` の表が中間の表です。2 つの部品を指す外部キー（`a_id`・`b_id`）と、関係の値であるインターフェースを指す外部キー（`interface_id`）を持ちます
- `a_id` と `b_id` は、どちらも同じ `component` の表を指します。自分の表どうしの多対多です
- `CHECK (a_id < b_id)` は、番号の小さい部品を必ず `a` にする制約です。これで「操作パネルと本体」は「本体と操作パネル」と同じ行の形になり、主キー（`a_id`, `b_id`）が重なりを止めます。`save_product` の `sorted` が、2 つの番号を小さい順に並べます
- `standardized` は、`0` か `1` の整数です。SQLite には真偽値の型がないので、`CHECK` で 0 と 1 だけにします

`LOAD_CONNECTIONS` を読みます。

- `JOIN component AS a ON a.id = connection.a_id` の `AS a` は、表の **別名** です。同じ `component` の表を 2 回つなぐので、1 回目を `a`、2 回目を `b` と呼び分けます
- 4 つの表を、`JOIN` を連ねてつなぎます。1 行に、2 つの部品の名前と、インターフェースの名前と、標準かどうかがそろいます
- `load_product` は、行からドメインモデルの `Connection` を組み立て直します。`bool(s)` で、0 と 1 を `False` と `True` に戻します。表は 1 つの製品だけを持ち、製品の名前の列はないので、名前は引数で受け取ります。いくつもの製品を入れるなら、製品の表を足し、`connection` に製品の id の列を足します

`sql_modularity` の `AVG(interface.standardized)` は、0 と 1 の平均です。1 の割合、つまり標準のつながりの割合になります。Python の `modularity` と同じ値を、SQL の集約関数で求めています。

### A-U モデルと I-R フレームワーク

A-U モデルは第 5 章の遷移の表と、I-R フレームワークは第 5・8・9 章の 2 軸の分類と、同じ形です。完成形を読んでください。

```python
AU_TRANSITIONS = {
    AuPhase.FLUID: {InnovationEvent.DOMINANT_DESIGN: AuPhase.TRANSITIONAL},
    AuPhase.TRANSITIONAL: {InnovationEvent.PROCESS_FIXED: AuPhase.SPECIFIC},
}


INNOVATION_FOCUS = {
    AuPhase.FLUID: "製品のイノベーション",
    AuPhase.TRANSITIONAL: "工程のイノベーション",
    AuPhase.SPECIFIC: "製品と工程の小さな改良",
}
```

```python
def classify_ir(global_integration: bool, local_responsiveness: bool) -> IrPosition:
    """世界での統合の要請と、各国への適応の要請の強さで、類型を決める。"""
    match (global_integration, local_responsiveness):
        case (True, True):
            return IrPosition.TRANSNATIONAL
        case (True, False):
            return IrPosition.GLOBAL
        case (False, True):
            return IrPosition.MULTINATIONAL
        case _:
            return IrPosition.INTERNATIONAL
```

テスト（`test/chapter10/test_strategy.py`）は、I-R の 4 つの型と、流動期から 2 つの出来事で固定期まで移り、固定期から先の移り変わりがないこと、すべての段階に中心のイノベーションがあることを確かめます。

### Refactor: 完成した実装

完成形 `lib/chapter10/` と見比べてください。章全体のテストは、A-U モデルと I-R フレームワークの 6 件を含めて、次のとおりです。

```bash
uv run pytest test/chapter10
```

```text
15 passed
```

### 予想の答え合わせ

数値の問いを確かめます。次の内容を `practice/chapter10/answer.py` に保存して、`uv run python -m practice.chapter10.answer` で実行します。

```python
from lib.chapter10.architecture import Component, Connection, Interface, Product
from lib.chapter10.innovation import AU_TRANSITIONS, INNOVATION_FOCUS, AuPhase
from lib.chapter10.innovation import InnovationEvent
from lib.chapter10.international import classify_ir

body, heater = Component("本体"), Component("加熱部")
panel, app = Component("操作パネル"), Component("アプリ")
cooker = Product(
    "調理家電",
    (
        Connection(body, heater, Interface("専用の配線", standardized=False)),
        Connection(body, panel, Interface("USB 給電", standardized=True)),
        Connection(panel, app, Interface("無線通信", standardized=True)),
    ),
)
print(round(cooker.modularity(), 2), cooker.architecture_type().value)
print(classify_ir(global_integration=False, local_responsiveness=True).value)
phase = AU_TRANSITIONS[AuPhase.FLUID][InnovationEvent.DOMINANT_DESIGN]
print(phase.value, INNOVATION_FOCUS[phase])
```

```text
0.67 モジュール型
マルチナショナル
移行期 工程のイノベーション
```

- 1 つ目の問い: 3 つのうち 2 つが標準なので 0.67 で、この記事の定義ではモジュール型です。ただし、加熱部は専用の配線でつながるので、加熱の制御は擦り合わせの技術として残ります
- 2 つ目の問い: 適応の要請だけが強いので、マルチナショナルです。各国の子会社に、設計や販売の判断を任せる型です
- 3 つ目の問い: ドミナントデザインが現れると移行期に移り、作り方の改善（工程のイノベーション）が中心になります

クラス図は、実装から **生成した** ものです。手で描いた図と見比べてください。

<!-- diagram: ch10-architecture -->
```plantuml
@startuml
title 製品アーキテクチャ（第 10 章）
hide empty members
class "Product「製品」" as Product {
  + name: str
  + modularity(): float
  + architecture_type(threshold: float): ArchitectureType
}
class "Connection「部品のつながり」" as Connection {
}
class "Component「部品」" as Component {
  + name: str
}
class "Interface「インターフェース」" as Interface {
  + name: str
  + standardized: bool
}
enum "ArchitectureType「製品アーキテクチャ」" as ArchitectureType {
  INTEGRAL「インテグラル型」
  MODULAR「モジュール型」
}
Product --> "*" Connection : connections
Connection --> "1" Component : a
Connection --> "1" Component : b
Connection --> "1" Interface : interface
@enduml
```

見比べる観点です。

- **関連クラス**: 部品どうしは、直接の線で結ばれていません。`Connection` から `Component` へ、`a` と `b` の 2 本の線があります。多対多を、関連クラスへの 2 つの多対一に分けた形です
- **関係の値**: インターフェースは、部品ではなく `Connection` から指されます。「どうつながるか」は、つながりの値だからです
- **多重度**: `Connection` から部品とインターフェースへは、どれも 1 です。製品から `Connection` へは `*` です

表の ER 図です。

<!-- diagram: ch10-architecture-er -->
```plantuml
@startuml
title 部品のつながりの表（第 10 章）
hide circle
entity "component「部品」" as component {
  * id : INTEGER <<PK>>
  --
  * name : TEXT
}
entity "interface「インターフェース」" as interface {
  * id : INTEGER <<PK>>
  --
  * name : TEXT
  * standardized : INTEGER
}
entity "connection「部品のつながり」" as connection {
  * a_id : INTEGER <<PK>> <<FK>>
  * b_id : INTEGER <<PK>> <<FK>>
  --
  * interface_id : INTEGER <<FK>>
}
component ||--o{ connection : a_id
component ||--o{ connection : b_id
interface ||--o{ connection : interface_id
@enduml
```

- `component` から `connection` へ、`a_id` と `b_id` の 2 本の線があります。クラス図の関連クラス `Connection` が、中間の表 `connection` になりました

A-U モデルの状態機械図です。第 5 章の PPM と違い、一方向に進みます。

<!-- diagram: ch10-au-model -->
```plantuml
@startuml
title A-U モデルの段階（第 10 章）
state "FLUID「流動期」" as FLUID
state "TRANSITIONAL「移行期」" as TRANSITIONAL
state "SPECIFIC「固定期」" as SPECIFIC
[*] --> FLUID
FLUID --> TRANSITIONAL : ドミナントデザインが現れる
TRANSITIONAL --> SPECIFIC : 生産の工程が定まる
@enduml
```

## 10.6 規則で言うと

1. **関係そのものが値を持つなら、関係をクラス（関連クラス）にし、表では中間の表にする。** 値をどちらか片方に持たせない
2. **向きのない関係は、順序を決めて 1 つの形にする。** 番号の小さい方を先にし、制約と主キーで重なりを止める
3. **同じ表を 2 回つなぐときは、別名で呼び分ける**

| 混同しやすい点 | モデルの違い |
| :--- | :--- |
| モジュール型とインテグラル型 | つながりのインターフェースが標準か、その製品のための調整か。`Interface.standardized` の割合の違い |
| グローバルとマルチナショナル | 2 軸のどちらが強いか。グローバルは統合、マルチナショナルは適応 |
| 関連と関連クラス | 関連は線だけで、値を持たない。関連クラスは、線そのものが属性を持つ |

**このモデルが成り立たない場面**: この章のモジュール度は、つながりの数の割合です。実際には、つながりの重要さ（加熱の制御が製品の価値の中心、など）が違い、数の割合だけでは型を決められません。また、製品アーキテクチャは、部品どうしの物理的なつながりだけでなく、機能と部品の対応（1 つの機能を 1 つの部品が受け持つか）でも説明されます。

## 10.7 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、`ARCHITECTURE_SCHEMA` の `connection` の表を書いてください |
| 生成 | ある部品につながる部品の名前を、名前の順に返すメソッド `neighbors(component: Component) -> list[str]` を、`Product` を受け取る関数として、テストから書いてください |
| 交互 | 第 7 章の市場シェアの表と、この章のつながりの表は、どちらも中間の表です。違いは何ですか |
| 図 | 企業と企業の戦略的提携（提携の種類と、始めた年を持つ）の表を、ER 図に描いてください |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 3 つの外部キー、`CHECK (a_id < b_id)`、組の主キーがあるかを確かめてください。

    **生成**: 向きのない関係なので、つながりの `a` と `b` の両方を調べ、どちらかがその部品なら、もう片方を集めます。

    ```python
    def neighbors(product: Product, component: Component) -> list[str]:
        names = []
        for c in product.connections:
            if c.a == component:
                names.append(c.b.name)
            elif c.b == component:
                names.append(c.a.name)
        return sorted(names)


    def test_本体につながる部品() -> None:
        body, heater, panel = Component("本体"), Component("加熱部"), Component("操作パネル")
        usb = Interface("USB 給電", standardized=True)
        product = Product("調理家電", (Connection(body, heater, usb), Connection(panel, body, usb)))
        assert neighbors(product, body) == ["加熱部", "操作パネル"]
        assert neighbors(product, heater) == ["本体"]
    ```

    **交互**: 市場シェアの表は、2 つの **違う** 表（業界と企業）をつなぎます。つながりの表は、**同じ** 表（部品）を 2 回つなぎます。そのため、つながりの表には、向きの重なりを止める制約（`a_id < b_id`）が要ります。

    **図**: 提携は、企業の表を 2 回指す中間の表です。提携の種類と始めた年が、関係の値です。

    <!-- diagram: manual -->
    ```plantuml
    @startuml
    hide circle
    entity "company「企業」" as company {
      * id : INTEGER <<PK>>
      --
      * name : TEXT
    }
    entity "alliance「戦略的提携」" as alliance {
      * a_id : INTEGER <<PK>> <<FK>>
      * b_id : INTEGER <<PK>> <<FK>>
      --
      * kind : TEXT
      * start_year : INTEGER
    }
    company ||--o{ alliance : a_id
    company ||--o{ alliance : b_id
    @enduml
    ```

## 10.8 振り返り

- 予想のクラス図で、部品と部品を直接の線で結び、インターフェースの置き場に困りませんでしたか

## 10.9 到達チェック（第 2 部）

第 7〜10 章の内容を、**本文を見ずに、白紙に** 書き出してください。書けなかった項目の章に戻ります。

| 書き出す項目 | 戻る章 |
| :--- | :--- |
| ドメインモデル（クラス）とデータモデル（表）の違いを、業界を例に説明する | 第 7・8 章 |
| 業界・企業・市場シェアの ER 図を、主キー・外部キー・多重度つきで **描く** | 第 7 章 |
| リポジトリのクラス図（インターフェースと 2 つの実装）を **描く** | 第 8 章 |
| 5 つの競争要因の名前と、競争地位の 2 軸 | 第 8 章 |
| 正規化の前の表と後の表を、ER 図で **描く**。第 2 正規形にする手順を説明する | 第 9 章 |
| 価値連鎖の主活動 5 つと支援活動 4 つ、マージンを導出属性にする理由 | 第 9 章 |
| 多対多を関連クラスと中間の表にする手順を、部品のつながりのクラス図と ER 図で **描く** | 第 10 章 |
| 製品アーキテクチャの 2 つの型の違いを、インターフェースで説明する | 第 10 章 |

## 10.10 まとめ

- 部品どうしの多対多を、関連クラス `Connection` と中間の表 `connection` にした
- 向きのない関係を、番号の順と制約で 1 つの形にし、表の別名で同じ表を 2 回つないだ
- A-U モデルを遷移の表と状態機械図に、I-R フレームワークを 2 軸の分類にした

第 3 部では、組織に進みます。第 11 章では、組織の単位が上の単位を指す **自己参照** の関連と、組織図の木構造を扱います。

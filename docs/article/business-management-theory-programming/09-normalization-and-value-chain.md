---
type: Article
title: "第 9 章: 正規化と導出属性（価値連鎖と競争の基本戦略）"
description: "価値連鎖の活動の費用を題材に、繰り返しのある表を正規化し、マージンを表に持たずに SQL の JOIN と GROUP BY で導く。競争の基本戦略を 2 軸で分ける。"
tags: [article,business-management-theory-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-05T00:00:00Z }
---

# 第 9 章: 正規化と導出属性（価値連鎖と競争の基本戦略）

## 9.1 この章の地図

第 7 章では、「同じ名前を何度も書かないように、表をものごとごとに分ける」と説明しました。この章では、その分け方の規則である **正規化** を学びます。あわせて、ほかの値から計算で求められる値（**導出属性**）は、表に持たずに、問い合わせで求める、という考え方を学びます。

題材は、企業の活動を 9 つに分けて、どこで価値を生んでいるかを見る **価値連鎖** です。価値連鎖の **マージン** は、売上高から活動の費用を引いた額で、まさに導出属性です。もう 1 つ、事業戦略の型である **競争の基本戦略** も扱います。

| 項目 | 内容 |
| :--- | :--- |
| 企業経営理論の題材 | 価値連鎖（主活動 5・支援活動 4・マージン）、競争の基本戦略（コストリーダーシップ・差別化・集中）、先発優位と後発優位 |
| 新しく使う Python | SQL の `GROUP BY` と `LEFT JOIN`、`UPDATE`、`cursor.lastrowid` |
| 新しく使うモデリング | 正規化（第 1〜第 3 正規形）、関数従属、導出属性 |
| 完成形 | `ActivityKind`・`Activity`・`PRIMARY_ACTIVITIES`・`margin`、`SHEET_SCHEMA`・`VALUE_CHAIN_SCHEMA`・`connect_value_chain`・`add_business`・`MARGIN_QUERY`・`business_margins`、`GenericStrategy`・`classify_generic_strategy`。そのテスト |
| ファイル | 実装: `lib/chapter09/value_chain.py`・`lib/chapter09/strategy.py`／テスト: `test/chapter09/`（自分で書くときは `practice/chapter09/`） |
| 前提 | 第 5 章（`match` で 2 軸を分ける）、第 7 章（表・主キー・外部キー、`SUM`） |

### 用語とコードの対応

| 企業経営理論の言葉 | 意味 | コードの名前 |
| :--- | :--- | :--- |
| 価値連鎖の活動 | 企業の活動を 9 つに分けたもの | `Activity` |
| 主活動・支援活動 | 製品が顧客に届くまでの流れの活動と、それを支える活動 | `ActivityKind`、`Activity.kind` |
| マージン | 売上高から、すべての活動の費用を引いた額 | `margin`、`MARGIN_QUERY` |
| 競争の基本戦略 | 戦略の対象と優位の源泉で決まる、4 つの型 | `GenericStrategy`、`classify_generic_strategy` |

## 9.2 予想する

架空商事は、事業ごとに、価値連鎖の活動の費用を表にまとめていました（数値は架空のものです）。

| 事業の名前 | 事業の売上高 | 活動の名前 | 活動の区分 | 費用 |
| :--- | ---: | :--- | :--- | ---: |
| 家庭用調理家電 | 1000 | 製造 | 主活動 | 600 |
| 業務用厨房機器 | 800 | 製造 | 主活動 | 300 |
| 業務用厨房機器 | 800 | サービス | 主活動 | 200 |

1. 製造・調達・技術開発・サービスは、それぞれ主活動ですか、支援活動ですか
2. 2 つの事業のマージンはいくらですか
3. 業務用厨房機器の売上高が 900 に変わりました。この表の 1 行目だけを直すと、何が困りますか。この表で、同じ値が何度も出てくる列はどれですか
4. 家庭用調理家電は、市場全体に向けて、調理の技術で特徴を出しています。献立サービスは、共働きの家庭だけに向けて、手間を減らすという特徴を出しています。競争の基本戦略のどれですか
5. **図を描く**: 上の表を、同じ値を何度も書かないように表に分け、ER 図に描いてください。マージンの列は、作りません

## 9.3 価値連鎖と正規化の考え方

### 価値連鎖

ポーターの **価値連鎖** は、企業の活動を 9 つに分け、どの活動が価値（顧客が払ってもよい額）を生み、どの活動に費用がかかっているかを見る枠組みです。

| 区分 | 活動 |
| :--- | :--- |
| 主活動（製品が顧客に届くまでの流れ） | 購買物流、製造、出荷物流、販売・マーケティング、サービス |
| 支援活動（主活動を支える） | 全般管理、人事・労務管理、技術開発、調達 |

「調達」（部品や設備を買う仕組み）は支援活動で、「購買物流」（買った部品を受け入れ、保管する）は主活動です。名前が似ていても、区分が違います。

売上高から、すべての活動の費用を引いた額が **マージン** です。マージンは、売上高と費用が決まれば、計算で求まります。

### 競争の基本戦略

ポーターの **競争の基本戦略** は、戦略の対象（市場全体か、特定の市場か）と、優位の源泉（低いコストか、特徴か）の 2 軸で分けます。

| | 低いコスト | 特徴（差別化） |
| :--- | :--- | :--- |
| 市場全体 | コストリーダーシップ | 差別化 |
| 特定の市場 | コスト集中 | 差別化集中 |

コスト集中と差別化集中をまとめて「集中」と呼び、3 つの基本戦略ということもあります。どれにも徹しきれない状態は、「中途半端（スタック・イン・ザ・ミドル）」と呼ばれ、避けるべきとされます。

市場に最初に入った企業が得る **先発優位**（顧客の囲い込み、経験の蓄積）と、後から入った企業が得る **後発優位**（先発の失敗に学ぶ、開発の費用を抑える）は、この章ではモデルにしません。

### 正規化

予想の問い 3 の表には、同じ値が何度も出てきます。業務用厨房機器の売上高 800 は 2 回、「製造」が主活動であることも 2 回書かれています。そのため、売上高を 1 行だけ直すと、同じ事業に 2 つの売上高がある、食い違った表になります（**更新の異常**）。

**正規化** は、こうした食い違いが起きないように、表を分ける規則です。手がかりは、「ある列の値が決まると、別の列の値が 1 つに決まる」関係（**関数従属**）です。

| 正規形 | 規則 | 予想の表では |
| :--- | :--- | :--- |
| 第 1 正規形 | 1 つのます目に 1 つの値。繰り返しの列を持たない | 満たしている（活動ごとに 1 行） |
| 第 2 正規形 | 主キーの **一部** だけで決まる列を持たない | 主キーは（事業の名前, 活動の名前）。事業の売上高は事業の名前だけで、活動の区分は活動の名前だけで決まるので、満たさない |
| 第 3 正規形 | 主キーでない列で決まる列を持たない | 第 2 正規形にしてから確かめる |

第 2 正規形にするには、事業の名前だけで決まる列を事業の表に、活動の名前だけで決まる列を活動の表に移します。残った表は、（事業, 活動）の組で決まる費用だけを持ちます。

**導出属性** は、ほかの値から計算で求まる値です。マージンを表の列にすると、費用を直したのにマージンを直し忘れる、という食い違いが起きます。導出属性は表に持たず、必要なときに問い合わせで求めます。

## 9.4 ドメインモデル

### Red: 活動とマージンのテストを書く

`practice/chapter09/` を作り、`practice/chapter09/test_value_chain.py` に次の内容を書きます。

<!-- replay: set practice/chapter09/test_value_chain.py -->
```python
import pytest

from practice.chapter09.value_chain import Activity, ActivityKind, margin


def test_主活動は5つで支援活動は4つ() -> None:
    kinds = [activity.kind for activity in Activity]
    assert kinds.count(ActivityKind.PRIMARY) == 5
    assert kinds.count(ActivityKind.SUPPORT) == 4


def test_製造は主活動で調達は支援活動() -> None:
    assert Activity.OPERATIONS.kind is ActivityKind.PRIMARY
    assert Activity.PROCUREMENT.kind is ActivityKind.SUPPORT


def test_マージンは売上高から活動の費用の合計を引いた額() -> None:
    costs = {Activity.OPERATIONS: 500, Activity.TECHNOLOGY: 200}
    assert margin(sales=1000, costs=costs) == 300


def test_費用が売上高を超えるとマージンは負になる() -> None:
    assert margin(sales=100, costs={Activity.OPERATIONS: 150}) == -50


def test_活動の費用は0以上() -> None:
    assert margin(sales=100, costs={Activity.SERVICE: 0}) == 100
    with pytest.raises(ValueError, match="活動の費用は 0 以上"):
        margin(sales=100, costs={Activity.SERVICE: -1})
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter09.value_chain'
```

### Green: 活動の区分を導く

`practice/chapter09/value_chain.py` を作ります。

<!-- replay: set practice/chapter09/value_chain.py -->
```python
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
```

<!-- replay: run -->
```text
5 passed
```

- 活動の区分は、`Activity` の値に書かず、`kind` という **プロパティ**（第 1 章の導出属性）で導きます。区分は活動の名前で 1 つに決まるので、ドメインモデルでも、区分を活動ごとに 2 回書かないようにします
- `PRIMARY_ACTIVITIES` は、主活動の 5 つの集合です。`frozenset` は、作った後で変えられない集合です。`kind` は、自分がこの集合に入っていれば主活動、そうでなければ支援活動を返します
- `PRIMARY_ACTIVITIES` は `Activity` の後で定義しています。`kind` の中身は、呼ばれたときに実行されるので、定義の順は問題になりません
- `margin` の費用は `Mapping[Activity, int]`（活動ごとの費用）です。同じ活動の費用を 2 回書けない形にしています

## 9.5 データモデル

### 更新の異常を確かめる

正規化の前の表（`SHEET_SCHEMA`）で、予想の問い 3 を確かめます。`lib/chapter09/value_chain.py` の `SHEET_SCHEMA` を使います。

```python
import sqlite3

from lib.chapter09.value_chain import SHEET_SCHEMA

connection = sqlite3.connect(":memory:")
connection.executescript(SHEET_SCHEMA)
connection.executemany(
    "INSERT INTO activity_cost_sheet VALUES (?, ?, ?, ?, ?)",
    [
        ("業務用厨房機器", 800, "製造", "主活動", 300),
        ("業務用厨房機器", 800, "サービス", "主活動", 200),
    ],
)
connection.execute(
    "UPDATE activity_cost_sheet SET business_sales = 900"
    " WHERE activity_name = '製造'"
)
sql = "SELECT DISTINCT business_sales FROM activity_cost_sheet ORDER BY 1"
print(connection.execute(sql).fetchall())
```

```text
[(800,), (900,)]
```

- `UPDATE … SET 列 = 値 WHERE 条件` は、条件に合う行の列を書き換えます。ここでは「製造」の行だけを直しました
- `SELECT DISTINCT` は、重なりを除いて取り出します。`ORDER BY 1` は、1 つ目の列の順に並べます
- 1 つの事業に、売上高が 2 つ（800 と 900）ある表になりました。表の形が、この食い違いを許しています

### Red: 正規化した表のテストを書く

正規化した 3 つの表（事業・活動・活動の費用）のテストです。`import` の行を書き換えて、テストを足します。

<!-- replay: imports practice/chapter09/test_value_chain.py -->
```python
import sqlite3

import pytest

from practice.chapter09.value_chain import (
    Activity,
    ActivityKind,
    add_business,
    business_margins,
    connect_value_chain,
    margin,
)
```

<!-- replay: add practice/chapter09/test_value_chain.py -->
```python
def test_活動の表には9つの活動が入っている() -> None:
    connection = connect_value_chain()
    rows = connection.execute("SELECT kind, COUNT(*) FROM activity GROUP BY kind")
    assert dict(rows.fetchall()) == {"主活動": 5, "支援活動": 4}


def test_事業ごとのマージンをSQLで求める() -> None:
    connection = connect_value_chain()
    add_business(connection, "家庭用調理家電", 1000, {Activity.OPERATIONS: 600})
    add_business(
        connection,
        "業務用厨房機器",
        800,
        {Activity.OPERATIONS: 300, Activity.SERVICE: 200},
    )
    assert business_margins(connection) == {
        "家庭用調理家電": 400,
        "業務用厨房機器": 300,
    }


def test_費用のない事業のマージンは売上高() -> None:
    connection = connect_value_chain()
    add_business(connection, "献立サービス", 500, {})
    assert business_margins(connection) == {"献立サービス": 500}


def test_負の売上高は登録できない() -> None:
    connection = connect_value_chain()
    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        add_business(connection, "献立サービス", -1, {})


def test_同じ事業の同じ活動の費用は2行にできない() -> None:
    connection = connect_value_chain()
    add_business(connection, "献立サービス", 500, {Activity.SERVICE: 100})
    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE"):
        connection.execute("INSERT INTO activity_cost VALUES (1, 5, 50)")
```

最後のテストの `(1, 5, 50)` は、事業の番号 1（献立サービス）、活動の番号 5（サービス。9 つの活動を定義の順に 1〜9 で入れるので 5 番目）です。

<!-- replay: run -->
```text
ImportError: cannot import name 'add_business'
```

### Green: スキーマとマージンの問い合わせ

`import` の行を書き換えて、末尾に足します。

<!-- replay: imports practice/chapter09/value_chain.py -->
```python
import sqlite3
from collections.abc import Mapping
from enum import Enum
```

<!-- replay: add practice/chapter09/value_chain.py -->
```python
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
```

<!-- replay: run -->
```text
10 passed
```

- `business` の表は事業の名前と売上高を、`activity` の表は活動の名前と区分を、1 回ずつだけ持ちます。売上高を直すときは、`business` の 1 行だけを直せば済みます
- `activity_cost` の表は、（事業, 活動）の組を主キーにし、その組で決まる費用だけを持ちます。これで第 2 正規形になり、主キーでない列で決まる列もないので、第 3 正規形でもあります
- マージンの列は、どの表にもありません
- `connect_value_chain` は、9 つの活動を `Activity` の定義の順に入れます。区分の値は、ドメインモデルの `activity.kind` から作ります
- `add_business` の `cursor.lastrowid` は、直前に入れた行に SQLite が付けた番号（事業の番号）です

`MARGIN_QUERY` を読みます。

- `LEFT JOIN` は、つなぐ相手の行がなくても、左の表（事業）の行を残します。第 8 章の `JOIN` だと、費用が 1 つもない事業（献立サービス）が結果から消えます
- `GROUP BY business.id` は、事業ごとに行をまとめます。`SUM(activity_cost.cost)` は、まとめた行ごとの費用の合計になります
- 費用のない事業では `SUM` が `NULL` になるので、`COALESCE(…, 0)` で 0 にしてから、売上高から引きます
- `dict(...)` は、（名前, マージン）の組の並びを、辞書にします

### 競争の基本戦略

競争の基本戦略は、第 5・8 章と同じ形の 2 軸の分類です。完成形 `lib/chapter09/strategy.py` を読んでください。テスト（`test/chapter09/test_strategy.py`）は、4 つのセルを 1 つずつ確かめます。

```python
class GenericStrategy(Enum):
    """競争の基本戦略"""

    COST_LEADERSHIP = "コストリーダーシップ"
    DIFFERENTIATION = "差別化"
    COST_FOCUS = "コスト集中"
    DIFFERENTIATION_FOCUS = "差別化集中"


def classify_generic_strategy(broad_target: bool, low_cost: bool) -> GenericStrategy:
    """戦略の対象（市場全体か特定の市場か）と、優位の源泉（低いコストか特徴か）で決める。"""
    match (broad_target, low_cost):
        case (True, True):
            return GenericStrategy.COST_LEADERSHIP
        case (True, False):
            return GenericStrategy.DIFFERENTIATION
        case (False, True):
            return GenericStrategy.COST_FOCUS
        case _:
            return GenericStrategy.DIFFERENTIATION_FOCUS
```

### Refactor: 完成した実装

完成形 `lib/chapter09/value_chain.py`・`lib/chapter09/strategy.py` と見比べてください。章全体のテストは、競争の基本戦略の 4 件を含めて、次のとおりです。

```bash
uv run pytest test/chapter09
```

```text
14 passed
```

### 予想の答え合わせ

数値の問いを確かめます。次の内容を `practice/chapter09/answer.py` に保存して、`uv run python -m practice.chapter09.answer` で実行します。

```python
from lib.chapter09.strategy import classify_generic_strategy
from lib.chapter09.value_chain import (
    Activity,
    add_business,
    business_margins,
    connect_value_chain,
)

for activity in [
    Activity.OPERATIONS,
    Activity.PROCUREMENT,
    Activity.TECHNOLOGY,
    Activity.SERVICE,
]:
    print(activity.value, activity.kind.value)
connection = connect_value_chain()
add_business(connection, "家庭用調理家電", 1000, {Activity.OPERATIONS: 600})
add_business(
    connection,
    "業務用厨房機器",
    800,
    {Activity.OPERATIONS: 300, Activity.SERVICE: 200},
)
print(business_margins(connection))
print(classify_generic_strategy(broad_target=True, low_cost=False).value)
print(classify_generic_strategy(broad_target=False, low_cost=False).value)
```

```text
製造 主活動
調達 支援活動
技術開発 支援活動
サービス 主活動
{'家庭用調理家電': 400, '業務用厨房機器': 300}
差別化
差別化集中
```

- 1 つ目の問い: 調達と技術開発は、主活動を支える支援活動です
- 2 つ目の問い: 1000 − 600 = 400、800 − 300 − 200 = 300 です
- 4 つ目の問い: 家庭用調理家電は差別化、献立サービスは差別化集中です

ER 図は、2 つのスキーマから **生成した** ものです。まず、正規化の前の表です。

<!-- diagram: ch09-sheet -->
```plantuml
@startuml
title 正規化の前（第 9 章）
hide circle
entity "activity_cost_sheet「活動の費用の表（正規化の前）」" as activity_cost_sheet {
  --
  * business_name : TEXT
  * business_sales : INTEGER
  * activity_name : TEXT
  * activity_kind : TEXT
  * cost : INTEGER
}
@enduml
```

主キーがありません。どの列の組で行が決まるのかが、表の定義に書かれていません。次に、正規化した後の表です。手で描いた図と見比べてください。

<!-- diagram: ch09-value-chain -->
```plantuml
@startuml
title 正規化の後（第 9 章）
hide circle
entity "business「事業」" as business {
  * id : INTEGER <<PK>>
  --
  * name : TEXT
  * sales : INTEGER
}
entity "activity「価値連鎖の活動」" as activity {
  * id : INTEGER <<PK>>
  --
  * name : TEXT
  * kind : TEXT
}
entity "activity_cost「活動の費用」" as activity_cost {
  * business_id : INTEGER <<PK>> <<FK>>
  * activity_id : INTEGER <<PK>> <<FK>>
  --
  * cost : INTEGER
}
business ||--o{ activity_cost : business_id
activity ||--o{ activity_cost : activity_id
@enduml
```

見比べる観点です。

- **表の数**: 1 つの表が、事業・活動・活動の費用の 3 つに分かれました。事業の売上高と活動の区分は、それぞれ 1 か所にしかありません
- **主キー**: 活動の費用の表は、（事業, 活動）の組が主キーで、どちらも外部キーです。第 7 章の市場シェアの表と同じ形です
- **マージンがない**: マージンは導出属性なので、どの表の列にもありません。問い合わせ（`MARGIN_QUERY`）で求めます
- **値の制約**: 売上高と費用の `CHECK`（0 以上）は、図には出ません。スキーマで確かめます

## 9.6 規則で言うと

1. **ある列が、主キーの一部や、主キーでない列だけで決まるなら、表を分ける。** 1 つの事実は、1 か所にだけ書く
2. **導出属性は、表に持たず、問い合わせで求める。** 元の値を直せば、導いた値も必ず合う
3. **つなぐ相手がない行も残したいときは、`LEFT JOIN` にする。** 集約の `NULL` は `COALESCE` で 0 にする

| 混同しやすい点 | モデルの違い |
| :--- | :--- |
| 調達と購買物流 | 調達は「買う仕組み」で支援活動、購買物流は「買った物を受け入れる流れ」で主活動。`Activity.kind` の違い |
| 差別化と差別化集中 | 優位の源泉はどちらも特徴。戦略の対象（`broad_target`）が、市場全体か特定の市場かが違う |
| 第 2 正規形と第 3 正規形 | 第 2 は主キーの **一部** で決まる列を、第 3 は主キーでない列で決まる列を、別の表に移す |
| `JOIN` と `LEFT JOIN` | `JOIN` はつなぐ相手がある行だけを残し、`LEFT JOIN` は左の表の行をすべて残す |

**このモデルが成り立たない場面**: 価値連鎖の費用を、9 つの活動にきれいに分けられるとは限りません。工場の電気代を、製造と技術開発でどう分けるかは、配分の決まりを別に決める必要があります。また、正規化した表は、問い合わせのたびに `JOIN` と集約をするので、データがとても多いと遅くなることがあります。その場合、あえて導出属性を表に持つこと（非正規化）もありますが、そのときは、元の値と食い違わない仕組みが要ります。

## 9.7 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、`VALUE_CHAIN_SCHEMA` を書いてください |
| 生成 | 事業ごとに、主活動と支援活動の費用の合計を求める関数 `cost_by_kind(connection, business_name: str) -> dict[str, int]` を、テストから書いてください |
| 交互 | 第 1 章の付加価値（売上高 − 外部から買った額）と、この章のマージン（売上高 − 活動の費用）は、どちらも導出属性です。2 つの「引く額」は、何が違いますか |
| 図 | 予想の表に「事業の担当部門の名前」と「担当部門の部門長の名前」の列があったとします。部門長は部門で決まります。第 3 正規形にした ER 図を描いてください |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 3 つの表、2 つの外部キー、組の主キー、売上高と費用の `CHECK` があるかを確かめてください。

    **生成**: 3 つの表を `JOIN` でつなぎ、活動の区分で `GROUP BY` します。

    ```python
    def cost_by_kind(connection: sqlite3.Connection, business_name: str) -> dict[str, int]:
        sql = """
        SELECT activity.kind, SUM(activity_cost.cost)
        FROM business
        JOIN activity_cost ON activity_cost.business_id = business.id
        JOIN activity ON activity.id = activity_cost.activity_id
        WHERE business.name = ?
        GROUP BY activity.kind
        """
        return dict(connection.execute(sql, (business_name,)).fetchall())


    def test_主活動と支援活動の費用を分けて合計する() -> None:
        connection = connect_value_chain()
        costs = {Activity.OPERATIONS: 300, Activity.SERVICE: 200, Activity.TECHNOLOGY: 100}
        add_business(connection, "業務用厨房機器", 800, costs)
        assert cost_by_kind(connection, "業務用厨房機器") == {"主活動": 500, "支援活動": 100}
    ```

    **交互**: 付加価値は、外部から買った額（材料・部品など）だけを引き、自社の人件費などは引きません。マージンは、自社のすべての活動の費用を引きます。そのため、同じ売上高でも、付加価値はマージンより大きくなります。

    **図**: 部門長の名前は、主キーでない「部門」で決まるので、第 3 正規形にするには、部門の表に移します。事業は、部門を外部キーで指します。

    <!-- diagram: manual -->
    ```plantuml
    @startuml
    hide circle
    entity "department「部門」" as department {
      * id : INTEGER <<PK>>
      --
      * name : TEXT
      * head_name : TEXT
    }
    entity "business「事業」" as business {
      * id : INTEGER <<PK>>
      --
      * name : TEXT
      * sales : INTEGER
      * department_id : INTEGER <<FK>>
    }
    department ||--o{ business : department_id
    @enduml
    ```

## 9.8 振り返り

- 予想の ER 図で、マージンを事業の表の列にしませんでしたか。費用を直したとき、その列はどうなるでしょうか
- 第 2 正規形にする手順を、「主キーの一部で決まる列を探す」から、言葉で説明できますか

## 9.9 まとめ

- 繰り返しのある表で、更新の異常が起きることを確かめ、関数従属を手がかりに第 3 正規形まで分けた
- マージンを導出属性として表に持たず、`LEFT JOIN` と `GROUP BY` の問い合わせで求めた
- 価値連鎖の活動の区分を、ドメインモデルでもプロパティで導き、競争の基本戦略を 2 軸で分けた

第 10 章では、2 つのものの間の多対多の関係を、関連クラスと中間の表で表し、製品アーキテクチャと国際化の戦略を扱います。第 2 部の到達チェックもあります。

---
type: Article
title: "第 11 章: 自己参照の関連と木構造（組織の設計原則と組織形態）"
description: "組織単位が上の組織単位を指す自己参照の関連で、組織図を木として表す。統制範囲と命令一元化を検査し、表では WITH RECURSIVE で木をたどる。組織図はオブジェクト図として生成する。"
tags: [article,business-management-theory-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-05T00:00:00Z }
---

# 第 11 章: 自己参照の関連と木構造（組織の設計原則と組織形態）

## 11.1 この章の地図

第 3 部では、企業の中、つまり **組織** に進みます。最初の題材は組織図です。

組織図では、社長の下に事業部があり、事業部の下に部があります。どの箱も「組織単位」で、上の組織単位を 1 つ指します。同じ種類のものが、同じ種類のものを指す関連を **自己参照の関連** といい、たどると **木構造** になります。この章では、組織単位の木をドメインモデル（入れ子の `dataclass`）とデータモデル（自分の表を指す外部キー）の両方で作り、組織の設計原則をプログラムで検査します。

| 項目 | 内容 |
| :--- | :--- |
| 企業経営理論の題材 | 組織の成立の 3 要素、組織均衡、組織は戦略に従う、組織の設計原則（統制範囲・命令一元化など）、組織形態（機能別・事業部制・カンパニー制・マトリクス）、ライン・アンド・スタッフ |
| 新しく使う Python | 再帰の関数（自分を呼ぶメソッド）、SQL の `WITH RECURSIVE` |
| 新しく使うモデリング | 自己参照の関連、木構造、オブジェクト図で描く組織図 |
| 完成形 | `UnitKind`・`OrgUnit`・`violates_unity_of_command`・`in_equilibrium`、`ORG_SCHEMA`・`connect_organization`・`load_organization_sample`・`subtree`・`headcount`・`load_tree`。そのテスト |
| ファイル | 実装: `lib/chapter11/organization.py`・`lib/chapter11/org_table.py`／テスト: `test/chapter11/`（自分で書くときは `practice/chapter11/`）／データ: `data/org_unit.csv`・`data/employee.csv` |
| 前提 | 第 6 章（集約）、第 7 章（表・外部キー・CSV の読み込み） |

### 用語とコードの対応

| 企業経営理論の言葉 | 意味 | コードの名前 |
| :--- | :--- | :--- |
| 組織単位 | 組織図の 1 つの箱（社長・事業部・部など） | `OrgUnit`、`org_unit` テーブル |
| ライン・スタッフ | 業務を直接に担う単位と、ラインを専門の知識で支える単位 | `UnitKind` |
| 統制範囲 | 1 人の上司が直接に管理する部下（下の単位）の数 | `span_of_control` |
| 命令一元化 | 部下は 1 人の上司からだけ命令を受ける | `violates_unity_of_command` |
| 組織均衡 | 組織が与える誘因が、メンバーの貢献以上である状態 | `in_equilibrium` |

## 11.2 予想する

架空商事の組織は、次のとおりです（共通データ `data/org_unit.csv`）。

| 組織単位 | 種類 | 上の組織単位 |
| :--- | :--- | :--- |
| 社長 | ライン | なし |
| 経営企画室 | スタッフ | 社長 |
| 調理家電事業部・厨房機器事業部 | ライン | 社長 |
| 調理家電開発部・調理家電製造部・調理家電営業部 | ライン | 調理家電事業部 |
| 厨房機器開発部・厨房機器製造部・厨房機器営業部 | ライン | 厨房機器事業部 |

1. 社長の統制範囲（直属の組織単位の数）、組織単位の数、階層の数（社長を 1 段目として、最も深い段）はいくつですか
2. 新製品の開発で、開発部の A さんが、開発部長と、事業部をまたぐ製品の責任者の両方から指示を受けることになりました。どの設計原則に反しますか。このように 2 つの上司を持たせる組織形態の名前は何ですか
3. **図を描く**: 組織単位のクラス図を描いてください。組織単位は、下の組織単位をいくつか持ちます。線は、どのクラスからどのクラスへ引かれますか
4. **図を描く**: 調理家電事業部と、その下の 3 つの部を、オブジェクト図（具体的な組織単位の箱と、それを結ぶ線）で描いてください

クラス図の枠の例です。

<!-- diagram: manual -->
```plantuml
@startuml
hide empty members
class "OrgUnit「組織単位」" as OrgUnit {
  + name: str
}
class "?" as Target
OrgUnit --> "?" Target : ?
@enduml
```

## 11.3 組織の考え方

### 組織の成立と均衡

バーナードは、組織が成り立つ 3 つの要素として、**共通目的**・**協働意思**（貢献しようとする意欲）・**コミュニケーション** を挙げました。そして、組織が続くには、組織がメンバーに与える **誘因**（給与・やりがいなど）が、メンバーの **貢献**（働き）以上でなければならない、としました。これが **組織均衡** です。この章では、誘因と貢献を数で表し、比べるだけの関数にします。

チャンドラーは、事業が多角化すると事業部制が生まれた歴史から「**組織は戦略に従う**」と述べました。一方で、アンゾフは、今の組織が戦略の選び方を制約するという意味で「**戦略は組織に従う**」と述べました。組織は、戦略を実行する器であり、戦略を生む土台でもあります。

### 組織の設計原則

組織を設計するときの、よく知られた原則です。

| 原則 | 意味 |
| :--- | :--- |
| 専門化 | 仕事を分け、同じ種類の仕事をまとめる |
| 権限と責任の一致 | 与える権限と、負う責任の大きさを合わせる |
| 統制範囲 | 1 人の上司が直接に管理できる部下の数には限りがある |
| 命令一元化 | 部下は 1 人の上司からだけ命令を受ける |
| 例外の原則 | 決まった仕事は部下に任せ、上司は例外の判断に集中する |

統制範囲と命令一元化は、組織図の形から機械的に調べられます。統制範囲は「直属の下の単位の数」、命令一元化は「上司の数が 1 以下」です。この章では、この 2 つを実装します。統制範囲の上限は、仕事の性質で変わるので、引数で渡します。

### 組織形態

| 組織形態 | 分け方 | 組織図の形 |
| :--- | :--- | :--- |
| 機能別組織 | 開発・製造・営業などの機能で分ける | 社長の下に機能の部が並ぶ木 |
| 事業部制組織 | 製品や地域で事業部に分け、事業部ごとに機能を持たせる | 社長の下に事業部、事業部の下に機能の部が並ぶ木 |
| カンパニー制 | 事業部に、より大きな権限（投資の判断など）を持たせ、独立した会社のように扱う | 事業部制と同じ木。違いは権限の大きさ |
| マトリクス組織 | 機能と事業（製品）の 2 つの軸で分ける | 木にならない。1 人が 2 つの上司を持つ |

機能別組織と事業部制組織は、どちらも木です。違いは、木の 2 段目が機能か事業か、です。カンパニー制は、木の形ではなく、権限の大きさが違います。マトリクス組織だけは、1 人が 2 つの上司を持つので、木になりません。命令一元化の原則に反する形を、わざと選んだ組織形態です。

**ライン** は、製造や営業のように、業務を直接に担う単位です。**スタッフ** は、経営企画や人事のように、専門の知識でラインを支える単位です。ラインの木に、スタッフを足した形を、**ライン・アンド・スタッフ組織** といいます。

### 自己参照の関連と木

組織単位は、下の組織単位をいくつか持ちます。下の組織単位も、同じ `OrgUnit` です。クラスが自分自身を指す関連が、**自己参照の関連** です。

自己参照の関連をたどると、**木構造** になります。木の性質は、**再帰** で求めるのが自然です。たとえば、組織単位の数は「自分の 1 つ」と「下の組織単位それぞれの、組織単位の数」の合計です。下の組織単位の数を、同じメソッドで求めます。

## 11.4 ドメインモデル

### Red: 組織単位の木のテストを書く

`practice/chapter11/` を作り、`practice/chapter11/test_organization.py` に次の内容を書きます。

<!-- replay: set practice/chapter11/test_organization.py -->
```python
import dataclasses

import pytest

from practice.chapter11.organization import (
    OrgUnit,
    UnitKind,
    in_equilibrium,
    violates_unity_of_command,
)

KITCHEN = OrgUnit(
    "厨房機器事業部",
    children=(OrgUnit("開発部"), OrgUnit("製造部"), OrgUnit("営業部")),
)


COMPANY = OrgUnit(
    "社長",
    children=(
        OrgUnit("経営企画室", UnitKind.STAFF),
        OrgUnit("調理家電事業部"),
        KITCHEN,
    ),
)


def test_統制範囲は直属の組織単位の数() -> None:
    assert COMPANY.span_of_control() == 3
    assert KITCHEN.span_of_control() == 3
    assert OrgUnit("開発部").span_of_control() == 0


def test_組織単位の数は木のすべての単位を数える() -> None:
    assert COMPANY.count() == 7


def test_階層の数は最も深い枝で決まる() -> None:
    assert COMPANY.depth() == 3
    assert OrgUnit("社長").depth() == 1


def test_スタッフの組織単位を数える() -> None:
    assert COMPANY.staff_names() == ["経営企画室"]


def test_統制範囲が上限を超える組織単位を上から順に返す() -> None:
    assert COMPANY.wide_spans(limit=2) == ["社長", "厨房機器事業部"]
    assert COMPANY.wide_spans(limit=3) == []


def test_組織単位は作った後で変えられない() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        COMPANY.name = "会長"  # type: ignore[misc]


def test_上司が2人いる人は命令一元化に反する() -> None:
    reports = {"A": ["開発部長"], "B": ["開発部長", "製品の責任者"], "C": []}
    assert violates_unity_of_command(reports) == ["B"]


def test_誘因が貢献以上なら組織均衡が成り立つ() -> None:
    assert in_equilibrium(inducements=100, contributions=80)
    assert in_equilibrium(inducements=100, contributions=100)
    assert not in_equilibrium(inducements=79, contributions=80)
```

- `KITCHEN` と `COMPANY` は、テストのための小さな組織です。`COMPANY` の中に `KITCHEN` を入れて、3 段の木にしています
- 命令一元化のテストは、木ではなく「人 → 上司の一覧」の `dict` を渡します。木では、上司が 2 人いる形を表せないからです

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter11.organization'
```

### Green: 組織単位を入れ子の dataclass にする

`practice/chapter11/organization.py` を作ります。

<!-- replay: set practice/chapter11/organization.py -->
```python
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import Enum


class UnitKind(Enum):
    """組織単位の種類"""

    LINE = "ライン"
    STAFF = "スタッフ"


@dataclass(frozen=True)
class OrgUnit:
    """組織単位"""

    name: str
    kind: UnitKind = UnitKind.LINE
    children: tuple["OrgUnit", ...] = ()

    def span_of_control(self) -> int:
        return len(self.children)

    def count(self) -> int:
        return 1 + sum(child.count() for child in self.children)

    def depth(self) -> int:
        return 1 + max((child.depth() for child in self.children), default=0)

    def staff_names(self) -> list[str]:
        own = [self.name] if self.kind is UnitKind.STAFF else []
        return own + [n for child in self.children for n in child.staff_names()]

    def wide_spans(self, limit: int) -> list[str]:
        own = [self.name] if self.span_of_control() > limit else []
        return own + [n for child in self.children for n in child.wide_spans(limit)]


def violates_unity_of_command(reports: Mapping[str, Sequence[str]]) -> list[str]:
    """上司（命令を出す人）が 2 人以上いる人を、名前の順に返す。"""
    return sorted(member for member, bosses in reports.items() if len(bosses) >= 2)


def in_equilibrium(inducements: float, contributions: float) -> bool:
    """組織均衡: 組織が与える誘因が、メンバーの貢献以上なら成り立つ。"""
    return inducements >= contributions
```

<!-- replay: run -->
```text
8 passed
```

- `children: tuple["OrgUnit", ...]` が、自己参照の関連です。クラスの定義の途中では `OrgUnit` という名前がまだないので、型を文字列で書きます
- `children` を `tuple` にし、`frozen=True` にしました。木の途中の単位を、あとから書き換えられないようにするためです。組織の変更は、新しい木を作って表します
- `count` と `depth` は、自分を呼ぶ **再帰** です。下の単位がない（葉の）とき、`sum` は 0、`max` は `default=0` になり、再帰が止まります
- `staff_names` と `wide_spans` は、自分を先に、次に下の単位を順に調べます。上から順の一覧になります

## 11.5 データモデル

### Red: 自分の表を指す外部キーのテストを書く

表では、組織単位の行が、上の組織単位の行を `parent_id` で指します。下の単位の一覧ではなく、上の単位を 1 つ指すのは、表の 1 つのセルには 1 つの値しか入れないからです（第 9 章の第 1 正規形）。

`practice/chapter11/test_org_table.py` に次の内容を書きます。

<!-- replay: set practice/chapter11/test_org_table.py -->
```python
import sqlite3

import pytest

from practice.chapter11.org_table import (
    connect_organization,
    headcount,
    load_organization_sample,
    load_tree,
    subtree,
)


def test_組織単位の木を上から順にたどる() -> None:
    connection = connect_organization()
    load_organization_sample(connection)
    assert subtree(connection, "厨房機器事業部") == [
        ("厨房機器事業部", 1),
        ("厨房機器開発部", 2),
        ("厨房機器製造部", 2),
        ("厨房機器営業部", 2),
    ]


def test_組織単位より下のすべての社員を数える() -> None:
    connection = connect_organization()
    load_organization_sample(connection)
    assert headcount(connection, "社長") == 15
    assert headcount(connection, "調理家電事業部") == 8
    assert headcount(connection, "経営企画室") == 1


def test_表からドメインモデルの木を組み立てる() -> None:
    connection = connect_organization()
    load_organization_sample(connection)
    tree = load_tree(connection, "社長")
    assert tree.count() == 10
    assert tree.depth() == 3
    assert tree.staff_names() == ["経営企画室"]


def test_ない組織単位は組み立てられない() -> None:
    connection = connect_organization()
    with pytest.raises(LookupError, match="組織単位 営業本部 はない"):
        load_tree(connection, "営業本部")


def test_ない上位の組織単位は指せない() -> None:
    connection = connect_organization()
    with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY"):
        connection.execute("INSERT INTO org_unit VALUES (1, '開発部', 'ライン', 99)")


def test_組織単位の種類はラインかスタッフ() -> None:
    connection = connect_organization()
    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        connection.execute("INSERT INTO org_unit VALUES (1, '社長', '役員', NULL)")
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter11.org_table'
```

### Green: WITH RECURSIVE で木をたどる

`practice/chapter11/org_table.py` を作ります。CSV の読み込みは、第 7 章の `load_csv` を使います。

<!-- replay: set practice/chapter11/org_table.py -->
```python
import sqlite3

from lib.chapter07.industry import DATA_DIR, load_csv
from practice.chapter11.organization import OrgUnit, UnitKind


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
```

<!-- replay: run -->
```text
14 passed
```

スキーマを読みます。

- `parent_id INTEGER REFERENCES org_unit (id)` が、自分の表を指す外部キーです。社長の行には上がないので、`NOT NULL` を付けません。CSV の空の値は、第 7 章の `load_csv` が `NULL` にします
- `employee` は、所属する組織単位を `org_unit_id` で指します。社員はどこかに属するので `NOT NULL` です

`SUBTREE_QUERY` を読みます。`WITH RECURSIVE` は、自分を使って行を足していく問い合わせです。

1. `UNION ALL` の前が出発点です。名前で選んだ組織単位を、段 1 として `subtree` に入れます
2. `UNION ALL` の後が、くり返す部分です。`subtree` にある行を上に持つ組織単位（`child.parent_id = subtree.id`）を、段を 1 つ増やして足します
3. 足す行がなくなると止まります

ドメインモデルの `count` の再帰が「下へ呼ぶ」のに対して、`WITH RECURSIVE` は「見つけた行から、下の行を足す」をくり返します。同じ木を、2 つのやり方でたどっています。

- `subtree` は、段の順、同じ段の中は `id` の順に並べます。名前の順にすると、日本語の文字の番号の順になり、組織図の順になりません
- `headcount` は、`subtree` に属する社員を、`JOIN` で数えます。事業部の下のすべての部の社員が入ります
- `load_tree` は、表から `OrgUnit` の木を組み立てます。下の組織単位の名前を集め、それぞれを `load_tree` で組み立てる再帰です。ない名前なら `LookupError` にします

### Refactor: 完成した実装

完成形 `lib/chapter11/` と見比べてください。章全体のテストは、次のとおりです。

```bash
uv run pytest test/chapter11
```

```text
14 passed
```

### 予想の答え合わせ

数値の問いを確かめます。次の内容を `practice/chapter11/answer.py` に保存して、`uv run python -m practice.chapter11.answer` で実行します。

```python
from lib.chapter11.org_table import (
    connect_organization,
    load_organization_sample,
    load_tree,
)
from lib.chapter11.organization import violates_unity_of_command

connection = connect_organization()
load_organization_sample(connection)
company = load_tree(connection, "社長")
print(company.span_of_control(), company.count(), company.depth())
print(violates_unity_of_command({"A": ["開発部長", "製品の責任者"]}))
```

```text
3 10 3
['A']
```

- 1 つ目の問い: 社長の下は、経営企画室と 2 つの事業部で 3 です。組織単位は 10、階層は 3 段です
- 2 つ目の問い: 上司が 2 人いるので、命令一元化に反します。機能（開発部長）と製品（製品の責任者）の 2 つの軸を持つ形は、マトリクス組織です。2 つの上司の指示がぶつかったときの決め方を、別に用意する必要があります

クラス図は、実装から **生成した** ものです。手で描いた図と見比べてください。

<!-- diagram: ch11-org-unit -->
```plantuml
@startuml
title 組織単位（第 11 章）
hide empty members
class "OrgUnit「組織単位」" as OrgUnit {
  + name: str
  + span_of_control(): int
  + count(): int
  + depth(): int
  + staff_names(): list[str]
  + wide_spans(limit: int): list[str]
}
enum "UnitKind「組織単位の種類」" as UnitKind {
  LINE「ライン」
  STAFF「スタッフ」
}
OrgUnit --> "1" UnitKind : kind
OrgUnit --> "*" OrgUnit : children
@enduml
```

- **自己参照**: `OrgUnit` から `OrgUnit` へ、`children` の線が戻ってきます。多重度は `*` です
- **導出**: `span_of_control` などは、属性ではなく操作です。木から求めるので、値を持ちません

組織図は、共通データの表から `load_tree` で組み立てた木を、**オブジェクト図** として生成したものです。

<!-- diagram: ch11-org-objects -->
```plantuml
@startuml
title 調理家電事業部の組織図（第 11 章）
object ":OrgUnit「組織単位」" as o1 {
  name = '調理家電事業部'
  kind = LINE「ライン」
}
object ":OrgUnit「組織単位」" as o2 {
  name = '調理家電開発部'
  kind = LINE「ライン」
  children = ()
}
object ":OrgUnit「組織単位」" as o3 {
  name = '調理家電製造部'
  kind = LINE「ライン」
  children = ()
}
object ":OrgUnit「組織単位」" as o4 {
  name = '調理家電営業部'
  kind = LINE「ライン」
  children = ()
}
o1 --> o2 : children
o1 --> o3 : children
o1 --> o4 : children
@enduml
```

- クラス図の 1 本の `children` の線が、オブジェクト図では 3 本の線になります。クラス図は「どんな形の木でも作れる」ことを、オブジェクト図は「今の木の形」を表します
- 下の単位がない部は、`children = ()` です

表の ER 図です。

<!-- diagram: ch11-org-er -->
```plantuml
@startuml
title 組織単位と社員の表（第 11 章）
hide circle
entity "org_unit「組織単位」" as org_unit {
  * id : INTEGER <<PK>>
  --
  * name : TEXT
  * kind : TEXT
  parent_id : INTEGER <<FK>>
}
entity "employee「社員」" as employee {
  * id : INTEGER <<PK>>
  --
  * org_unit_id : INTEGER <<FK>>
}
org_unit |o--o{ org_unit : parent_id
org_unit ||--o{ employee : org_unit_id
@enduml
```

- `org_unit` から `org_unit` へ、`parent_id` の線が戻ってきます。`NULL` を許すので、上の側は 0 か 1 です
- クラス図では「上が下の一覧を持つ」、表では「下が上を 1 つ指す」です。線の向きは逆ですが、同じ関係です

## 11.6 規則で言うと

1. **同じ種類のものが同じ種類のものを指すなら、自己参照の関連にする。** 段ごとに別のクラス（事業部クラス・部クラス）を作らない。段の数が変わっても、モデルを変えなくてよい
2. **木の性質は、再帰で求める。** 葉で止まる条件を、空の一覧の既定値（`sum` の 0、`max` の `default`）で書く
3. **表では、下の行が上の行を 1 つ指す。** たどるときは `WITH RECURSIVE` を使う

| 混同しやすい点 | モデルの違い |
| :--- | :--- |
| 機能別組織と事業部制組織 | どちらも木。2 段目が機能か、事業か |
| 事業部制とカンパニー制 | 木の形は同じ。事業部に与える権限の大きさが違う |
| マトリクス組織 | 木にならない。1 人が 2 つの上司を持ち、命令一元化に反する |
| ラインとスタッフ | 業務を直接に担うか、専門の知識で支えるか。`UnitKind` の違い |

**このモデルが成り立たない場面**: この章の木は、組織単位の上下だけを表します。実際の組織では、兼務（1 人が 2 つの部に属する）や、委員会・プロジェクトチームのように、木の外にある単位があります。兼務を表すなら、社員と組織単位の多対多（第 10 章の中間の表）が要ります。

## 11.7 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、`SUBTREE_QUERY` を書いてください |
| 生成 | 組織単位の名前から、社長までの上の組織単位の名前を順に返す関数 `ancestors(connection, name) -> list[str]` を、テストから書いてください。`WITH RECURSIVE` で、上へたどります |
| 交互 | 第 6 章の事業ポートフォリオと、この章の組織単位の木は、どちらも「全体が部分を持つ」形です。違いは何ですか |
| 図 | 機能別組織（社長の下に開発部・製造部・営業部）を、オブジェクト図で描いてください |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 出発点、`UNION ALL`、くり返す部分の 3 つがあるかを確かめてください。

    **生成**: 出発点を自分にし、くり返す部分で「今の行の `parent_id` の行」を足します。下へたどる `SUBTREE_QUERY` と、`JOIN` の条件の向きが逆です。

    ```python
    ANCESTORS_QUERY = """
    WITH RECURSIVE path (id, name, parent_id, level) AS (
        SELECT id, name, parent_id, 1 FROM org_unit WHERE name = ?
        UNION ALL
        SELECT up.id, up.name, up.parent_id, path.level + 1
        FROM org_unit AS up
        JOIN path ON up.id = path.parent_id
    )
    SELECT name FROM path WHERE level > 1 ORDER BY level
    """


    def ancestors(connection: sqlite3.Connection, name: str) -> list[str]:
        return [row[0] for row in connection.execute(ANCESTORS_QUERY, (name,))]


    def test_調理家電開発部の上の組織単位() -> None:
        connection = connect_organization()
        load_organization_sample(connection)
        assert ancestors(connection, "調理家電開発部") == ["調理家電事業部", "社長"]
        assert ancestors(connection, "社長") == []
    ```

    **交互**: 事業ポートフォリオは、ポートフォリオ・事業・ドメインという **違う** クラスが、決まった段の数で入れ子になります。組織単位の木は、**同じ** クラスが、決まっていない段の数で入れ子になります。段の数が決まっていないので、再帰でたどります。

    **図**: 社長の箱から、3 つの部の箱へ `children` の線を引きます。

    <!-- diagram: manual -->
    ```plantuml
    @startuml
    object ":OrgUnit「組織単位」" as o1 {
      name = '社長'
    }
    object ":OrgUnit「組織単位」" as o2 {
      name = '開発部'
    }
    object ":OrgUnit「組織単位」" as o3 {
      name = '製造部'
    }
    object ":OrgUnit「組織単位」" as o4 {
      name = '営業部'
    }
    o1 --> o2 : children
    o1 --> o3 : children
    o1 --> o4 : children
    @enduml
    ```

## 11.8 振り返り

- 予想のクラス図で、事業部と部を別のクラスにしませんでしたか。段の数が 4 段になったら、クラスを足すことになります
- 予想のオブジェクト図と、生成した組織図の線の数は、合っていましたか

## 11.9 まとめ

- 組織単位を、自己参照の関連を持つ入れ子の `dataclass` にし、統制範囲・階層・スタッフを再帰で求めた
- 命令一元化は、木ではなく「人 → 上司の一覧」で調べた。マトリクス組織は、その原則に反する形を選んだ組織形態である
- 表では、下の行が上の行を指し、`WITH RECURSIVE` で木をたどった。表から組み立てた木を、オブジェクト図として生成した

次の第 12 章では、組織が時間とともに移り変わる様子（ライフサイクル・組織変革・知識の変換）を、**状態機械** で表します。

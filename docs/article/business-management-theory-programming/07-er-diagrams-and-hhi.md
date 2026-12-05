---
type: Article
title: "第 7 章: ER 図とテーブル（業界の集中度とハーフィンダール指数）"
description: "業界・企業・市場シェアを題材に、データモデルの基本（テーブル・主キー・外部キー・制約）を SQLite で作り、ハーフィンダール指数を Python と SQL の両方で求める。"
tags: [article,business-management-theory-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-05T00:00:00Z }
---

# 第 7 章: ER 図とテーブル（業界の集中度とハーフィンダール指数）

## 7.1 この章の地図

第 2 部では、**データモデル** に進みます。第 1 部では、会社や事業を Python のクラス（ドメインモデル）で表しました。クラスのオブジェクトは、プログラムが終わると消えます。業務のシステムでは、データを **データベース** に保存し、あとで取り出して使います。

データベースでは、データを **テーブル**（表）に入れます。テーブルの形と、テーブルどうしのつながりを描いた図が **ER 図** です。この章では、事業戦略の題材である **業界** を、3 つのテーブルで表します。そして、業界の競争の激しさを測る **ハーフィンダール指数** を、Python と SQL の両方で求めます。

| 項目 | 内容 |
| :--- | :--- |
| 企業経営理論の題材 | 業界と市場シェア、業界の集中度、ハーフィンダール指数 |
| 新しく使う Python | `sqlite3`（標準ライブラリ）、`csv`（標準ライブラリ） |
| 新しく使うモデリング | テーブル・列・行、主キーと外部キー、制約、ER 図 |
| 完成形 | 関数 `herfindahl_index`・`connect`・`load_csv`・`load_sample`・`industry_hhi`、定数 `SCHEMA`。そのテスト |
| ファイル | 実装: `lib/chapter07/industry.py`／共通データ: `data/industry.csv`・`data/company.csv`・`data/market_share.csv`／テスト: `test/chapter07/`（自分で書くときは `practice/chapter07/`） |
| 前提 | 第 5 章（市場シェア、相対的市場シェア） |

### 用語とコードの対応

| 企業経営理論の言葉 | 意味 | コードの名前 |
| :--- | :--- | :--- |
| 業界 | 似た製品を作り、同じ顧客を取り合う企業の集まり | `industry` テーブル |
| 企業 | 業界で競争する会社 | `company` テーブル |
| 市場シェア | ある業界での、ある企業の売上の割合（%） | `market_share` テーブル |
| ハーフィンダール指数 | 業界のすべての企業のシェア（%）の 2 乗の合計。業界の集中度 | `herfindahl_index`、`industry_hhi` |

## 7.2 予想する

架空商事が属する、家庭用調理家電の業界には、5 社がいます。シェアは、架空商事 30%、A 社 25%、B 社 20%、C 社 15%、D 社 10% です（数値は架空のものです）。

1. この業界のハーフィンダール指数はいくつですか
2. 5 社のシェアがすべて 20% なら、いくつですか。1 社がシェア 100% なら、いくつですか
3. 架空商事は、業務用厨房機器の業界（3 社）にも属しています。A 社も 2 つの業界にいます。「どの企業が、どの業界で、何 % のシェアか」を表にするとき、表をいくつに分けますか。表 1 つに全部を書くと、何が困りますか
4. **図を描く**: 業界・企業・市場シェアの 3 つの表を、ER 図に描いてください。表ごとに列を書き、行を 1 つに決める列（主キー）と、ほかの表の行を指す列（外部キー）に印を付けます。表と表の間の線には、「1 つ」と「0 個以上」の多重度を付けます

ER 図の枠の例です。四角が表、四角の中の線より上が主キー、線より下がほかの列です。`||` は「ちょうど 1 つ」、`o{` は「0 個以上」です。

<!-- diagram: manual -->
```plantuml
@startuml
hide circle
entity "?「業界」" as A {
  * ? : INTEGER <<PK>>
  --
  * ? : TEXT
}
entity "?「?」" as B {
  * ? <<PK>> <<FK>>
  --
  ?
}
A ||--o{ B : ?
@enduml
```

## 7.3 業界の集中度とデータモデルの考え方

### ハーフィンダール指数

業界の競争の激しさは、**少数の企業に、どれだけシェアが集まっているか**（集中度）で測れます。1 社がほぼ独占していれば、価格の競争は起きにくく、多くの企業が同じくらいのシェアを持っていれば、競争は激しくなりやすいと考えます。

**ハーフィンダール指数**（ハーフィンダール・ハーシュマン指数、HHI）は、業界のすべての企業の市場シェアを % で表し、それぞれを 2 乗して合計した値です。米国司法省の説明でも、この定義が使われています。

- 1 社が 100% なら、100 × 100 = 10,000 で、最大です
- 企業の数が多く、シェアが分散するほど、0 に近づきます
- 2 乗するので、大きなシェアを持つ企業の影響が強く出ます

上位の数社のシェアを足すだけ（上位集中度）では、上位の企業の間の差が分かりません。ハーフィンダール指数は、すべての企業のシェアの差を反映します。

### 表に分ける

予想の問い 3 で考えた表です。業界と企業とシェアを、表 1 つに書くと、次のようになります。

| 業界の名前 | 企業の名前 | シェア |
| :--- | :--- | ---: |
| 家庭用調理家電 | 架空商事 | 30 |
| 家庭用調理家電 | A 社 | 25 |
| 業務用厨房機器 | 架空商事 | 40 |

業界の名前と企業の名前が、何度も出てきます。名前を書き間違えると、同じ企業が 2 社に見えます。企業の名前を変えるときは、すべての行を直す必要があります。

そこで、データベースでは、表を **ものごとごと** に分けます。業界の表、企業の表、そして「どの企業が、どの業界で、何 % か」の表です。3 つ目の表は、名前を書かずに、業界と企業の **番号** を書きます。

| 言葉 | 意味 | この章の例 |
| :--- | :--- | :--- |
| テーブル（表） | 同じ種類のものを、行で並べたもの | `industry`・`company`・`market_share` |
| 列 | 表の項目。列ごとに型（`INTEGER`・`TEXT`・`REAL`）を決める | `id`・`name`・`share` |
| 行 | 表に入れた 1 件のデータ | 「架空商事は家庭用調理家電で 30%」 |
| 主キー | 行を 1 つに決める列（の組） | `industry.id`、`market_share` は（業界の番号, 企業の番号）の組 |
| 外部キー | ほかの表の主キーを指す列 | `market_share.company_id` は `company.id` を指す |
| 制約 | 表に入れてよい値の規則。データベースが守る | 名前は空にできない（`NOT NULL`）、シェアは 0〜100（`CHECK`） |

第 6 章のエンティティは、番号で区別しました。表の主キーも、同じ考え方です。市場シェアの表は、業界と企業の組で 1 行が決まるので、2 つの列の組を主キーにします。

## 7.4 ドメインモデル

まず、ハーフィンダール指数を、Python の関数にします。

### Red: ハーフィンダール指数のテストを書く

`practice/chapter07/` を作り、`practice/chapter07/test_industry.py` に次の内容を書きます。

<!-- replay: set practice/chapter07/test_industry.py -->
```python
import pytest

from practice.chapter07.industry import herfindahl_index


def test_1社が市場を独占するとハーフィンダール指数は10000() -> None:
    assert herfindahl_index([100]) == 10000


def test_ハーフィンダール指数はシェアの2乗の合計() -> None:
    assert herfindahl_index([30, 25, 20, 15, 10]) == 2250


def test_同じシェアの5社ならハーフィンダール指数は2000() -> None:
    assert herfindahl_index([20, 20, 20, 20, 20]) == 2000


def test_小数のシェアでも求められる() -> None:
    assert herfindahl_index([33.3, 33.3, 33.4]) == pytest.approx(3333.34)


def test_シェアがなければハーフィンダール指数は0() -> None:
    assert herfindahl_index([]) == 0
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter07.industry'
```

### Green: 2 乗の合計

`practice/chapter07/industry.py` を作ります。

<!-- replay: set practice/chapter07/industry.py -->
```python
def herfindahl_index(shares: list[float]) -> float:
    """ハーフィンダール指数 = シェア（%）の 2 乗の合計。0〜10,000。"""
    return sum(share * share for share in shares)
```

<!-- replay: run -->
```text
5 passed
```

`sum(share * share for share in shares)` は、シェアを 1 つずつ 2 乗して、合計します。シェアがなければ、`sum` は 0 を返します。

### シェアの範囲を検査する

シェアは % なので、0 以上 100 以下で、業界の合計は 100 を超えません。範囲の外の値で求めた指数は、意味がありません。テストを末尾に足します。

<!-- replay: add practice/chapter07/test_industry.py -->
```python
def test_シェアは0以上100以下でなければならない() -> None:
    assert herfindahl_index([0, 100]) == 10000
    with pytest.raises(ValueError, match="シェアは 0 以上 100 以下"):
        herfindahl_index([-1, 50])
    with pytest.raises(ValueError, match="シェアは 0 以上 100 以下"):
        herfindahl_index([101])


def test_シェアの合計は100を超えてはならない() -> None:
    with pytest.raises(ValueError, match="シェアの合計が 100 を超えている"):
        herfindahl_index([60, 40.5])
```

<!-- replay: run -->
```text
2 failed, 5 passed
```

境界の値（0 と 100、合計がちょうど 100）は通り、少しでも外れたら失敗する、というテストです。合計の 100 は、5 社の 30 + 25 + 20 + 15 + 10 のテストで通ることを確かめています。関数を書き換えます（ファイル全体を、次の内容にします）。

<!-- replay: set practice/chapter07/industry.py -->
```python
def herfindahl_index(shares: list[float]) -> float:
    """ハーフィンダール指数 = シェア（%）の 2 乗の合計。0〜10,000。"""
    if any(share < 0 or share > 100 for share in shares):
        raise ValueError("シェアは 0 以上 100 以下でなければならない")
    if sum(shares) > 100:
        raise ValueError("シェアの合計が 100 を超えている")
    return sum(share * share for share in shares)
```

<!-- replay: run -->
```text
7 passed
```

## 7.5 データモデル

### sqlite3 を動かす

Python の標準ライブラリ **`sqlite3`** で、データベースを使えます。インストールは要りません。動かしてみます。

```python
import sqlite3

connection = sqlite3.connect(":memory:")
connection.execute("CREATE TABLE fruit (id INTEGER PRIMARY KEY, name TEXT)")
connection.execute("INSERT INTO fruit (name) VALUES ('りんご')")
connection.execute("INSERT INTO fruit (name) VALUES ('みかん')")
print(connection.execute("SELECT id, name FROM fruit").fetchall())
```

```text
[(1, 'りんご'), (2, 'みかん')]
```

- `sqlite3.connect(":memory:")` は、メモリの上にデータベースを作ります。ファイルを作らないので、プログラムが終わると消えます。テストのたびに、まっさらなデータベースを作れます
- `connection.execute(...)` に、**SQL**（データベースへの命令の言葉）を文字列で渡します
- `CREATE TABLE` は表を作り、`INSERT INTO` は行を入れ、`SELECT` は行を取り出します
- `INTEGER PRIMARY KEY` の列は、値を入れなければ、SQLite が 1, 2, … の番号を付けます
- `fetchall()` は、取り出した行を、タプルのリストで返します

### Red: 表と制約のテストを書く

3 つの表を作る関数 `connect` のテストです。表があることと、3 つの制約（主キーの重なり、ない企業を指す外部キー、範囲の外のシェア）を、データベースが止めることを確かめます。`import` の行を書き換えて、テストを足します。

<!-- replay: imports practice/chapter07/test_industry.py -->
```python
import sqlite3

import pytest

from practice.chapter07.industry import connect, herfindahl_index
```

<!-- replay: add practice/chapter07/test_industry.py -->
```python
def test_データベースには3つのテーブルがある() -> None:
    connection = connect()
    rows = connection.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
    ).fetchall()
    assert rows == [("company",), ("industry",), ("market_share",)]


def test_同じ業界の同じ企業のシェアは2行にできない() -> None:
    connection = connect()
    connection.execute("INSERT INTO industry VALUES (1, '家庭用調理家電')")
    connection.execute("INSERT INTO company VALUES (1, '架空商事')")
    connection.execute("INSERT INTO market_share VALUES (1, 1, 30)")
    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE"):
        connection.execute("INSERT INTO market_share VALUES (1, 1, 40)")


def test_ない企業のシェアは登録できない() -> None:
    connection = connect()
    connection.execute("INSERT INTO industry VALUES (1, '家庭用調理家電')")
    with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY"):
        connection.execute("INSERT INTO market_share VALUES (1, 99, 30)")


def test_100を超えるシェアは登録できない() -> None:
    connection = connect()
    connection.execute("INSERT INTO industry VALUES (1, '家庭用調理家電')")
    connection.execute("INSERT INTO company VALUES (1, '架空商事')")
    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        connection.execute("INSERT INTO market_share VALUES (1, 1, 120)")
```

<!-- replay: run -->
```text
ImportError: cannot import name 'connect'
```

`sqlite3.IntegrityError` は、制約に反した行を入れようとしたときに、データベースが出すエラーです。`match` に、どの制約か（`UNIQUE`・`FOREIGN KEY`・`CHECK`）を書きます。

### Green: スキーマを書く

表の定義をまとめたものを **スキーマ** といいます。`import` の行を足して、スキーマと関数を末尾に足します。

<!-- replay: imports practice/chapter07/industry.py -->
```python
import sqlite3
```

<!-- replay: add practice/chapter07/industry.py -->
```python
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


def connect() -> sqlite3.Connection:
    """メモリ上のデータベースを作り、外部キーの検査を有効にして、表を作る。"""
    connection = sqlite3.connect(":memory:")
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(SCHEMA)
    return connection
```

<!-- replay: run -->
```text
11 passed
```

スキーマを 1 行ずつ読みます。

- `CREATE TABLE industry (  -- 業界` の `--` から行の終わりまでは、SQL のコメントです。この連載では、ここに理論の用語を書きます。ER 図の生成で、表の名前の横に出ます
- `id INTEGER PRIMARY KEY` は、主キーの列です
- `name TEXT NOT NULL UNIQUE` は、空にできず（`NOT NULL`）、ほかの行と重ならない（`UNIQUE`）名前です
- `industry_id INTEGER NOT NULL REFERENCES industry (id)` は、外部キーです。`industry` の表の `id` にある値しか入れられません
- `CHECK (share BETWEEN 0 AND 100)` は、シェアの範囲の制約です
- `PRIMARY KEY (industry_id, company_id)` は、2 つの列の組の主キーです。同じ業界の同じ企業の行は、1 つしか入れられません

`PRAGMA foreign_keys = ON` は、外部キーの検査を有効にする、SQLite の設定です。SQLite は、この設定をしないと、外部キーを検査しません。`executescript` は、複数の SQL の文をまとめて実行します。

`herfindahl_index` の範囲の検査（7.4 節）と、`CHECK` の制約は、同じ規則をプログラムとデータベースの 2 か所で守っています。データベースの制約は、どのプログラムから行を入れても効きます。

### 共通データを読み込む

この連載では、架空の会社と業界のデータを、`data/` の CSV ファイルに置き、章をまたいで使います。CSV は、値をコンマで区切ったテキストのファイルです。`data/market_share.csv` の先頭は、次のとおりです。

```text
industry_id,company_id,share
1,1,30
1,2,25
```

1 行目が列の名前、2 行目からがデータです。業界 1（家庭用調理家電）で、企業 1（架空商事）のシェアが 30% です。共通データを読み込むテストと、SQL でハーフィンダール指数を求めるテストを足します。

<!-- replay: imports practice/chapter07/test_industry.py -->
```python
import sqlite3

import pytest

from practice.chapter07.industry import (
    connect,
    herfindahl_index,
    industry_hhi,
    load_sample,
)
```

<!-- replay: add practice/chapter07/test_industry.py -->
```python
def test_共通データを読み込む() -> None:
    connection = connect()
    load_sample(connection)
    count = "SELECT COUNT(*) FROM {}"
    assert connection.execute(count.format("industry")).fetchone() == (2,)
    assert connection.execute(count.format("company")).fetchone() == (6,)
    assert connection.execute(count.format("market_share")).fetchone() == (8,)


def test_業界のハーフィンダール指数をSQLで求める() -> None:
    connection = connect()
    load_sample(connection)
    assert industry_hhi(connection, industry_id=1) == 2250
    assert industry_hhi(connection, industry_id=2) == 3450


def test_シェアのない業界のハーフィンダール指数は0() -> None:
    connection = connect()
    assert industry_hhi(connection, industry_id=1) == 0
```

<!-- replay: run -->
```text
ImportError: cannot import name 'industry_hhi'
```

業務用厨房機器（業界 2）は、架空商事 40%、A 社 35%、E 社 25% です。`import` の行を書き換え、末尾に足します。

<!-- replay: imports practice/chapter07/industry.py -->
```python
import csv
import sqlite3
from pathlib import Path
```

<!-- replay: add practice/chapter07/industry.py -->
```python
DATA_DIR = Path(__file__).resolve().parents[2] / "data"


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
```

<!-- replay: run -->
```text
14 passed
```

- `DATA_DIR` は、このファイルから 2 つ上のディレクトリの `data/` です（`practice/chapter07/industry.py` からも、`lib/chapter07/industry.py` からも、同じ `data/` を指します）
- `header, *records = csv.reader(file)` は、CSV の 1 行目を `header` に、残りを `records` のリストに分けます
- `?` は、SQL に値を渡す場所です。値を文字列に埋め込まず、`?` で渡すと、名前に `'` が入っていても SQL が壊れません。表の名前は `?` で渡せないので、`f` 文字列で埋め込みます。表の名前は、プログラムの中で決めた値だけを使います
- `executemany` は、同じ SQL を、行ごとに実行します
- `value or None` は、空の文字列を `None`（表では `NULL`）にします。この章の CSV に空の値はありませんが、第 11 章の組織単位の CSV で、上の組織単位がない行に使います
- `load_sample` は、参照される表（業界・企業）を先に、参照する表（市場シェア）を後に入れます。順を逆にすると、外部キーの検査で失敗します
- `SUM(share * share)` は、SQL の **集約関数** で、条件に合う行の値を合計します。行がないと `NULL`（値なし）になるので、`COALESCE(…, 0)` で 0 に置き換えます

### Refactor: 完成した実装

完成形 `lib/chapter07/industry.py` と見比べてください。章全体のテストは次のとおりです。

```bash
uv run pytest test/chapter07
```

```text
14 passed
```

共通データそのものの整合（業界ごとのシェアの合計が 100 を超えないこと）は、`test/data/` のテストで確かめています。

### 予想の答え合わせ

数値の問いを確かめます。次の内容を `practice/chapter07/answer.py` に保存して、`uv run python -m practice.chapter07.answer` で実行します。

```python
from lib.chapter07.industry import connect, herfindahl_index, industry_hhi, load_sample

print(herfindahl_index([30, 25, 20, 15, 10]))
print(herfindahl_index([20, 20, 20, 20, 20]))
print(herfindahl_index([100]))
connection = connect()
load_sample(connection)
print(industry_hhi(connection, industry_id=2))
```

```text
2250
2000
10000
3450.0
```

- 1 つ目の問い: 900 + 625 + 400 + 225 + 100 = 2,250 です
- 2 つ目の問い: 同じシェアの 5 社なら 400 × 5 = 2,000、独占なら 10,000 です。架空商事の業界は、5 社が同じシェアの場合より、少し集中しています
- 業務用厨房機器は 3,450 で、家庭用調理家電より集中しています。企業の数が少なく、上位 2 社のシェアが大きいからです
- SQL で求めた値は `3450.0` と小数で表示されます。`share` の列を `REAL`（小数）にしたからです

ER 図は、スキーマを SQLite に読み込んで **生成した** ものです。手で描いた図と見比べてください。

<!-- diagram: ch07-industry -->
```plantuml
@startuml
title 業界と企業と市場シェア（第 7 章）
hide circle
entity "industry「業界」" as industry {
  * id : INTEGER <<PK>>
  --
  * name : TEXT
}
entity "company「企業」" as company {
  * id : INTEGER <<PK>>
  --
  * name : TEXT
}
entity "market_share「市場シェア」" as market_share {
  * industry_id : INTEGER <<PK>> <<FK>>
  * company_id : INTEGER <<PK>> <<FK>>
  --
  * share : REAL
}
industry ||--o{ market_share : industry_id
company ||--o{ market_share : company_id
@enduml
```

見比べる観点です。

- **表の数**: 3 つです。「業界と企業の組ごとのシェア」は、業界の属性でも企業の属性でもないので、独立した表にします（予想の問い 3）
- **主キー**: 市場シェアの表は、2 つの列の組が主キーで、どちらも外部キーでもあります（`<<PK>> <<FK>>`）
- **多重度**: 業界 1 つに市場シェアの行は 0 個以上、市場シェアの行 1 つに業界はちょうど 1 つです。企業の側も同じです。業界と企業は、市場シェアの表を挟んで **多対多** になります（1 つの企業が複数の業界に、1 つの業界に複数の企業）。多対多は、第 10 章でくわしく扱います
- **線の向き**: 線は、外部キーを持つ表（市場シェア）と、指される表（業界・企業）を結びます。線の横の名前は、外部キーの列です

## 7.6 規則で言うと

1. **表は、ものごとごとに分ける。** 同じ名前を何度も書かず、番号（外部キー）で指す
2. **主キーで行を 1 つに決める。** 組で決まるものは、列の組を主キーにする
3. **規則は、制約としてデータベースにも書く。** どのプログラムから入れても守られる

| 混同しやすい点 | モデルの違い |
| :--- | :--- |
| 主キーと外部キー | 主キーは自分の表の行を決める列、外部キーはほかの表の行を指す列。市場シェアの表の 2 つの列は、両方を兼ねる |
| クラスとテーブル | クラスは振る舞い（メソッド）を持ち、テーブルは値だけを持つ。ハーフィンダール指数は、Python では関数、SQL では集約関数の問い合わせになる |
| ハーフィンダール指数と上位集中度 | ハーフィンダール指数はすべての企業のシェアを 2 乗して足す。上位集中度は上位の数社のシェアを足すだけで、上位の間の差を反映しない |
| `NOT NULL` と `CHECK` | `NOT NULL` は値が「ない」ことを禁じる。`CHECK` は値の範囲や条件を決める |

**このモデルが成り立たない場面**: この章の表は、ある時点のシェアだけを持ちます。年ごとのシェアの移り変わりを残すには、市場シェアの表に「年」の列を足し、主キーを（業界, 企業, 年）にします（時間のあるデータは、第 14 章で扱います）。また、業界の範囲（何を同じ業界とするか）は、データモデルでは決められません。範囲の決め方で、ハーフィンダール指数は大きく変わります。

## 7.7 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、`SCHEMA` の `market_share` の表を書いてください |
| 生成 | 上位 n 社のシェアの合計（上位集中度）を返す関数 `concentration_ratio(shares: list[float], n: int) -> float` を、テストから書いてください |
| 交互 | ハーフィンダール指数を、Python の関数と SQL の問い合わせの両方で書きました。データベースの全業界の指数を一度に求めたいとき、どちらを使いますか |
| 図 | 第 6 章の事業（番号・名前・売上高）を、企業の表につなげる ER 図を描いてください。1 つの企業は 0 個以上の事業を持ち、事業はちょうど 1 つの企業に属します |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 2 つの外部キー、`CHECK` の範囲、2 つの列の組の主キーがあるかを確かめてください。

    **生成**: 大きい順に並べて、先頭の n 個を足します。

    ```python
    def concentration_ratio(shares: list[float], n: int) -> float:
        return sum(sorted(shares, reverse=True)[:n])


    def test_上位3社のシェアの合計() -> None:
        assert concentration_ratio([10, 30, 25, 20, 15], n=3) == 75
        assert concentration_ratio([40, 35, 25], n=5) == 100
    ```

    上位 3 社が 75% でも、30・25・20 と 60・10・5 では、競争の様子が違います。上位 3 社だけでハーフィンダール指数を求めても、それぞれ 1,925 と 3,725 で、違いが出ます。

    **交互**: SQL の問い合わせに `GROUP BY industry_id` を足すと、全業界の指数を 1 回で求められます（`GROUP BY` は第 9 章で扱います）。データをすべて Python に取り出してから計算するより、データベースの中で集約したほうが、取り出す行が少なくて済みます。1 つの業界のシェアがすでに手元にあるときは、Python の関数が簡単です。

    **図**: 事業の表に、企業を指す外部キーを持たせます。事業は必ず 1 つの企業に属するので、外部キーは `NOT NULL` にします。

    <!-- diagram: manual -->
    ```plantuml
    @startuml
    hide circle
    entity "company「企業」" as company {
      * id : INTEGER <<PK>>
      --
      * name : TEXT
    }
    entity "business「事業」" as business {
      * id : INTEGER <<PK>>
      --
      * company_id : INTEGER <<FK>>
      * name : TEXT
      * sales : INTEGER
    }
    company ||--o{ business : company_id
    @enduml
    ```

## 7.8 振り返り

- 予想の ER 図で、市場シェアを企業の表の列にしようとしませんでしたか。そうすると、2 つの業界にいる企業のシェアを、どう書くことになったでしょうか
- 同じ規則（シェアは 0〜100）を、プログラムとデータベースの 2 か所に書きました。片方だけにすると、何が起こりうるでしょうか

## 7.9 まとめ

- 業界・企業・市場シェアを 3 つの表に分け、主キー・外部キー・制約をスキーマに書いた
- ハーフィンダール指数を、Python の関数と、SQL の集約関数の両方で求めた
- 共通データを CSV から読み込み、スキーマから ER 図を生成した

第 8 章では、ドメインモデル（クラス）とデータモデル（表）をつなぐ **リポジトリ** を作り、5 つの競争要因と競争地位を扱います。

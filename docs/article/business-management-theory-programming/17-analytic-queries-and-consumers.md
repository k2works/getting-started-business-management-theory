---
type: Article
title: "第 17 章: 分析のためのクエリ（消費者行動とターゲティング）"
description: "顧客と購買の表を、GROUP BY・CASE・ウィンドウ関数で分析する。アサエルの購買行動の 4 類型と顧客ロイヤルティを 2 × 2 の分類で、普及理論の採用者区分を累積の割合で、購買意思決定プロセスを状態機械で書き、表の集計の結果をドメインモデルの分類に渡す。"
tags: [article,business-management-theory-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-05T00:00:00Z }
---

# 第 17 章: 分析のためのクエリ（消費者行動とターゲティング）

## 17.1 この章の地図

第 5 部では、マーケティングを扱います。マーケティングの理論は、**顧客を分けて** 考えます。年代で分ける、好みとくり返しの購買で分ける、新製品を買った順で分ける。どれも「顧客の表を、ある見方で集計して、区分に名前を付ける」作業です。

この章では、顧客と購買の表を、`GROUP BY`（グループごとの集計）、`CASE`（条件で値を変える）、**ウィンドウ関数**（行を残したまま、並びの中の位置や全体の数を求める）で分析します。分類の **規則** はドメインモデル（Python の関数）に置き、表の **集計** はクエリに置きます。クエリが求めた数を、分類の関数に渡します。

| 項目 | 内容 |
| :--- | :--- |
| 企業経営理論の題材 | セグメンテーションの変数、ターゲティングの 3 型、購買意思決定プロセス、アサエルの購買行動の 4 類型、普及理論の採用者区分、顧客ロイヤルティの 4 分類 |
| 新しく使う Python | 値が組の列挙型（`__init__` で属性に分ける）、`*earlier, last = ...`（残りと最後に分ける代入） |
| 新しく使うモデリング | 分析のためのクエリ（`GROUP BY`・`CASE`・`LEFT JOIN`・ウィンドウ関数 `ROW_NUMBER()`・`COUNT(*) OVER ()`）、集計（クエリ）と分類（関数）の分担 |
| 完成形 | `AssaelType`・`assael_type`・`Loyalty`・`loyalty`・`AdopterCategory`・`adopter_category`・`TargetingType`・`targeting_type`・`DecisionStage`・`DecisionEvent`・`DECISION_TRANSITIONS`、`MARKET_SCHEMA`・`connect_market`・`load_market_sample`・`sales_by_segment`・`adopters`・`loyalty_by_customer`。そのテスト |
| ファイル | 実装: `lib/chapter17/consumer.py`・`lib/chapter17/market_table.py`／テスト: `test/chapter17/`（自分で書くときは `practice/chapter17/`）／データ: `data/customer.csv`・`product.csv`・`purchase.csv` |
| 前提 | 第 5 章（2 軸の分類と `match`）、第 7 章（表と `JOIN`）、第 12 章（状態機械） |

### 用語とコードの対応

| 企業経営理論の言葉 | 意味 | コードの名前 |
| :--- | :--- | :--- |
| セグメンテーション | 市場を、似たニーズの顧客の集まり（セグメント）に分けること | `sales_by_segment`（年代で分ける） |
| ターゲティング | どのセグメントを、いくつのマーケティング・ミックスで狙うかを決めること | `TargetingType`、`targeting_type` |
| 購買意思決定プロセス | 問題認識から購買後の行動までの 5 つの段階 | `DecisionStage`、`DECISION_TRANSITIONS` |
| 購買行動の類型 | 関与の高さとブランド間の差で分けた 4 つの購買行動 | `AssaelType`、`assael_type` |
| 採用者区分 | 新製品を採用した時期の早さで分けた 5 つの区分 | `AdopterCategory`、`adopter_category`、`adopters` |
| 顧客ロイヤルティ | 好み（相対的な態度）とくり返しの購買で分けた 4 つの状態 | `Loyalty`、`loyalty`、`loyalty_by_customer` |

## 17.2 予想する

共通データの顧客は 12 人（20 代 3 人、30 代 4 人、40 代 3 人、50 代以上 2 人）、購買は 40 件です。

1. 購買を年代で分けて売上を合計すると、1 位はどの年代ですか。顧客の数がいちばん多い 30 代ですか
2. 新製品のスマート調理鍋（製品 5）を買った顧客は 8 人です。4 番目に買った顧客は、どの採用者区分ですか
3. 顧客 7 は、製品の好み（態度）が 5 段階の 4 で、購買は 2 回です。好みが 4 以上を「高い」、3 回以上を「くり返し買う」とすると、ロイヤルティはどの状態ですか
4. **図を描く**: 顧客・製品・購買の 3 つの表を、ER 図に描いてください。「顧客の年代」「購買の金額」「製品の分類」は、どの表の列ですか。顧客の購買の回数は、列にしますか

## 17.3 消費者行動とターゲティングの考え方

### セグメンテーションとターゲティング

市場を分ける変数には、**地理的変数**（地域・気候）、**人口動態変数**（年齢・性別・所得）、**心理的変数**（ライフスタイル・価値観）、**行動変数**（使用頻度・求める便益・ロイヤルティ）があります。分けたセグメントのどれを、どう狙うかで、ターゲティングは 3 つの型に分かれます。狙う市場に向けた製品（Product）・価格（Price）・流通（Place）・プロモーション（Promotion）の組み合わせを、**マーケティング・ミックス**（4P）と呼びます。4P は、第 18〜20 章で 1 つずつ扱います。

| 型 | 狙う市場 | マーケティング・ミックス |
| :--- | :--- | :--- |
| 無差別型 | すべてのセグメントを 1 つの市場とみる | 1 つ |
| 差別型 | 複数のセグメントを、それぞれ別に狙う | 狙うセグメントの数だけ |
| 集中型 | 1 つのセグメントだけを狙う | 1 つ |

### 購買意思決定プロセスと購買行動の類型

消費者は、**問題認識 → 情報探索 → 代替品の評価 → 購買決定 → 購買後の行動** の 5 つの段階を進みます。評価の途中で情報が足りなければ、探索に戻ります。どの段階に時間をかけるかは、購買によって違います。アサエル（H. Assael）は、購買への **関与** の高さと、**ブランド間の差** の大きさで、購買行動を 4 つに分けました。

| | ブランド間の差が大きい | ブランド間の差が小さい |
| :--- | :--- | :--- |
| 関与が高い | 複雑な購買行動（よく調べて比べる） | 不協和低減型（買った後の不安を減らしたい） |
| 関与が低い | バラエティ・シーキング型（気分で銘柄を変える） | 習慣的な購買行動（いつもの銘柄） |

### 普及理論の採用者区分

ロジャーズ（E. M. Rogers）は、新製品を採用する時期の早さで、採用者を 5 つに分けました。採用した時期の分布を正規分布とみて、平均からの標準偏差で区切った割合です。

| 区分 | 割合 | 先に採用した人の割合（累積） |
| :--- | :--- | :--- |
| 革新者 | 2.5% | 0〜2.5% |
| 初期採用者 | 13.5% | 2.5〜16% |
| 前期多数採用者 | 34% | 16〜50% |
| 後期多数採用者 | 34% | 50〜84% |
| 採用遅滞者 | 16% | 84〜100% |

初期採用者と前期多数採用者の間（16% の境目）には、普及が止まりやすい溝（**キャズム**）があるとされます。

### 顧客ロイヤルティ

ディック（A. Dick）とバス（K. Basu）は、ロイヤルティを、ブランドへの **相対的な態度**（ほかと比べた好み）と、**くり返しの購買** の 2 軸で分けました。

| | くり返し買う | くり返し買わない |
| :--- | :--- | :--- |
| 好みが高い | 真のロイヤルティ | 潜在的なロイヤルティ |
| 好みが低い | 見せかけのロイヤルティ | ロイヤルティなし |

見せかけのロイヤルティは、近くにある・安いといった理由で買い続けている状態で、もっとよい代わりが現れると離れます。

出典（2026 年 12 月 5 日に確認）: 採用者区分の割合は Rogers の普及理論の解説、ロイヤルティの 4 分類は Dick と Basu（1994）を紹介した論文、購買行動の 4 類型は Assael の行列を紹介した教材。URL は、執筆計画の判断の記録に残しています。

## 17.4 分類のドメインモデル

### Red: 3 つの分類のテストを書く

`practice/chapter17/` を作り、`practice/chapter17/test_consumer.py` に次の内容を書きます。

<!-- replay: set practice/chapter17/test_consumer.py -->
```python
import pytest

from practice.chapter17.consumer import (
    AdopterCategory,
    AssaelType,
    Loyalty,
    adopter_category,
    assael_type,
    loyalty,
)


def test_アサエルの4類型は関与とブランド間の差で決まる() -> None:
    assert assael_type(high_involvement=True, brand_difference=True) is (
        AssaelType.COMPLEX
    )
    assert assael_type(high_involvement=True, brand_difference=False) is (
        AssaelType.DISSONANCE_REDUCING
    )
    assert assael_type(high_involvement=False, brand_difference=True) is (
        AssaelType.VARIETY_SEEKING
    )
    assert assael_type(high_involvement=False, brand_difference=False) is (
        AssaelType.HABITUAL
    )


def test_ロイヤルティは相対的な態度と再購買で決まる() -> None:
    assert loyalty(high_attitude=True, repeat=True) is Loyalty.TRUE
    assert loyalty(high_attitude=True, repeat=False) is Loyalty.LATENT
    assert loyalty(high_attitude=False, repeat=True) is Loyalty.SPURIOUS
    assert loyalty(high_attitude=False, repeat=False) is Loyalty.NONE


@pytest.mark.parametrize(
    ("earlier_share", "expected"),
    [
        (0.0, AdopterCategory.INNOVATORS),
        (0.024, AdopterCategory.INNOVATORS),
        (0.025, AdopterCategory.EARLY_ADOPTERS),
        (0.159, AdopterCategory.EARLY_ADOPTERS),
        (0.16, AdopterCategory.EARLY_MAJORITY),
        (0.499, AdopterCategory.EARLY_MAJORITY),
        (0.5, AdopterCategory.LATE_MAJORITY),
        (0.839, AdopterCategory.LATE_MAJORITY),
        (0.84, AdopterCategory.LAGGARDS),
        (0.99, AdopterCategory.LAGGARDS),
    ],
)
def test_先に採用した人の割合で採用者区分を決める(
    earlier_share: float, expected: AdopterCategory
) -> None:
    assert adopter_category(earlier_share) is expected


def test_採用者区分の割合を足すと100() -> None:
    assert sum(category.share for category in AdopterCategory) == pytest.approx(1.0)
    assert AdopterCategory.EARLY_MAJORITY.share == pytest.approx(0.34)


def test_割合は0以上1未満() -> None:
    with pytest.raises(ValueError, match="0 以上 1 未満"):
        adopter_category(-0.01)
    with pytest.raises(ValueError, match="0 以上 1 未満"):
        adopter_category(1.0)
```

- アサエルの類型とロイヤルティは、第 5 章の PPM と同じ **2 × 2 の分類** です。4 つの組み合わせを、すべて並べます
- 採用者区分は、累積の割合の **境目** を並べます。0.025 は革新者ではなく初期採用者、0.16 は前期多数採用者です（第 15 章と同じ、境目のちょうどの値）

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter17.consumer'
```

### Green: 2 × 2 は match、累積は列挙型の順に足す

`practice/chapter17/consumer.py` を作ります。

<!-- replay: set practice/chapter17/consumer.py -->
```python
from enum import Enum


class AssaelType(Enum):
    """購買行動の類型"""

    COMPLEX = "複雑な購買行動"
    DISSONANCE_REDUCING = "不協和低減型の購買行動"
    VARIETY_SEEKING = "バラエティ・シーキング型の購買行動"
    HABITUAL = "習慣的な購買行動"


def assael_type(high_involvement: bool, brand_difference: bool) -> AssaelType:
    """関与の高さと、ブランドの間の差の大きさで、購買行動の類型を決める。"""
    match (high_involvement, brand_difference):
        case (True, True):
            return AssaelType.COMPLEX
        case (True, False):
            return AssaelType.DISSONANCE_REDUCING
        case (False, True):
            return AssaelType.VARIETY_SEEKING
        case _:
            return AssaelType.HABITUAL


class Loyalty(Enum):
    """顧客ロイヤルティ"""

    TRUE = "真のロイヤルティ"
    LATENT = "潜在的なロイヤルティ"
    SPURIOUS = "見せかけのロイヤルティ"
    NONE = "ロイヤルティなし"


def loyalty(high_attitude: bool, repeat: bool) -> Loyalty:
    """相対的な態度（好み）の高さと、くり返し買うかで、ロイヤルティを決める。"""
    match (high_attitude, repeat):
        case (True, True):
            return Loyalty.TRUE
        case (True, False):
            return Loyalty.LATENT
        case (False, True):
            return Loyalty.SPURIOUS
        case _:
            return Loyalty.NONE


class AdopterCategory(Enum):
    """採用者区分"""

    INNOVATORS = ("革新者", 0.025)
    EARLY_ADOPTERS = ("初期採用者", 0.135)
    EARLY_MAJORITY = ("前期多数採用者", 0.34)
    LATE_MAJORITY = ("後期多数採用者", 0.34)
    LAGGARDS = ("採用遅滞者", 0.16)

    def __init__(self, label: str, share: float) -> None:
        self.label = label
        self.share = share


def adopter_category(earlier_share: float) -> AdopterCategory:
    """先に採用した人の割合（0 以上 1 未満）から、採用者区分を決める。"""
    if not 0 <= earlier_share < 1:
        raise ValueError("先に採用した人の割合は 0 以上 1 未満")
    *earlier, last = AdopterCategory
    cumulative = 0.0
    for category in earlier:
        cumulative = round(cumulative + category.share, 3)
        if earlier_share < cumulative:
            return category
    return last
```

<!-- replay: run -->
```text
14 passed
```

- `assael_type` と `loyalty` は、2 つの真偽値の組を `match` で分けます。`case _` が、残りの 1 つ（両方とも `False`）です
- `AdopterCategory` の値は、名前と割合の **組** です。`__init__(self, label, share)` を書くと、組が 2 つの属性に分かれ、`AdopterCategory.EARLY_MAJORITY.share` で割合を読めます。第 14 章の `BasePay` と同じ書き方です
- `adopter_category` は、列挙型を定義の順に回して割合を足し、先に採用した人の割合が累積を下回った区分を返します。`*earlier, last = AdopterCategory` は、最後の 1 つ（採用遅滞者）と、それより前に分ける代入です。最後の区分は、累積を調べずに返します
- `round(…, 3)` は、小数の足し算の誤差を消します。`0.025 + 0.135 + 0.34 + 0.34` は、`float` では `0.8400000000000001` になり、ちょうど 0.84 の人を後期多数採用者にしてしまいます

### 完成形を読む: ターゲティングと購買意思決定

完成形 `lib/chapter17/consumer.py` には、ターゲティングの型と、購買意思決定の状態機械もあります。

```python
def targeting_type(segments: int, targeted: int, mixes: int) -> TargetingType:
    """市場の数、狙う市場の数、マーケティング・ミックスの数で、型を決める。"""
    if not 1 <= targeted <= segments:
        raise ValueError("狙う市場の数は 1 以上、市場の数以下")
    if targeted == 1 and mixes == 1:
        return TargetingType.CONCENTRATED
    if targeted == segments and mixes == 1:
        return TargetingType.UNDIFFERENTIATED
    if mixes == targeted:
        return TargetingType.DIFFERENTIATED
    raise ValueError("マーケティング・ミックスの数が、どの型にも合わない")
```

- 3 つの型は、狙う市場の数と、マーケティング・ミックスの数の組み合わせで決まります。すべての市場を 1 つのミックスで狙えば無差別型、1 つの市場を 1 つのミックスで狙えば集中型、狙う市場ごとにミックスを用意すれば差別型です
- どの型にも合わない数（2 つの市場に 3 つのミックス）は、例外にします。表の行に当たらない入力を、黙ってどれかの型にしません

```python
DECISION_TRANSITIONS = {
    DecisionStage.NEED_RECOGNITION: {
        DecisionEvent.SEARCH: DecisionStage.INFORMATION_SEARCH
    },
    DecisionStage.INFORMATION_SEARCH: {DecisionEvent.COMPARE: DecisionStage.EVALUATION},
    DecisionStage.EVALUATION: {
        DecisionEvent.NEED_MORE: DecisionStage.INFORMATION_SEARCH,
        DecisionEvent.CHOOSE: DecisionStage.PURCHASE,
    },
    DecisionStage.PURCHASE: {DecisionEvent.USE: DecisionStage.POST_PURCHASE},
}
```

- 第 12 章の `StateMachine` に渡す遷移の表です。評価の段階だけ、出来事が 2 つあります（情報が足りなければ探索に戻る、選んで買う）

## 17.5 分析のためのクエリ

### Red: 集計と分類をつなぐテストを書く

顧客・製品・購買の表を作り、共通データを入れて分析します。`practice/chapter17/test_market_table.py` に次の内容を書きます。

<!-- replay: set practice/chapter17/test_market_table.py -->
```python
import sqlite3

import pytest

from practice.chapter17.consumer import AdopterCategory, Loyalty
from practice.chapter17.market_table import (
    adopters,
    connect_market,
    load_market_sample,
    loyalty_by_customer,
    sales_by_segment,
)


@pytest.fixture
def connection() -> sqlite3.Connection:
    connection = connect_market()
    load_market_sample(connection)
    return connection


def test_年代ごとの顧客数と売上を売上の多い順に(connection: sqlite3.Connection) -> None:
    assert sales_by_segment(connection) == [
        ("40 代", 3, 300_000),
        ("30 代", 4, 280_000),
        ("20 代", 3, 121_500),
        ("50 代以上", 2, 90_000),
    ]


def test_新製品を最初に買った順に採用者区分を決める(
    connection: sqlite3.Connection,
) -> None:
    assert adopters(connection, product_id=5) == [
        (9, AdopterCategory.INNOVATORS),
        (1, AdopterCategory.EARLY_ADOPTERS),
        (4, AdopterCategory.EARLY_MAJORITY),
        (11, AdopterCategory.EARLY_MAJORITY),
        (5, AdopterCategory.LATE_MAJORITY),
        (8, AdopterCategory.LATE_MAJORITY),
        (3, AdopterCategory.LATE_MAJORITY),
        (12, AdopterCategory.LAGGARDS),
    ]


def test_誰も買っていない製品には採用者がいない(connection: sqlite3.Connection) -> None:
    connection.execute("INSERT INTO product VALUES (6, '鍋', '買回品')")
    assert adopters(connection, product_id=6) == []


def test_ロイヤルティの基準は引数で変えられる(connection: sqlite3.Connection) -> None:
    result = loyalty_by_customer(connection, repeat_from=5, attitude_from=5)
    assert {c for c, kind in result.items() if kind is Loyalty.TRUE} == {1, 4, 9}
```

- 採用者区分のテストは、スマート調理鍋を初めて買った日の順に、8 人の区分を並べます。1 人目は先に買った人が 0 人（0%）、4 人目は 3 人（37.5%）です
- ロイヤルティの基準（くり返しの回数、好みの高さ）は、引数で変えられるようにします。基準を厳しくすると、真のロイヤルティの顧客が減ります

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter17.market_table'
```

### Green: GROUP BY・ウィンドウ関数・CASE

`practice/chapter17/market_table.py` を作ります。

<!-- replay: set practice/chapter17/market_table.py -->
```python
import sqlite3

from lib.chapter07.industry import DATA_DIR, load_csv
from practice.chapter17.consumer import (
    AdopterCategory,
    Loyalty,
    adopter_category,
    loyalty,
)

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
```

<!-- replay: run -->
```text
18 passed
```

- **表**: 購買は、顧客と製品を外部キーで指します。顧客の態度は `CHECK` で 1〜5 に、製品の分類は 3 つの値に限ります。顧客の **購買の回数** や **売上の合計** は、列に持たず、購買の行から集計します（第 9 章の正規化と同じ考え方）
- **`sales_by_segment`**: 購買と顧客を結び、`GROUP BY c.age_group` で年代ごとにまとめます。`COUNT(DISTINCT c.id)` は、同じ顧客の何回もの購買を 1 人と数えます。`COUNT(*)` なら購買の件数になります
- **`ADOPTION_ORDER`**: 内側のクエリで、顧客ごとに初めて買った日（`MIN(purchased_on)`）を求めます。外側の `ROW_NUMBER() OVER (ORDER BY first_day, customer_id)` は、初めて買った日の順の番号（1 から。同じ日なら顧客の番号の順）、`COUNT(*) OVER ()` は全体の人数です。`GROUP BY` と違い、**ウィンドウ関数は行をまとめずに**、行ごとに並びの中の位置を付けます。番号から 1 を引いて人数で割ると、「その人より先に買った人の割合」になります
- **`adopters`**: クエリが割合を求め、分類は `adopter_category`（ドメインモデル）がします。区分の境目を SQL に書き写さないので、境目を変えるときに直すのは 1 か所です
- **`LOYALTY_FACTS`**: `CASE WHEN … THEN 1 ELSE 0 END` で、好みが高いか、くり返し買ったかを 1 と 0 にします。`LEFT JOIN` は、購買が 1 件もない顧客も残します（`COUNT(p.id)` は 0 になる）。普通の `JOIN` なら、買っていない顧客が消えます
- `:attitude_from` のような名前つきの引数は、辞書で値を渡します。基準の数値を SQL の文字列に埋め込みません

### Refactor: 完成した実装

完成形 `lib/chapter17/` と見比べてください。完成形のテストは、ここで書いたものに、ターゲティングの型、購買意思決定の遷移、表の制約（態度は 1〜5、ない製品の分類、いない顧客の購買）のテストを足して、次のとおりです。

```bash
uv run pytest test/chapter17
```

```text
27 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter17/answer.py` に保存して、`uv run python -m practice.chapter17.answer` で実行します。

```python
from lib.chapter17.market_table import (
    adopters,
    connect_market,
    load_market_sample,
    loyalty_by_customer,
    sales_by_segment,
)

connection = connect_market()
load_market_sample(connection)
print(sales_by_segment(connection))
customer, category = adopters(connection, product_id=5)[3]
print(customer, category.label)
print(loyalty_by_customer(connection)[7].value)
```

```text
[('40 代', 3, 300000), ('30 代', 4, 280000), ('20 代', 3, 121500), ('50 代以上', 2, 90000)]
11 前期多数採用者
潜在的なロイヤルティ
```

- 1 つ目の問い: 1 位は 40 代（3 人で 30 万円）です。30 代は 4 人ですが 28 万円です。顧客の数と売上は別の集計です。1 人あたりでは、40 代が 10 万円、30 代が 7 万円です。セグメントの大きさは、人数だけでなく、使う金額でも測ります
- 2 つ目の問い: 4 番目の顧客 11 は、先に 3 人（8 人の 37.5%）が買っているので、前期多数採用者です。8 人のうちの 4 番目は「半分の手前」で、累積 16〜50% に入ります
- 3 つ目の問い: 好みは高いが、くり返し買っていないので、潜在的なロイヤルティです。買う機会（品ぞろえ・店）を整えれば、真のロイヤルティに近づく顧客です

顧客と製品と購買の表は、スキーマから **生成した** ER 図です。予想で描いた図と見比べてください。

<!-- diagram: ch17-market-er -->
```plantuml
@startuml
title 顧客と製品と購買の表（第 17 章）
hide circle
entity "customer「顧客」" as customer {
  * id : INTEGER <<PK>>
  --
  * age_group : TEXT
  * attitude : INTEGER
}
entity "product「製品」" as product {
  * id : INTEGER <<PK>>
  --
  * name : TEXT
  * product_class : TEXT
}
entity "purchase「購買」" as purchase {
  * id : INTEGER <<PK>>
  --
  * customer_id : INTEGER <<FK>>
  * product_id : INTEGER <<FK>>
  * purchased_on : TEXT
  * amount : INTEGER
}
customer ||--o{ purchase : customer_id
product ||--o{ purchase : product_id
@enduml
```

- 年代と態度は顧客の列、分類は製品の列、金額と日付は購買の列です。購買の回数と売上の合計は、どの表の列にもありません。購買の行から集計します
- 購買は、顧客と製品の **多対多** を結ぶ表です（第 10 章の中間の表）。ただし、日付と金額という自分の値を持つので、ただのつなぎではなく、1 件ずつの出来事の記録です

購買意思決定プロセスの状態機械図は、遷移の表から **生成した** ものです。

<!-- diagram: ch17-decision -->
```plantuml
@startuml
title 購買意思決定プロセス（第 17 章）
state "NEED_RECOGNITION「問題認識」" as NEED_RECOGNITION
state "INFORMATION_SEARCH「情報探索」" as INFORMATION_SEARCH
state "EVALUATION「代替品の評価」" as EVALUATION
state "PURCHASE「購買決定」" as PURCHASE
state "POST_PURCHASE「購買後の行動」" as POST_PURCHASE
[*] --> NEED_RECOGNITION
NEED_RECOGNITION --> INFORMATION_SEARCH : 情報を集める
INFORMATION_SEARCH --> EVALUATION : 比べる
EVALUATION --> INFORMATION_SEARCH : 情報が足りない
EVALUATION --> PURCHASE : 選んで買う
PURCHASE --> POST_PURCHASE : 使って評価する
@enduml
```

## 17.6 規則で言うと

1. **集計はクエリに、分類の規則はドメインモデルに置く。** クエリは数や割合を求め、名前の付いた区分にするのは関数。境目を 1 か所に保てる
2. **行をまとめるなら `GROUP BY`、行を残して並びの中の位置を求めるならウィンドウ関数。** 採用者区分は「何番目か」と「全体で何人か」の両方が要るので、ウィンドウ関数を使う
3. **集計の値（回数・合計）は列に持たず、出来事の行から求める。** 購買を記録すれば、回数も売上も、どの見方でも集計できる

| 混同しやすい点 | モデルの違い |
| :--- | :--- |
| `COUNT(DISTINCT c.id)` と `COUNT(*)` | 顧客の人数と、購買の件数 |
| `JOIN` と `LEFT JOIN` | 購買のない顧客が消えるか、0 件として残るか |
| 不協和低減型と習慣的な購買行動 | どちらもブランド間の差が小さい。関与が高いか低いかで分かれる |
| 見せかけのロイヤルティと真のロイヤルティ | どちらもくり返し買う。好み（相対的な態度）が高いかで分かれる |

**このモデルが成り立たない場面**: 採用者区分は、最終的に採用する人の **全体** が分かってから決まる区分です。この章は、いま買った 8 人を全体とみています。普及の途中では、これから買う人の数が分からないので、区分は仮のものです。ロイヤルティの「好み」は、この章ではアンケートの 5 段階を 1 つの数で持ちましたが、実際にはほかのブランドと比べた好み（相対的な態度）を測ります。

## 17.7 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、アサエルの 4 類型を 2 × 2 の表に書き、`assael_type` を `match` で書いてください |
| 生成 | 製品の分類（最寄品・買回品・専門品）ごとの購買の件数と売上を、売上の多い順に返す関数 `sales_by_class(connection)` を、テストから書いてください |
| 交互 | 第 5 章の PPM も、この章のロイヤルティも 2 × 2 の分類です。PPM は状態機械で移り変わりを書きました。ロイヤルティの 4 つの状態の間の移り変わりを、1 つ挙げてください。どんな施策で起きますか |
| 図 | 採用者区分の 5 つを、累積の割合の境目とともに、数直線の図（または表）に描いてください。キャズムはどこですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 17.3 の表と、17.4 の `assael_type` のとおりです。`case (True, False)` が不協和低減型です。

    **生成**: 購買と製品を結び、`GROUP BY` で分類ごとにまとめます。共通データでは、買回品（炊飯器とスマート調理鍋の 12 件）が 44 万円で 1 位、専門品（オーブンレンジ 2 件）が 30 万円で 2 位です。件数がいちばん多い最寄品（26 件）は、5 万 1,500 円で 3 位です。

    ```python
    def sales_by_class(connection: sqlite3.Connection) -> list[tuple[str, int, int]]:
        return connection.execute(
            "SELECT d.product_class, COUNT(*), SUM(p.amount)"
            " FROM purchase p JOIN product d ON d.id = p.product_id"
            " GROUP BY d.product_class ORDER BY SUM(p.amount) DESC"
        ).fetchall()


    def test_買回品の売上がいちばん多い(connection: sqlite3.Connection) -> None:
        assert sales_by_class(connection)[0][0] == "買回品"
    ```

    **交互**: 例: 潜在的なロイヤルティ → 真のロイヤルティ。好みは高いのに買う機会がない顧客に、品ぞろえや取扱店を広げると、くり返し買うようになります。逆に、見せかけのロイヤルティ → ロイヤルティなしは、競合がもっと近く・安くなると起きます。

    **図**: 0 ─ 2.5% ─ 16% ─ 50% ─ 84% ─ 100% の 5 つの区間に、革新者・初期採用者・前期多数採用者・後期多数採用者・採用遅滞者を置きます。キャズムは 16% の境目（初期採用者と前期多数採用者の間）です。

## 17.8 振り返り

- 予想の 1 つ目で、人数のいちばん多い年代を、売上も 1 位と答えませんでしたか。何で集計するかを決めてから、セグメントを比べます
- 予想の ER 図で、購買の回数を顧客の列にしませんでしたか。集計の値を列に持つと、購買を足すたびに直す必要があり、ずれます

## 17.9 まとめ

- アサエルの類型とロイヤルティを 2 × 2 の分類に、採用者区分を累積の割合の境目にして、関数で書いた
- 顧客・製品・購買の表を、`GROUP BY`・`CASE`・`LEFT JOIN`・ウィンドウ関数で分析し、集計の結果を分類の関数に渡した
- 購買意思決定プロセスを、第 12 章の状態機械の遷移の表で書いた

第 18 章では、製品を扱います。製品ライフサイクルの段階を状態機械にし、段階ごとの方針を表で引きます。

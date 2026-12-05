---
type: Article
title: "第 8 章: リポジトリ（5 つの競争要因と競争地位）"
description: "5 つの競争要因と競争地位別の戦略をドメインモデルにし、業界のドメインモデルと第 7 章のテーブルをつなぐリポジトリを、typing.Protocol で差し替えられるように作る。"
tags: [article,business-management-theory-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-05T00:00:00Z }
---

# 第 8 章: リポジトリ（5 つの競争要因と競争地位）

## 8.1 この章の地図

第 7 章では、業界をデータベースの表にしました。一方で、第 1 部のように、業界をクラス（ドメインモデル）にすれば、「首位の企業は？」「ハーフィンダール指数は？」をメソッドで聞けます。この 2 つをつなぐのが **リポジトリ** です。リポジトリは、ドメインモデルのオブジェクトを保存し、取り出す窓口です。

リポジトリを使う側のコードは、データがメモリにあるのか、データベースにあるのかを知らずに済みます。この「知らずに済む」形を、Python の **`typing.Protocol`** で書きます。

題材は、業界の構造を分析する **5 つの競争要因** と、業界の中での立場に応じた **競争地位別の戦略** です。

| 項目 | 内容 |
| :--- | :--- |
| 企業経営理論の題材 | 5 つの競争要因、参入障壁、競争地位（リーダー・チャレンジャー・ニッチャー・フォロワー）と戦略の方針 |
| 新しく使う Python | `typing.Protocol`、pytest のフィクスチャ（`@pytest.fixture`）、SQL の `JOIN` |
| 新しく使うモデリング | リポジトリ、インターフェースと実現（クラス図の点線の矢印） |
| 完成形 | `Force`・`FiveForcesAssessment`・`CompetitivePosition`・`classify_position`・`POSITION_POLICY`、`MarketShare`・`Industry`・`IndustryRepository`・`InMemoryIndustryRepository`・`SqliteIndustryRepository`。そのテスト |
| ファイル | 実装: `lib/chapter08/forces.py`・`lib/chapter08/repository.py`／テスト: `test/chapter08/`（自分で書くときは `practice/chapter08/`） |
| 前提 | 第 5 章（`match` で 2 軸を分ける）、第 6 章（集約）、第 7 章（業界の表、`connect`・`load_sample`） |

### 用語とコードの対応

| 企業経営理論の言葉 | 意味 | コードの名前 |
| :--- | :--- | :--- |
| 競争要因 | 業界の収益性を下げる 5 つの力 | `Force` |
| 5 つの競争要因の評価 | 業界ごとに、5 つの力の強さを 1〜5 で評価したもの | `FiveForcesAssessment` |
| 競争地位 | 経営資源の量と質で決まる、業界の中での立場 | `CompetitivePosition`、`classify_position` |
| 戦略の方針 | 競争地位ごとの、基本の打ち手 | `POSITION_POLICY` |
| 業界 | 企業の市場シェアをまとめたもの（集約） | `Industry`、`MarketShare` |
| リポジトリ | 業界を保存し、名前で取り出す窓口 | `IndustryRepository` とその 2 つの実装 |

## 8.2 予想する

架空商事は、家庭用調理家電の業界の 5 つの競争要因を、1（弱い）〜5（強い）で評価しました。新規参入の脅威 2、代替品の脅威 4、買い手の交渉力 4、売り手の交渉力 1、業界内の競争 3 です（数値は架空のものです）。

1. もっとも強い競争要因はどれですか（同点はすべて挙げます）。5 つの評価の合計はいくつですか
2. 業界の 4 社の経営資源は、次のとおりです。それぞれの競争地位と、基本の打ち手は何ですか
    - 架空商事: 量が多く、独自の技術もある
    - A 社: 量は多いが、独自性は低い
    - C 社: 量は少ないが、独自の技術がある
    - D 社: 量が少なく、独自性も低い
3. **図を描く**: 業界（`Industry`）と市場シェア（`MarketShare`）、そして業界のリポジトリのクラス図を描いてください。リポジトリは「名前で取り出す」「保存する」の 2 つの操作を持つインターフェースで、メモリに置く実装と SQLite に置く実装の 2 つがあります

クラス図の枠の例です。`interface` がインターフェース、点線の白い三角の矢印が「インターフェースを実現する」です。

<!-- diagram: manual -->
```plantuml
@startuml
hide empty members
interface "?「?のリポジトリ」" as R {
  + ?(?): ?
}
class "?" as A
R <|.. A
@enduml
```

## 8.3 競争要因と競争地位の考え方

### 5 つの競争要因

ポーターの **5 つの競争要因** は、業界の収益性を決める 5 つの力です。力が強いほど、業界の企業は利益を出しにくくなります。

| 競争要因 | 力が強いのは、たとえば |
| :--- | :--- |
| 新規参入の脅威 | 参入障壁（規模の経済、製品の差別化、必要な資金、流通経路の確保、規制など）が低いとき |
| 代替品の脅威 | 同じ欲求を、別の種類の製品で満たせるとき（調理家電に対する、外食や調理済みの食品） |
| 買い手の交渉力 | 買い手が大きく、少数で、ほかの売り手に乗り換えやすいとき |
| 売り手の交渉力 | 部品や原料の売り手が少数で、代わりが見つけにくいとき |
| 業界内の競争 | 競合が多く、規模が同じくらいで、市場の成長が遅いとき |

5 つの力を評価すると、「この業界のどこから利益が奪われているか」が分かります。この章では、評価を 1〜5 の整数にし、もっとも強い要因と、5 つの合計（競争の圧力）を求めます。1〜5 の評価と合計は、**この記事の簡単な定義** です。

### 競争地位

コトラーの **競争地位** は、業界の中での立場を、経営資源の **量**（多いか少ないか）と **質**（独自性が高いか低いか）の 2 軸で 4 つに分けます。

| | 質が高い | 質が高くない |
| :--- | :--- | :--- |
| 量が多い | リーダー | チャレンジャー |
| 量が少ない | ニッチャー | フォロワー |

| 競争地位 | 戦略の方針 |
| :--- | :--- |
| リーダー | 市場全体を広げ、全方位でシェアを守る |
| チャレンジャー | リーダーと違う価値で、シェアを奪う |
| ニッチャー | 特定の市場に集中し、その中で首位になる |
| フォロワー | 上位の企業に学び、費用を抑えて利益を出す |

第 5 章の PPM と同じく、2 軸で 4 つに分ける枠組みです。同じ書き方（軸ごとに 2 値にしてから `match`）で書きます。

### リポジトリ

第 7 章の表は、業界と企業と市場シェアに分かれていました。一方、「首位の企業」や「ハーフィンダール指数」を考えるときは、**1 つの業界と、その中のすべての市場シェア** をひとまとまり（集約）として扱いたくなります。

**リポジトリ** は、集約を丸ごと保存し、丸ごと取り出す窓口です。表への分け方や SQL は、リポジトリの中に閉じ込めます。使う側は、「業界を名前で取り出す」「業界を保存する」という操作だけを知ります。

## 8.4 ドメインモデル

### Red: 5 つの競争要因の評価

`practice/chapter08/` を作り、`practice/chapter08/test_forces.py` に次の内容を書きます。

<!-- replay: set practice/chapter08/test_forces.py -->
```python
import dataclasses

import pytest

from practice.chapter08.forces import FiveForcesAssessment, Force


RATINGS = {
    Force.NEW_ENTRANTS: 2,
    Force.SUBSTITUTES: 4,
    Force.BUYERS: 4,
    Force.SUPPLIERS: 1,
    Force.RIVALRY: 3,
}


def test_もっとも強い競争要因を定義の順に返す() -> None:
    assessment = FiveForcesAssessment("家庭用調理家電", RATINGS)
    assert assessment.strongest() == [Force.SUBSTITUTES, Force.BUYERS]


def test_競争の圧力は5つの評価の合計() -> None:
    assert FiveForcesAssessment("家庭用調理家電", RATINGS).pressure() == 14


def test_5つの競争要因をすべて評価する() -> None:
    ratings = dict.fromkeys(list(Force)[:4], 3)
    with pytest.raises(ValueError, match="5 つの競争要因をすべて評価する"):
        FiveForcesAssessment("家庭用調理家電", ratings)


def test_評価は1以上5以下() -> None:
    FiveForcesAssessment("低い", dict.fromkeys(Force, 1))
    FiveForcesAssessment("高い", dict.fromkeys(Force, 5))
    with pytest.raises(ValueError, match="評価は 1 以上 5 以下"):
        FiveForcesAssessment("家庭用調理家電", RATINGS | {Force.BUYERS: 0})
    with pytest.raises(ValueError, match="評価は 1 以上 5 以下"):
        FiveForcesAssessment("家庭用調理家電", RATINGS | {Force.BUYERS: 6})


def test_評価は作った後で変えられない() -> None:
    assessment = FiveForcesAssessment("家庭用調理家電", RATINGS)
    with pytest.raises(dataclasses.FrozenInstanceError):
        assessment.industry = "業務用厨房機器"  # type: ignore[misc]
```

- `RATINGS | {Force.BUYERS: 0}` は、辞書 `RATINGS` の買い手の交渉力だけを 0 に置き換えた、新しい辞書です（`|` は辞書を合わせます。`RATINGS` は変わりません）
- `list(Force)[:4]` は、列挙型の値を定義の順に並べて、先頭の 4 つを取り出します。業界内の競争の評価がない辞書になります

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter08.forces'
```

### Green: 評価を値オブジェクトにする

`practice/chapter08/forces.py` を作ります。

<!-- replay: set practice/chapter08/forces.py -->
```python
from collections.abc import Mapping
from dataclasses import dataclass
from enum import Enum


class Force(Enum):
    """競争要因"""

    NEW_ENTRANTS = "新規参入の脅威"
    SUBSTITUTES = "代替品の脅威"
    BUYERS = "買い手の交渉力"
    SUPPLIERS = "売り手の交渉力"
    RIVALRY = "業界内の競争"


@dataclass(frozen=True)
class FiveForcesAssessment:
    """5 つの競争要因の評価"""

    industry: str
    ratings: Mapping[Force, int]

    def __post_init__(self) -> None:
        if set(self.ratings) != set(Force):
            raise ValueError("5 つの競争要因をすべて評価する")
        if any(not 1 <= rating <= 5 for rating in self.ratings.values()):
            raise ValueError("評価は 1 以上 5 以下でなければならない")

    def strongest(self) -> list[Force]:
        top = max(self.ratings.values())
        return [force for force in Force if self.ratings[force] == top]

    def pressure(self) -> int:
        return sum(self.ratings.values())
```

<!-- replay: run -->
```text
5 passed
```

- `ratings: Mapping[Force, int]` は、「競争要因をキー、整数を値とする辞書のようなもの」の型です。`Mapping` は、読むだけの辞書を表します
- `set(self.ratings) != set(Force)` は、辞書のキーの集合と、5 つの競争要因の集合が違う、です。足りなくても、余分でも、エラーにします
- `not 1 <= rating <= 5` は、「1 以上 5 以下ではない」です。Python では、比較を `1 <= x <= 5` のように続けて書けます
- `strongest` は、最大の評価を求めてから、その評価の要因を、`Force` の定義の順に集めます。辞書の順ではなく定義の順にしたので、結果の順が、評価を書いた順に左右されません

### 競争地位

競争地位は、第 5 章の PPM と同じ形の 2 軸の分類です。完成形 `lib/chapter08/forces.py` の末尾を読んでください。

```python
def classify_position(
    large_resources: bool, unique_resources: bool
) -> CompetitivePosition:
    """経営資源の量（多いか）と質（独自性が高いか）で、競争地位を決める。"""
    match (large_resources, unique_resources):
        case (True, True):
            return CompetitivePosition.LEADER
        case (True, False):
            return CompetitivePosition.CHALLENGER
        case (False, True):
            return CompetitivePosition.NICHER
        case _:
            return CompetitivePosition.FOLLOWER


POSITION_POLICY = {
    CompetitivePosition.LEADER: "市場全体を広げ、全方位でシェアを守る",
    CompetitivePosition.CHALLENGER: "リーダーと違う価値で、シェアを奪う",
    CompetitivePosition.NICHER: "特定の市場に集中し、その中で首位になる",
    CompetitivePosition.FOLLOWER: "上位の企業に学び、費用を抑えて利益を出す",
}
```

テスト（`test/chapter08/test_forces.py`）は、4 つのセルを 1 つずつ確かめるものと、方針の辞書のキーが 4 つの競争地位とちょうど同じかを確かめるものです。後者は、競争地位を増やしたのに方針を書き忘れると、失敗します。第 5 章と同じ形なので、`practice/` では書かずに先へ進みます（書いてみたい人は、第 5 章の手順をまねてください）。

### 業界の集約

業界は、名前と、市場シェアの並びを持つ集約です。ハーフィンダール指数は、第 7 章の関数を使います。`practice/chapter08/test_repository.py` を作ります。

<!-- replay: set practice/chapter08/test_repository.py -->
```python
import dataclasses

import pytest

from practice.chapter08.repository import Industry, MarketShare


KITCHEN = Industry(
    "家庭用調理家電",
    (MarketShare("架空商事", 30), MarketShare("A社", 25), MarketShare("B社", 20)),
)


def test_業界のハーフィンダール指数はシェアから求める() -> None:
    assert KITCHEN.hhi() == 900 + 625 + 400


def test_シェアがもっとも大きい企業が首位() -> None:
    industry = Industry("業界", (MarketShare("A社", 20), MarketShare("B社", 35)))
    assert industry.leader() == "B社"


def test_業界と市場シェアは作った後で変えられない() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        KITCHEN.name = "業務用厨房機器"  # type: ignore[misc]
    with pytest.raises(dataclasses.FrozenInstanceError):
        KITCHEN.shares[0].share = 50  # type: ignore[misc]
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter08.repository'
```

`practice/chapter08/repository.py` を作ります。

<!-- replay: set practice/chapter08/repository.py -->
```python
from dataclasses import dataclass

from lib.chapter07.industry import herfindahl_index


@dataclass(frozen=True)
class MarketShare:
    """市場シェア"""

    company: str
    share: float


@dataclass(frozen=True)
class Industry:
    """業界"""

    name: str
    shares: tuple[MarketShare, ...]

    def hhi(self) -> float:
        return herfindahl_index([s.share for s in self.shares])

    def leader(self) -> str:
        return max(self.shares, key=lambda s: s.share).company
```

<!-- replay: run -->
```text
8 passed
```

`max(self.shares, key=lambda s: s.share)` は、シェアがもっとも大きい `MarketShare` を返します。`key=` に、比べる値を取り出す関数を渡します。`lambda s: s.share` は、「`s` を受け取って `s.share` を返す」小さな関数です。

## 8.5 データモデル

### Protocol を動かす

**`typing.Protocol`** は、「この名前のメソッドを持つもの」という約束（インターフェース）を、型として書く道具です。

```python
from typing import Protocol


class Greeter(Protocol):
    def greet(self, name: str) -> str: ...


class Japanese(Greeter):
    def greet(self, name: str) -> str:
        return f"こんにちは、{name}さん"


def welcome(greeter: Greeter) -> None:
    print(greeter.greet("架空"))


welcome(Japanese())
```

```text
こんにちは、架空さん
```

- `class Greeter(Protocol):` の中の `...` は、「中身は書かない」です。`Greeter` は、`greet` という操作を持つ、という約束だけを表します
- `class Japanese(Greeter):` は、「`Japanese` は `Greeter` の約束を守る」と宣言します。メソッドの名前や型を間違えると、型の検査（mypy）が教えてくれます
- `welcome` は、`Greeter` の約束だけを使います。同じ約束を守る別のクラス（英語であいさつする、など）を作れば、`welcome` を変えずに渡せます

Protocol は、宣言しなくても、同じメソッドを持っていれば約束を守っているとみなされます。この連載では、どのクラスがどの約束を守るのかを図とコードで追えるように、`(Greeter)` のように明示します。

### Red: 2 つの実装に同じテストを流す

リポジトリのテストを書きます。同じテストを、メモリの実装と SQLite の実装の **両方** に流したいので、pytest の **フィクスチャ** を使います。`import` の行を書き換えて、テストを足します。

<!-- replay: imports practice/chapter08/test_repository.py -->
```python
import dataclasses

import pytest

from lib.chapter07.industry import connect, load_sample
from practice.chapter08.repository import (
    Industry,
    IndustryRepository,
    InMemoryIndustryRepository,
    MarketShare,
    SqliteIndustryRepository,
)
```

<!-- replay: add practice/chapter08/test_repository.py -->
```python
@pytest.fixture(params=["メモリ", "SQLite"])
def repository(request: pytest.FixtureRequest) -> IndustryRepository:
    if request.param == "メモリ":
        return InMemoryIndustryRepository()
    return SqliteIndustryRepository(connect())


def test_保存した業界を名前で取り出せる(repository: IndustryRepository) -> None:
    repository.save(KITCHEN)
    assert repository.find("家庭用調理家電") == KITCHEN


def test_ない業界は取り出せない(repository: IndustryRepository) -> None:
    with pytest.raises(LookupError, match="業界 宇宙旅行 はない"):
        repository.find("宇宙旅行")


def test_同じ名前の業界を保存すると置き換わる(repository: IndustryRepository) -> None:
    repository.save(KITCHEN)
    changed = Industry("家庭用調理家電", (MarketShare("A社", 40),))
    repository.save(changed)
    assert repository.find("家庭用調理家電") == changed


def test_共通データの業界をSQLiteから取り出せる() -> None:
    connection = connect()
    load_sample(connection)
    industry = SqliteIndustryRepository(connection).find("家庭用調理家電")
    assert industry.leader() == "架空商事"
    assert industry.hhi() == 2250
```

- `@pytest.fixture(params=[...])` を付けた関数 `repository` は、テストの準備をするフィクスチャです。テストの引数に `repository` と書くと、pytest がこの関数を呼び、戻り値を渡します
- `params` に 2 つの値を書いたので、`repository` を使うテストは、`request.param` が `"メモリ"` のときと `"SQLite"` のときの、2 回ずつ実行されます

<!-- replay: run -->
```text
ImportError: cannot import name 'IndustryRepository'
```

### Green: メモリの実装

先に、約束と、メモリの実装を書きます。`import` の行を書き換えて、末尾に足します。

<!-- replay: imports practice/chapter08/repository.py -->
```python
import sqlite3
from dataclasses import dataclass
from typing import Protocol

from lib.chapter07.industry import herfindahl_index
```

<!-- replay: add practice/chapter08/repository.py -->
```python
class IndustryRepository(Protocol):
    """業界のリポジトリ"""

    def find(self, name: str) -> Industry: ...

    def save(self, industry: Industry) -> None: ...


class InMemoryIndustryRepository(IndustryRepository):
    """業界のリポジトリ（メモリ）"""

    def __init__(self) -> None:
        self._industries: dict[str, Industry] = {}

    def find(self, name: str) -> Industry:
        if name not in self._industries:
            raise LookupError(f"業界 {name} はない")
        return self._industries[name]

    def save(self, industry: Industry) -> None:
        self._industries[industry.name] = industry
```

<!-- replay: run -->
```text
ImportError: cannot import name 'SqliteIndustryRepository'
```

テストのファイルが、まだない `SqliteIndustryRepository` を読み込むので、まだ失敗します。メモリの実装は、業界の名前をキーにした辞書に、業界を丸ごと入れるだけです。ない名前は `LookupError`（探しても見つからないときのエラー）にします。

### Green: SQLite の実装

SQLite の実装は、第 7 章の 3 つの表から、業界を **組み立て** ます。末尾に足します。

<!-- replay: add practice/chapter08/repository.py -->
```python
FIND_SHARES = """
SELECT company.name, market_share.share
FROM industry
JOIN market_share ON market_share.industry_id = industry.id
JOIN company ON company.id = market_share.company_id
WHERE industry.name = ?
ORDER BY market_share.share DESC, company.name
"""


class SqliteIndustryRepository(IndustryRepository):
    """業界のリポジトリ（SQLite）"""

    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection

    def find(self, name: str) -> Industry:
        rows = self._connection.execute(FIND_SHARES, (name,)).fetchall()
        if not rows:
            raise LookupError(f"業界 {name} はない")
        return Industry(name, tuple(MarketShare(c, s) for c, s in rows))

    def save(self, industry: Industry) -> None:
        db = self._connection
        db.execute("INSERT OR IGNORE INTO industry (name) VALUES (?)", (industry.name,))
        (industry_id,) = db.execute(
            "SELECT id FROM industry WHERE name = ?", (industry.name,)
        ).fetchone()
        db.execute("DELETE FROM market_share WHERE industry_id = ?", (industry_id,))
        for s in industry.shares:
            db.execute("INSERT OR IGNORE INTO company (name) VALUES (?)", (s.company,))
            db.execute(
                "INSERT INTO market_share (industry_id, company_id, share)"
                " SELECT ?, id, ? FROM company WHERE name = ?",
                (industry_id, s.share, s.company),
            )
```

<!-- replay: run -->
```text
15 passed
```

- `FIND_SHARES` の **`JOIN`** は、表どうしを、列の値が等しい行でつなぎます。`JOIN market_share ON market_share.industry_id = industry.id` は、「業界の行に、その業界の市場シェアの行をつなぐ」です。続けて企業の表をつなぐと、1 行に「企業の名前とシェア」がそろいます
- `ORDER BY market_share.share DESC, company.name` は、シェアの大きい順（`DESC`）、同じなら名前の順に並べます。取り出すたびに順が変わらないようにします
- `save` は、業界と企業を、名前がなければ足し（`INSERT OR IGNORE`）、その業界の市場シェアをいったん消して（`DELETE`）、入れ直します。集約を **丸ごと置き換える** ので、「同じ名前の業界を保存すると置き換わる」のテストが、メモリの実装と同じように通ります

メモリの実装と SQLite の実装は、中身がまったく違います。それでも、同じ 3 つのテストが両方で通ります。これが、約束（Protocol）でつなぐ利点です。

### Refactor: 完成した実装

完成形 `lib/chapter08/forces.py`・`lib/chapter08/repository.py` と見比べてください。章全体のテストは、`practice/` で書かなかった競争地位の 5 件を含めて、次のとおりです。

```bash
uv run pytest test/chapter08
```

```text
20 passed
```

### 予想の答え合わせ

数値の問いを確かめます。次の内容を `practice/chapter08/answer.py` に保存して、`uv run python -m practice.chapter08.answer` で実行します。

```python
from lib.chapter07.industry import connect, load_sample
from lib.chapter08.forces import (
    POSITION_POLICY,
    FiveForcesAssessment,
    Force,
    classify_position,
)
from lib.chapter08.repository import SqliteIndustryRepository

ratings = dict(zip(Force, [2, 4, 4, 1, 3]))
assessment = FiveForcesAssessment("家庭用調理家電", ratings)
print([force.value for force in assessment.strongest()], assessment.pressure())
companies = [
    ("架空商事", True, True),
    ("A社", True, False),
    ("C社", False, True),
    ("D社", False, False),
]
for name, large, unique in companies:
    position = classify_position(large, unique)
    print(name, position.value, POSITION_POLICY[position])
connection = connect()
load_sample(connection)
industry = SqliteIndustryRepository(connection).find("家庭用調理家電")
print(industry.leader(), industry.hhi())
```

```text
['代替品の脅威', '買い手の交渉力'] 14
架空商事 リーダー 市場全体を広げ、全方位でシェアを守る
A社 チャレンジャー リーダーと違う価値で、シェアを奪う
C社 ニッチャー 特定の市場に集中し、その中で首位になる
D社 フォロワー 上位の企業に学び、費用を抑えて利益を出す
架空商事 2250.0
```

- `dict(zip(Force, [2, 4, 4, 1, 3]))` は、5 つの競争要因を定義の順に、評価と組にした辞書です
- 1 つ目の問い: 代替品の脅威と買い手の交渉力が、ともに 4 で、もっとも強い要因です。合計は 14 です。架空商事は、外食や調理済みの食品と比べたときの価値と、量販店との交渉に、手を打つ必要があります
- 2 つ目の問い: 4 社は、4 つの競争地位に 1 社ずつ入ります
- 最後の行は、第 7 章の共通データを、リポジトリから `Industry` として取り出した結果です。表から組み立てた業界に、メソッドで首位とハーフィンダール指数を聞けます

クラス図は、実装から **生成した** ものです。手で描いた図と見比べてください。

<!-- diagram: ch08-repository -->
```plantuml
@startuml
title 業界とリポジトリ（第 8 章）
hide empty members
class "Industry「業界」" as Industry {
  + name: str
  + hhi(): float
  + leader(): str
}
class "MarketShare「市場シェア」" as MarketShare {
  + company: str
  + share: float
}
interface "IndustryRepository「業界のリポジトリ」" as IndustryRepository {
  + find(name: str): Industry
  + save(industry: Industry): None
}
class "InMemoryIndustryRepository「業界のリポジトリ（メモリ）」" as InMemoryIndustryRepository {
  + find(name: str): Industry
  + save(industry: Industry): None
}
class "SqliteIndustryRepository「業界のリポジトリ（SQLite）」" as SqliteIndustryRepository {
  + find(name: str): Industry
  + save(industry: Industry): None
}
Industry --> "*" MarketShare : shares
IndustryRepository <|.. InMemoryIndustryRepository
IndustryRepository <|.. SqliteIndustryRepository
@enduml
```

見比べる観点です。

- **インターフェースと実現**: `IndustryRepository` は `interface` の箱で、2 つの実装から点線の白い三角の矢印が向かいます。矢印は「約束を守る側」から「約束」へ向かいます
- **集約の中身**: `Industry` から `MarketShare` へ、多重度 `*` の関連があります。リポジトリは、業界を `MarketShare` ごと保存し、取り出します。`MarketShare` だけを保存する操作はありません
- **リポジトリと業界の関係**: リポジトリの操作の引数と戻り値に、`Industry` が出てきます。リポジトリは業界を「持つ」のではなく「出し入れする」ので、関連の線ではなく、操作の型として現れます

## 8.6 規則で言うと

1. **集約は、リポジトリで丸ごと出し入れする。** 表への分け方と SQL は、リポジトリの中に閉じ込める
2. **リポジトリの約束を Protocol で書き、実装を差し替えられるようにする。** テストは約束に向けて書き、すべての実装に流す
3. **2 軸の分類は、どの枠組みでも同じ形で書く。** PPM（第 5 章）と競争地位は、軸が違うだけ

| 混同しやすい点 | モデルの違い |
| :--- | :--- |
| チャレンジャーとニッチャー | 2 軸のどちらが「高い」か。チャレンジャーは量が多く質が高くない、ニッチャーは量が少なく質が高い |
| 新規参入の脅威と業界内の競争 | 新規参入は業界の外から入ってくる企業の力、業界内の競争はすでにいる企業どうしの力 |
| リポジトリとテーブル | テーブルは表 1 つ、リポジトリは集約 1 つ（複数の表にまたがる）を単位にする |

**このモデルが成り立たない場面**: 5 つの競争要因の評価は、評価する人の判断です。1〜5 の数値を足した合計は目安で、要因どうしの重みの違い（ある業界では買い手の力が決定的、など）を表しません。また、競争地位の 2 軸の「多い・高い」も、判断を `bool` にしたものです。判断の根拠（何をもって独自性が高いとしたか）は、別に記録しておく必要があります。

## 8.7 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、`IndustryRepository` と `InMemoryIndustryRepository` を書いてください |
| 生成 | 業界の名前の一覧を返す操作 `names() -> list[str]` を、メモリの実装に足してください。名前の順に並べます |
| 交互 | 第 6 章の `Portfolio`（事業ポートフォリオ）も集約でした。事業ポートフォリオのリポジトリを作るとき、`Business` だけを保存する操作を作らないのは、なぜでしょうか |
| 図 | 5 つの競争要因の評価（`FiveForcesAssessment`）を保存する表を、ER 図に描いてください。業界ごとに、5 つの要因の評価を 1 行ずつ持ちます |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 約束（`Protocol`）の 2 つの操作の名前と型が、実装と一致しているか、実装が `(IndustryRepository)` を明示しているかを確かめてください。

    **生成**: 辞書のキーを並べ替えます。約束にも足すなら、SQLite の実装にも足す必要があります。

    ```python
    class NamedRepository(InMemoryIndustryRepository):
        def names(self) -> list[str]:
            return sorted(self._industries)


    def test_業界の名前を名前の順に返す() -> None:
        repository = NamedRepository()
        repository.save(Industry("業務用厨房機器", ()))
        repository.save(Industry("家庭用調理家電", ()))
        assert repository.names() == ["家庭用調理家電", "業務用厨房機器"]
    ```

    **交互**: `Business` だけを保存すると、事業の番号が重ならない、という規則（第 6 章）を、集約の根（`Portfolio`）が確かめないまま変えられてしまいます。集約は、規則を守る単位なので、丸ごと出し入れします。

    **図**: 業界と競争要因の組が主キーで、評価に `CHECK` を付けます。

    <!-- diagram: manual -->
    ```plantuml
    @startuml
    hide circle
    entity "industry「業界」" as industry {
      * id : INTEGER <<PK>>
      --
      * name : TEXT
    }
    entity "force_rating「競争要因の評価」" as force_rating {
      * industry_id : INTEGER <<PK>> <<FK>>
      * force : TEXT <<PK>>
      --
      * rating : INTEGER
    }
    industry ||--o{ force_rating : industry_id
    @enduml
    ```

## 8.8 振り返り

- 予想のクラス図で、リポジトリと業界を、関連の線で結びませんでしたか。リポジトリは業界を「持つ」ものでしょうか

## 8.9 まとめ

- 5 つの競争要因の評価を値オブジェクトにし、競争地位を 2 軸の `match` で分けた
- 業界を集約にし、Protocol で約束したリポジトリを、メモリと SQLite の 2 つで実装した
- フィクスチャで同じテストを両方の実装に流し、`JOIN` で 3 つの表から業界を組み立てた

第 9 章では、表の分け方の規則である **正規化** と、表に持たずに計算で求める **導出属性** を学び、価値連鎖のマージンを SQL で求めます。

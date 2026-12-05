---
type: Article
title: "第 20 章: 総合（プロモーションと顧客の価値）"
description: "プロモーション・ミックスのプッシュとプル、広告の延べ視聴率（GRP）、顧客生涯価値（LTV）を関数で書き、購買の表から RFM 分析の点をクエリで求める。連載で作ったテーブルを 1 枚の ER 図に、章のつながりをパッケージ図にまとめる。第 5 部の到達チェックと、連載の総まとめ。"
tags: [article,business-management-theory-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-05T00:00:00Z }
---

# 第 20 章: 総合（プロモーションと顧客の価値）

## 20.1 この章の地図

4P の最後は、**プロモーション**（Promotion）です。そして、マーケティングの目的は、1 回売ることではなく、顧客と長く付き合うことに移っています。この章では、プロモーションの選び方と広告の量を関数で書き、第 17 章の購買の表から **RFM 分析** で顧客に点を付け、**顧客生涯価値（LTV）** を計算します。

この章は、連載の総まとめでもあります。新しい道具は使いません。これまでの道具（列挙型・表で引く方針・`CASE` のクエリ・境界値のテスト・値オブジェクト）を組み合わせます。最後に、連載で作ったテーブルを 1 枚の ER 図に、章のつながりを 1 枚のパッケージ図にして、**ドメインモデルとデータモデルを往復** して見ます。

| 項目 | 内容 |
| :--- | :--- |
| 企業経営理論の題材 | プロモーション・ミックス（広告・パブリシティ・人的販売・販売促進）、プッシュ戦略とプル戦略、広告のリーチ・フリークエンシー・GRP、RFM 分析、顧客生涯価値、サービスの 4 つの特性と 7P |
| 新しく使う Python | 新出なし（総合） |
| 新しく使うモデリング | 総合（ドメインモデルとデータモデルの往復）、連載全体の ER 図とパッケージ図 |
| 完成形 | `PromotionStrategy`・`PromotionTool`・`promotion_strategy`・`PROMOTION_TOOLS`・`gross_rating_points`・`lifetime_value`、`RfmScore`・`RFM_QUERY`・`rfm_scores`。そのテスト |
| ファイル | 実装: `lib/chapter20/promotion.py`・`lib/chapter20/rfm.py`／テスト: `test/chapter20/`（自分で書くときは `practice/chapter20/`） |
| 前提 | 第 15 章（境界値）、第 17 章（顧客と購買の表、`CASE`）、第 18 章（状態をキーにした表） |

### 用語とコードの対応

| 企業経営理論の言葉 | 意味 | コードの名前 |
| :--- | :--- | :--- |
| プロモーション・ミックス | 広告・パブリシティ・人的販売・販売促進の組み合わせ | `PromotionTool` |
| プッシュ戦略・プル戦略 | 流通に働きかけて押し出すか、消費者に働きかけて引き寄せるか | `PromotionStrategy`、`promotion_strategy`、`PROMOTION_TOOLS` |
| リーチ・フリークエンシー・GRP | 広告に 1 回以上接した人の割合、平均の接触回数、その積（延べ視聴率） | `gross_rating_points` |
| RFM 分析 | 最新の購買からの日数（Recency）・回数（Frequency）・金額（Monetary）で顧客に点を付ける | `RfmScore`、`rfm_scores` |
| 顧客生涯価値（LTV） | 1 人の顧客が、付き合いの全期間にもたらす利益の、今の価値 | `lifetime_value` |

## 20.2 予想する

1. 第 17 章で、顧客 1 は「真のロイヤルティ」でした（好みが 5、購買 6 回）。2026 年 12 月 1 日の時点で RFM 分析をすると、顧客 1 は 12 人の中で合計点の 1 位ですか
2. 1 年の利益が 1 万円の顧客が、毎年 50% の確率で付き合いを続けます。割引を考えないと、3 年の顧客生涯価値はいくらですか
3. 広告が、対象の 60% の人に届き（リーチ）、届いた人は平均 3 回見ました（フリークエンシー）。GRP はいくつですか
4. **図を描く**: 連載で作ったテーブル（業界・企業・市場シェア・事業・組織単位・社員・職位の履歴・勤務の記録・顧客・製品・購買）を、1 枚の ER 図に描いてください。外部キーでつながるかたまりは、いくつに分かれますか

## 20.3 プロモーションと顧客の価値の考え方

### プロモーション・ミックスとプッシュ・プル

| 手段 | 内容 | 費用 |
| :--- | :--- | :--- |
| 広告 | 費用を払って、媒体で多くの人に伝える | 有料 |
| パブリシティ | 報道（記事・ニュース）として取り上げてもらう | 無料（内容は統制できない） |
| 人的販売 | 販売員が、顧客や流通業者に直接説明する | 有料 |
| 販売促進 | 値引き・試供品・景品・店頭の陳列など、短期の購買を後押しする | 有料 |

**プッシュ戦略** は、メーカーが卸・小売に働きかけ（人的販売・流通向けの販売促進）、製品を消費者へ押し出します。店で比べて決める製品に向きます。**プル戦略** は、メーカーが消費者に働きかけ（広告・パブリシティ）、消費者が店で指名して買うように引き寄せます。店に来る前にブランドを決める製品に向きます。この記事は、この 1 つの条件で戦略を決めます。

広告の量は、**リーチ**（1 回以上接した人の割合）と **フリークエンシー**（接した人の平均の接触回数）で測ります。その積が **GRP**（延べ視聴率）です。同じ GRP でも、多くの人に少しずつ届けるか、少ない人に何度も届けるかを選べます。

### RFM 分析と顧客生涯価値

**RFM 分析** は、購買の記録から、顧客ごとに 3 つの値を求めて点を付けます。最新の購買から日が浅いほど（R）、回数が多いほど（F）、金額が多いほど（M）、よい顧客とみます。この記事は、それぞれを 1〜3 点にし、区切りは次のとおりとします（この記事の決め方で、引数で変えられます）。

| 値 | 3 点 | 2 点 | 1 点 |
| :--- | :--- | :--- | :--- |
| R（最新の購買からの日数） | 90 日以内 | 365 日以内 | それより前 |
| F（購買の回数） | 5 回以上 | 3 回以上 | それより少ない |
| M（購買の金額の合計） | 10 万円以上 | 3 万円以上 | それより少ない |

**顧客生涯価値（LTV）** は、1 人の顧客との付き合いの全期間の利益です。この記事は、毎年の利益に、その年まで付き合いが続く確率（継続率の年数乗）を掛け、将来のお金を今の価値に直す割引（$(1 + 割引率)$ の年数乗で割る）をして足します。

$$LTV = \sum_{t=0}^{年数 - 1} \frac{1 年の利益 \times 継続率^{t}}{(1 + 割引率)^{t}}$$

新しい顧客を得る費用は、今の顧客を保つ費用より高いとされます。LTV が、1 人の顧客を得るのにかけてよい費用の目安になります。

### サービスの 4 つの特性と 7P

サービスには、製品と違う 4 つの特性があります。**無形性**（形がなく、買う前に確かめにくい）、**不可分性**（生産と消費が同時で、切り離せない）、**変動性**（提供する人や時によって品質が変わる）、**消滅性**（作り置きができない）です。そのため、4P に **人**（People）、**プロセス**（Process）、**物的証拠**（Physical evidence、店舗の内装や制服など、品質を目に見えるようにするもの）を足した **7P** で考えます。この章では、サービスは表の整理だけにして、モデルにはしません。

出典（2026 年 12 月 5 日に確認）: GRP がリーチとフリークエンシーの積であることは、広告の用語の解説で確かめました。URL は、執筆計画の判断の記録に残しています。

## 20.4 プロモーションと顧客生涯価値

### Red: GRP と LTV のテストを書く

`practice/chapter20/` を作り、`practice/chapter20/test_promotion.py` に次の内容を書きます。

<!-- replay: set practice/chapter20/test_promotion.py -->
```python
import pytest

from practice.chapter20.promotion import (
    PROMOTION_TOOLS,
    PromotionStrategy,
    PromotionTool,
    gross_rating_points,
    lifetime_value,
    promotion_strategy,
)


def test_店に来る前にブランドを決める製品はプル() -> None:
    assert promotion_strategy(chosen_before_store=True) is PromotionStrategy.PULL
    assert promotion_strategy(chosen_before_store=False) is PromotionStrategy.PUSH


def test_プッシュは流通への働きかけプルは消費者への働きかけ() -> None:
    assert PROMOTION_TOOLS[PromotionStrategy.PUSH][0] is PromotionTool.PERSONAL_SELLING
    assert PROMOTION_TOOLS[PromotionStrategy.PULL][0] is PromotionTool.ADVERTISING
    used = {tool for tools in PROMOTION_TOOLS.values() for tool in tools}
    assert used == set(PromotionTool)


def test_GRPはリーチとフリークエンシーの積() -> None:
    assert gross_rating_points(reach_percent=60, frequency=3) == 180
    assert gross_rating_points(reach_percent=45.5, frequency=2.5) == pytest.approx(
        113.75
    )


def test_LTVは続く確率と割引を掛けた利益の合計() -> None:
    # 1 年目 10,000、2 年目 5,000、3 年目 2,500
    assert lifetime_value(10_000, retention=0.5, discount=0, years=3) == 17_500
    # 割引率 10%: 10,000 + 10,000 / 1.1
    assert lifetime_value(10_000, retention=1, discount=0.1, years=2) == (
        pytest.approx(19_090.909, abs=0.001)
    )
    assert lifetime_value(10_000, retention=1, discount=0, years=1) == 10_000


def test_LTVの引数の範囲() -> None:
    with pytest.raises(ValueError, match="継続率"):
        lifetime_value(10_000, retention=1.1, discount=0, years=3)
    with pytest.raises(ValueError, match="継続率"):
        lifetime_value(10_000, retention=-0.1, discount=0, years=3)
    with pytest.raises(ValueError, match="割引率"):
        lifetime_value(10_000, retention=0.5, discount=-0.1, years=3)
    with pytest.raises(ValueError, match="年数"):
        lifetime_value(10_000, retention=0.5, discount=0, years=0)
    assert lifetime_value(10_000, retention=0, discount=0, years=3) == 10_000
```

- プッシュとプルの手段のテストは、2 つの戦略の手段を合わせると、4 つの手段が **すべて** 使われていることを確かめます。どちらにも入らない手段があれば落ちます
- LTV のテストは、割引なし（暗算できる値）と、割引率 10%（割り切れない値）を並べます。継続率 0 なら、1 年目の利益だけが残ります

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter20.promotion'
```

### Green: 表で引く手段と、和の式

`practice/chapter20/promotion.py` を作ります。

<!-- replay: set practice/chapter20/promotion.py -->
```python
from enum import Enum


class PromotionStrategy(Enum):
    """プロモーションの戦略"""

    PUSH = "プッシュ戦略"
    PULL = "プル戦略"


class PromotionTool(Enum):
    """プロモーション・ミックスの手段"""

    ADVERTISING = "広告"
    PUBLICITY = "パブリシティ"
    PERSONAL_SELLING = "人的販売"
    SALES_PROMOTION = "販売促進"


def promotion_strategy(chosen_before_store: bool) -> PromotionStrategy:
    """店に来る前にブランドを決める製品はプル、店で決める製品はプッシュ。"""
    return PromotionStrategy.PULL if chosen_before_store else PromotionStrategy.PUSH


PROMOTION_TOOLS = {
    PromotionStrategy.PUSH: (
        PromotionTool.PERSONAL_SELLING,
        PromotionTool.SALES_PROMOTION,
    ),
    PromotionStrategy.PULL: (PromotionTool.ADVERTISING, PromotionTool.PUBLICITY),
}


def gross_rating_points(reach_percent: float, frequency: float) -> float:
    """延べ視聴率（GRP）= リーチ（%）× フリークエンシー（平均の接触回数）。"""
    if not 0 <= reach_percent <= 100:
        raise ValueError("リーチは 0 以上 100 以下の %")
    if frequency < 0:
        raise ValueError("フリークエンシーは 0 以上")
    return reach_percent * frequency


def lifetime_value(
    annual_profit: float, retention: float, discount: float, years: int
) -> float:
    """顧客生涯価値（LTV）。t 年目（0 から）の利益に、続く確率と割引を掛けて足す。

    続く確率は継続率の t 乗、割引は (1 + 割引率) の t 乗で割る（この記事の定義）。
    """
    if not 0 <= retention <= 1:
        raise ValueError("継続率は 0 以上 1 以下")
    if discount < 0:
        raise ValueError("割引率は 0 以上")
    if years < 1:
        raise ValueError("年数は 1 以上")
    return sum(annual_profit * retention**t / (1 + discount) ** t for t in range(years))
```

<!-- replay: run -->
```text
5 passed
```

- `PROMOTION_TOOLS` は、第 18 章の方針の表と同じ、戦略をキーにした表です。プッシュは人的販売と販売促進、プルは広告とパブリシティを主に使います
- `gross_rating_points` は掛け算だけですが、リーチを 0〜100 の % に限ります。割合（0.6）と % （60）を取り違えた呼び出しは、多くの場合、範囲の検査で止まります
- `lifetime_value` は、20.3 の式をそのまま `sum` とジェネレーター式にしました。`t` は 0 から始まるので、1 年目は継続率と割引の影響を受けません

## 20.5 RFM 分析

### Red: 顧客ごとの点のテストを書く

`practice/chapter20/test_rfm.py` に次の内容を書きます。第 17 章の顧客と購買の表を、そのまま使います。

<!-- replay: set practice/chapter20/test_rfm.py -->
```python
import sqlite3
from datetime import date

import pytest

from lib.chapter17.market_table import connect_market, load_market_sample
from practice.chapter20.rfm import RfmScore, rfm_scores

AS_OF = date(2026, 12, 1)


@pytest.fixture
def connection() -> sqlite3.Connection:
    connection = connect_market()
    load_market_sample(connection)
    return connection


def test_顧客ごとにRFMの3つの値を求める(connection: sqlite3.Connection) -> None:
    scores = {s.customer_id: s for s in rfm_scores(connection, AS_OF)}
    assert len(scores) == 12
    assert scores[9] == RfmScore(9, 3, 5, 223_000, 3, 3, 3)
    assert scores[2] == RfmScore(2, 608, 1, 4_000, 1, 1, 1)


def test_区切りの日数ちょうどは上の点(connection: sqlite3.Connection) -> None:
    scores = {s.customer_id: s for s in rfm_scores(connection, AS_OF)}
    assert (scores[6].recency_days, scores[6].r) == (365, 2)
    assert (scores[10].recency_days, scores[10].r) == (342, 2)


def test_合計点の高い順に並べる(connection: sqlite3.Connection) -> None:
    ranked = rfm_scores(connection, AS_OF)
    assert [s.customer_id for s in ranked[:2]] == [4, 9]
    assert ranked[-1].customer_id == 2
    assert [s.total for s in ranked] == sorted((s.total for s in ranked), reverse=True)


def test_区切りは引数で変えられる(connection: sqlite3.Connection) -> None:
    scores = rfm_scores(connection, AS_OF, recency_days=(30, 90))
    by_id = {s.customer_id: s for s in scores}
    assert by_id[1].r == 3
    assert by_id[8].r == 2
    assert by_id[6].r == 1
```

- 顧客 9 は、3 日前に買い、5 回、22 万 3,000 円で、3 つとも 3 点です。顧客 2 は、608 日前に 1 回だけで、3 つとも 1 点です
- 顧客 6 は、最新の購買がちょうど 365 日前です。「365 日 **以内**」は 2 点なので、ちょうどの値は上の点です（第 15 章と同じ、境目のちょうど）

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter20.rfm'
```

### Green: 内側で集計し、外側で CASE

`practice/chapter20/rfm.py` を作ります。

<!-- replay: set practice/chapter20/rfm.py -->
```python
import sqlite3
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class RfmScore:
    """RFM 分析の点"""

    customer_id: int
    recency_days: int
    frequency: int
    monetary: int
    r: int
    f: int
    m: int

    @property
    def total(self) -> int:
        return self.r + self.f + self.m


RFM_QUERY = """
SELECT customer_id, recency, frequency, monetary,
       CASE WHEN recency <= :r_high THEN 3 WHEN recency <= :r_mid THEN 2 ELSE 1 END,
       CASE WHEN frequency >= :f_high THEN 3 WHEN frequency >= :f_mid THEN 2 ELSE 1 END,
       CASE WHEN monetary >= :m_high THEN 3 WHEN monetary >= :m_mid THEN 2 ELSE 1 END
FROM (
    SELECT customer_id,
           CAST(julianday(:as_of) - julianday(MAX(purchased_on)) AS INTEGER) AS recency,
           COUNT(*) AS frequency,
           SUM(amount) AS monetary
    FROM purchase GROUP BY customer_id
)
"""


def rfm_scores(
    connection: sqlite3.Connection,
    as_of: date,
    recency_days: tuple[int, int] = (90, 365),
    frequency_from: tuple[int, int] = (3, 5),
    monetary_from: tuple[int, int] = (30_000, 100_000),
) -> list[RfmScore]:
    """顧客ごとの RFM の値と 1〜3 点。合計点の高い順、同点は顧客の番号の順。

    最新の購買からの日数（R）は少ないほど、回数（F）と金額（M）は多いほど高い点。
    """
    rows = connection.execute(
        RFM_QUERY,
        {
            "as_of": as_of.isoformat(),
            "r_high": recency_days[0],
            "r_mid": recency_days[1],
            "f_mid": frequency_from[0],
            "f_high": frequency_from[1],
            "m_mid": monetary_from[0],
            "m_high": monetary_from[1],
        },
    ).fetchall()
    scores = [RfmScore(*row) for row in rows]
    return sorted(scores, key=lambda s: (-s.total, s.customer_id))
```

<!-- replay: run -->
```text
9 passed
```

- **内側のクエリ** が、顧客ごとに 3 つの値を集計します。`julianday` は日付を通しの日数にする SQLite の関数で、基準の日との差が、最新の購買からの日数です。`COUNT(*)` が回数、`SUM(amount)` が金額です
- **外側のクエリ** が、3 つの `CASE` で点を付けます。第 17 章では、区分の境目をドメインモデルに置きました。ここでは、点の区切りが「この分析の決め方」で、クエリの引数として渡します。どちらに置くかは、区切りを **ほかで使うか** で選びます。採用者区分は第 18 章でも使う区分なので関数に、RFM の区切りはこの分析だけの値なので引数にしました
- 区切りは 2 つの値の組（`recency_days=(90, 365)`）で渡します。名前つきの引数（`:r_high` など）に分けて、SQL の文字列に数値を埋め込みません
- `RfmScore(*row)` は、行の 7 つの値を、そのまま 7 つの属性に渡します。列の順と属性の順をそろえています。`total` は導出属性です
- 並べ替えは Python でします。合計点の高い順（`-s.total`）、同点なら顧客の番号の順です。同点の並びを決めておくと、テストの結果が毎回同じになります

### Refactor: 完成した実装

完成形 `lib/chapter20/` と見比べてください。完成形のテストは、ここで書いたものに、リーチとフリークエンシーの範囲、12 人すべての点、区切りのちょうどの日数・金額（90 日・91 日・366 日、10 万円）、点が変えられないことのテストを足して、次のとおりです。

```bash
uv run pytest test/chapter20
```

```text
13 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter20/answer.py` に保存して、`uv run python -m practice.chapter20.answer` で実行します。

```python
from datetime import date

from lib.chapter17.market_table import connect_market, load_market_sample
from lib.chapter20.promotion import gross_rating_points, lifetime_value
from lib.chapter20.rfm import rfm_scores

connection = connect_market()
load_market_sample(connection)
ranked = rfm_scores(connection, date(2026, 12, 1))
print([(s.customer_id, s.total) for s in ranked[:3]])
print(lifetime_value(10_000, retention=0.5, discount=0, years=3))
print(gross_rating_points(reach_percent=60, frequency=3))
```

```text
[(4, 9), (9, 9), (1, 8)]
17500.0
180
```

- 1 つ目の問い: 顧客 1 は 8 点で 3 位です。回数は 6 回でいちばん多いのですが、金額が 7 万 6,000 円で M が 2 点です。最寄品をよく買う顧客は、回数は多くても金額は小さくなります。ロイヤルティ（好みとくり返し）と RFM（最近・回数・金額）は、別の見方です
- 2 つ目の問い: 1 万円 ＋ 5,000 円 ＋ 2,500 円 ＝ 1 万 7,500 円です。3 年 × 1 万円 ＝ 3 万円ではありません
- 3 つ目の問い: 60 × 3 ＝ 180 です。リーチ 30% でフリークエンシー 6 回でも、同じ 180 です
- 4 つ目の問い（図）: 20.6 で、プログラムから生成した ER 図と見比べます

RFM の点のクラス図です。

<!-- diagram: ch20-rfm -->
```plantuml
@startuml
title RFM の点数（第 20 章）
hide empty members
class "RfmScore「RFM 分析の点」" as RfmScore {
  + customer_id: int
  + recency_days: int
  + frequency: int
  + monetary: int
  + r: int
  + f: int
  + m: int
  + / total: int
}
@enduml
```

## 20.6 ドメインモデルとデータモデルの往復

連載で作ったテーブルを、1 枚の ER 図にします。各章のスキーマを 1 つのデータベースに入れて、**生成した** ものです。予想で描いた図と見比べてください。図を読みやすくするため、各部の中心の表だけを載せます。価値連鎖の活動と費用（第 9 章、事業を指す）、職能資格の履歴（第 14 章、職位の履歴と同じ形）、部品のつながり（第 10 章、ほかの表とつながらない）の表は、省いています。

<!-- diagram: ch20-series-er -->
```plantuml
@startuml
title 連載で作ったテーブル（第 20 章）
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
entity "business「事業」" as business {
  * id : INTEGER <<PK>>
  --
  * name : TEXT
  * sales : INTEGER
}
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
entity "position_history「職位の履歴」" as position_history {
  * employee_id : INTEGER <<PK>> <<FK>>
  * valid_from : TEXT <<PK>>
  --
  * position : TEXT
  valid_to : TEXT
}
entity "work_record「勤務の記録」" as work_record {
  * employee_id : INTEGER <<PK>> <<FK>>
  * day : TEXT <<PK>>
  --
  * start_time : TEXT
  * end_time : TEXT
  * break_minutes : INTEGER
  * legal_holiday : INTEGER
}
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
industry ||--o{ market_share : industry_id
company ||--o{ market_share : company_id
org_unit |o--o{ org_unit : parent_id
org_unit ||--o{ employee : org_unit_id
employee ||--o{ position_history : employee_id
employee ||--o{ work_record : employee_id
customer ||--o{ purchase : customer_id
product ||--o{ purchase : product_id
@enduml
```

- 外部キーでつながるかたまりは、4 つです。業界と企業と市場シェア（第 7 章）、事業（第 9 章）、組織単位から社員・職位の履歴・勤務の記録（第 11・14・16 章）、顧客と製品と購買（第 17 章）です
- 連載のはじめに、戦略・組織・マーケティングを「1 社の 3 つの見方」と呼びました。表では、3 つの見方は外部キーでつながっていません。ドメインモデルのコードでも、つながっていません。事業は組織単位（事業部）が担い、事業は製品で戦う、という **意味のつながり** だけがあります。索引の「連載全体のドメイン」の図の点線の矢印が、それです。コードでつなぐなら、相手のオブジェクトを持たずに、相手の id（事業部の id、製品の id）だけを持たせます
- 表をつながないのは、それぞれの見方が、別の速さで変わるからです。組織の改編と、製品の入れ替えと、業界のシェアの変化は、別々に起きます。1 つの見方の表を変えても、ほかの見方の表に影響しないように、境界を分けています（第 6 章の集約の境界の、もっと大きな形です）

章のつながりを、パッケージ図にします。矢印は、ある章の実装が、別の章の実装を使っていること（`import`）です。

<!-- diagram: manual -->
```plantuml
@startuml
title 章のパッケージと依存（第 20 章）
package "第 1 部 ドメインモデルの基礎" {
  package chapter05
  package chapter06
}
package "第 2 部 データモデル" {
  package chapter07
  package chapter08
}
package "第 3 部 組織" {
  package chapter11
  package chapter14
}
package "第 4 部 規則" {
  package chapter15
  package chapter16
}
package "第 5 部 マーケティング" {
  package chapter17
  package chapter18
  package chapter19
  package chapter20
}
chapter06 ..> chapter05
chapter08 ..> chapter07
chapter11 ..> chapter07
chapter14 ..> chapter07
chapter14 ..> chapter11
chapter16 ..> chapter07
chapter16 ..> chapter11
chapter16 ..> chapter15
chapter17 ..> chapter07
chapter18 ..> chapter17
chapter19 ..> chapter18
chapter20 ..> chapter17 : 表を使う
@enduml
```

- 依存は、後の章から前の章へだけ向いています。前の章が後の章を使うことはないので、前の章の実装は、後の章を書き足しても変わりません
- 第 7 章は、5 つの章から使われています。CSV を表に入れる `load_csv` が、共通データの入口だからです
- 第 20 章は、第 17 章の `import` を実装に持ちません。`rfm_scores` は接続（`sqlite3.Connection`）を受け取り、第 17 章が作った表を読みます。表が、章をまたぐ **約束** になっています
- 図にない章（第 1〜4・9・10・12・13 章）の実装は、ほかの章の実装を使いません。テストでは、第 12 章の `StateMachine` を、第 17・18 章の遷移の表で使いました。遷移の表（データ）を渡すだけで、状態機械の実装は 1 つで済みました

## 20.7 規則で言うと

1. **点の区切りは、ほかで使うなら関数（ドメインモデル）に、その分析だけなら引数にする。** どちらでも、SQL の文字列に数値を埋め込まない
2. **顧客の価値は、1 回の購買ではなく、続く確率と時間で測る。** LTV は和の式、RFM は 3 つの集計
3. **別の速さで変わる見方は、境界を分ける。** 表もオブジェクトもつながず、つながりは意味（事業が製品で戦う）として残す。つなぐときは、相手の id だけを持つ

| 混同しやすい点 | モデルの違い |
| :--- | :--- |
| ロイヤルティと RFM | 好みとくり返し（態度と行動）か、最近・回数・金額（行動だけ） |
| リーチとフリークエンシー | 何人に届いたか（%）と、届いた人が何回接したか（回） |
| プッシュとプル | 流通に働きかける（人的販売・販売促進）か、消費者に働きかける（広告・パブリシティ） |
| 広告とパブリシティ | 費用を払って内容を統制するか、報道として無料で取り上げられ、内容は統制できないか |

**このモデルが成り立たない場面**: RFM の区切りは、業種で大きく違います。最寄品なら 90 日は長く、住宅なら一生に 1 回です。LTV の継続率を毎年同じとみるのは、簡単のためです。実際には、付き合いが長い顧客ほど続きやすくなります。プッシュとプルは、実際には組み合わせて使います。この記事の 1 つの条件は、主にどちらに重みを置くかの目安です。

## 20.8 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、LTV の式を書き、1 年の利益 1 万円・継続率 50%・割引なし・3 年の値を求めてください |
| 生成 | `rfm_scores` の結果から、合計点が 9 点の顧客（優良顧客）の番号だけを返す関数 `best_customers(scores) -> list[int]` を、テストから書いてください |
| 交互 | 第 17 章の `loyalty_by_customer` と、この章の `rfm_scores` は、どちらも購買の表を集計して顧客を分けます。前者は区分の規則を関数に、後者は区切りを SQL の `CASE` に置きました。`rfm_scores` の点の付け方を、Python の関数に移すとしたら、何が変わりますか |
| 図 | 20.6 のパッケージ図に、第 12 章の `StateMachine` をテストで使う章からの依存を、別の種類の矢印で書き足してください |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 20.3 の式のとおりです。1 万 7,500 円です。

    **生成**: 合計点で絞り込みます。共通データでは、顧客 4 と 9 です。

    ```python
    def best_customers(scores: list[RfmScore]) -> list[int]:
        return [s.customer_id for s in scores if s.total == 9]


    def test_3つとも3点の顧客(connection: sqlite3.Connection) -> None:
        assert best_customers(rfm_scores(connection, AS_OF)) == [4, 9]
    ```

    **交互**: クエリは 3 つの値（日数・回数・金額）だけを返し、点は関数が付けます。区切りの境目のテストを、データベースなしで書けます。代わりに、Python に渡す行の数が、顧客の数だけ要ります。点をほかの分析（たとえばプロモーションの対象の選び方）でも使うなら、関数に移す理由になります。

    **図**: 第 17・18 章から第 12 章へ、テストだけの依存を、ラベル付きの点線（例: `chapter17 ..> chapter12 : テストで使う`）で足します。実装の依存と区別すると、実装を変えたときに影響する範囲（実線の側）が読みやすくなります。

## 20.9 振り返り

- 予想の 1 つ目で、真のロイヤルティの顧客は RFM でも 1 位だと答えませんでしたか。顧客を分ける見方が違えば、順位も違います。分析の前に、何を「よい顧客」とするかを決めます
- 予想の ER 図で、事業と製品、組織単位と事業を外部キーでつなぎませんでしたか。つなぐと、組織の改編のたびに製品の表まで影響します

## 20.10 到達チェック（第 5 部）

第 17〜20 章の内容を、**本文を見ずに、白紙に** 書き出してください。書けなかった項目の章に戻ります。

| 書き出す項目 | 戻る章 |
| :--- | :--- |
| アサエルの購買行動の 4 類型と、ロイヤルティの 4 分類の 2 × 2 の表 | 第 17 章 |
| 採用者区分の 5 つと、累積の境目。採用者区分を求めるクエリのウィンドウ関数 | 第 17 章 |
| 顧客・製品・購買の表を、ER 図で **描く**。列に持たない値 | 第 17 章 |
| 製品ライフサイクルの段階と出来事を、状態機械図で **描く**。段階ごとの方針 | 第 18 章 |
| プロダクト・ミックスの幅と深さ、ブランド戦略の 2 × 2 | 第 18 章 |
| 需要の価格弾力性の式と、`Fraction` で計算する理由 | 第 19 章 |
| 取引の数の式と、卸を通した取引を、オブジェクト図で **描く** | 第 19 章 |
| RFM の 3 つの値と、点を付けるクエリの形。LTV の式 | 第 20 章 |
| 連載で作ったテーブルを、ER 図で **描く**。外部キーでつながるかたまりと、つながない理由 | 第 20 章 |

## 20.11 連載のまとめ

- 第 1 部では、企業・計画・SWOT・VRIO・PPM・ポートフォリオを、値オブジェクト・列挙型・2 軸の分類・状態・集約で書いた
- 第 2 部では、業界・価値連鎖・製品アーキテクチャを、ER 図とテーブル・リポジトリ・正規化・多対多で書いた
- 第 3 部では、組織・変革・リーダーシップ・報酬を、自己参照の木・状態機械・方針の差し替え・履歴で書いた
- 第 4 部では、労働時間と時間外の上限を、仕様と境界値・規則の組み合わせと違反の一覧で書いた
- 第 5 部では、消費者・製品・価格と流通・顧客の価値を、分析のクエリ・段階別の方針の表・関係の数で書いた

理論の用語を、クラスの名前・列挙型の値・テーブルの列にし、規則をテストにしました。図は、先に手で描き、プログラムから生成した図と見比べました。理論の本を読むとき、「この用語は、値か、区分か、状態か、関係か、出来事の記録か」と問うと、モデルの形が見えてきます。

ここまで読み進めていただき、ありがとうございました。

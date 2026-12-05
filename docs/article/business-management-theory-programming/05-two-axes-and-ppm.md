---
type: Article
title: "第 5 章: 2 軸の分類と状態の移り変わり（成長ベクトルと PPM）"
description: "アンゾフの成長ベクトルと PPM を題材に、2 つの軸による分類を match 文で書き、PPM のセルの移り変わりを遷移の表と状態機械図で表す。"
tags: [article,business-management-theory-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-05T00:00:00Z }
---

# 第 5 章: 2 軸の分類と状態の移り変わり（成長ベクトルと PPM）

## 5.1 この章の地図

ここから、会社全体の戦略（全社戦略）に入ります。この章の 2 つの題材は、どちらも **2 つの軸で 4 つに分ける** 枠組みです。

- **成長ベクトル**（アンゾフ）: 市場（既存か新規か）× 製品（既存か新規か）で、成長の方向を 4 つに分ける
- **PPM**（プロダクト・ポートフォリオ・マネジメント）: 市場成長率（高いか低いか）× 相対的市場シェア（高いか低いか）で、事業を 4 つのセルに分ける

2 軸の分類は、Python の **`match` 文** で書くと、表の形のまま読めます。さらに PPM では、事業が時間とともにセルを移ります。この移り変わりを、**遷移の表** と、UML の **状態機械図** で表します。

| 項目 | 内容 |
| :--- | :--- |
| 企業経営理論の題材 | 成長ベクトル（市場浸透・市場開拓・製品開発・多角化）、PPM（花形・金のなる木・問題児・負け犬）、相対的市場シェア、セルの移り変わり、ビジネススクリーン |
| 新しく使う Python | `match` 文、引数の既定値 |
| 新しく使うモデリング | 2 軸の分類、状態と遷移（状態機械図、遷移の表） |
| 完成形 | `GrowthVector`・`classify_growth`、`PpmCell`・`relative_market_share`・`classify_ppm`・`MarketEvent`・`PPM_TRANSITIONS`・`next_cell`。そのテスト |
| ファイル | 実装: `lib/chapter05/growth.py`・`lib/chapter05/ppm.py`／テスト: `test/chapter05/`（自分で書くときは `practice/chapter05/`） |
| 前提 | 第 3 章（列挙型、辞書）、第 4 章（判定の順） |

### 用語とコードの対応

| 企業経営理論の言葉 | 意味 | コードの名前 |
| :--- | :--- | :--- |
| 成長ベクトル | 市場と製品の組み合わせで決まる、成長の方向 | `GrowthVector`、`classify_growth` |
| 市場成長率 | 事業が属する市場の、1 年当たりの伸び（%） | `market_growth` |
| 相対的市場シェア | 自社のシェア ÷ 自社を除いた最大の競合のシェア | `relative_market_share` |
| PPM のセル | 花形・金のなる木・問題児・負け犬 | `PpmCell`、`classify_ppm` |
| 市場の出来事 | セルを移すきっかけ（シェアの上下、成長の鈍化） | `MarketEvent` |
| セルの移り変わり | 出来事による、セルからセルへの移動 | `PPM_TRANSITIONS`、`next_cell` |

## 5.2 予想する

架空商事は、4 つの事業を持っています（数値は架空のものです）。

| 事業 | 市場成長率（%） | 相対的市場シェア |
| :--- | ---: | ---: |
| 業務用厨房機器 | 2 | 1.6 |
| 家庭用調理家電 | 12 | 1.3 |
| 献立サービス | 25 | 0.4 |
| 部品の受託加工 | 1 | 0.5 |

1. 家庭用調理家電（既存の製品）を、これまで売っていなかった飲食店に売り込みます。成長ベクトルのどれですか。献立サービス（新しい製品）を、今の顧客（家庭）に売るのはどれですか
2. 献立サービスの市場シェアは 8%、最大の競合は 20% です。相対的市場シェアはいくつですか
3. 4 つの事業は、PPM のどのセルに入りますか（市場成長率は 10% 以上、相対的市場シェアは 1 以上を「高い」とします）
4. **図を描く**: PPM の 4 つのセルを状態とし、「シェアが上がる」「シェアが下がる」「市場の成長が鈍る」の 3 つの出来事でセルがどう移るかを、状態機械図に描いてください。新しい事業は、問題児から始まるとします。起こらない移り変わりには、矢印を描きません

状態機械図の枠の例です。角の丸い四角が状態、矢印が遷移、矢印の横が出来事です。

<!-- diagram: manual -->
```plantuml
@startuml
state "?「花形」" as A
state "?「金のなる木」" as B
state "?「問題児」" as C
state "?「負け犬」" as D
[*] --> C
C --> A : ?
note right of D
  黒丸は始まり。
  矢印の横に出来事を書く
end note
@enduml
```

## 5.3 成長ベクトルと PPM の考え方

### 成長ベクトル

アンゾフの **成長ベクトル** は、企業が成長する方向を、市場と製品の 2 軸で 4 つに分けます。

| | 既存の製品 | 新しい製品 |
| :--- | :--- | :--- |
| 既存の市場 | 市場浸透（今の顧客に、もっと売る） | 製品開発（今の顧客に、新しい製品を売る） |
| 新しい市場 | 市場開拓（新しい顧客に、今の製品を売る） | 多角化（新しい顧客に、新しい製品を売る） |

多角化は、市場も製品も新しいので、もっともリスクが高い方向です。多角化の中身（関連型と非関連型）は、第 6 章で扱います。

### PPM

**PPM** は、複数の事業を持つ企業が、どの事業にお金を投じ、どの事業からお金を得るかを決めるための枠組みです。

| | 相対的市場シェアが高い | 相対的市場シェアが低い |
| :--- | :--- | :--- |
| 市場成長率が高い | 花形（Star） | 問題児（Question Mark） |
| 市場成長率が低い | 金のなる木（Cash Cow） | 負け犬（Dog） |

2 つの軸には、次の考えがあります。

- **市場成長率** が高い市場では、設備や販売に多くのお金が要る（資金の流出が大きい）
- **相対的市場シェア** が高い事業は、経験曲線（第 6 章）によって、コストが低く、多くのお金を生む（資金の流入が大きい）

そこで、金のなる木で得たお金を、問題児に投じてシェアを上げ、花形に育てる、というお金の流れを考えます。負け犬は、撤退も含めて見直します。

**相対的市場シェア** は、自社のシェアを、自社を除いた最大の競合のシェアで割った値です。1 以上なら、自社がその市場の首位です。どこからを「高い」とするか（市場成長率の基準）は、資料や業界によって違うので、この記事では市場成長率 10% 以上、相対的市場シェア 1 以上を「高い」とし、基準ちょうどは高い側に入れます。これは **この記事の定義** で、関数の引数で変えられるようにします。

### セルの移り変わり

事業のセルは、時間とともに移ります。市場が成熟すると成長率が下がり、花形は金のなる木に、問題児は負け犬に移ります。シェアを上げれば、問題児は花形に、負け犬は金のなる木に移ります。シェアを失えば、逆向きに移ります。

市場の成長率は、いったん下がると、また上がることは少ないとして、この章では「成長が鈍る」の向きだけを扱います。どの出来事でどのセルに移るかを、予想の問い 4 で考えてください。

### PPM の前提と限界

PPM は、「シェアが高ければお金を生む」「成長率が高ければお金が要る」という前提に立ちます。そのため、事業どうしの相乗効果（第 6 章）や、成長率の低い市場での差別化の成功を見落としやすい、という問題があります。この問題を補うため、市場の魅力度と自社の強さを、いくつもの要因の点数で評価する **ビジネススクリーン** という枠組みもあります。この章では、PPM だけを実装します。

## 5.4 ドメインモデル

### match 文

**`match` 文** は、値の形に応じて処理を分けます。2 つの値を `( , )` で組にして、表の形で書けます。

```python
light = ("赤", False)
match light:
    case ("青", _):
        print("進む")
    case ("赤", True):
        print("右折だけ進む")
    case _:
        print("止まる")
```

```text
止まる
```

- `case (A, B):` は、組の 1 つ目が A、2 つ目が B のとき、です。上から順に調べ、最初に当てはまった `case` だけを実行します
- `_` は、「何でもよい」です。最後の `case _:` は、それまでのどれにも当てはまらなかったときです

### Red: 成長ベクトルのテストを書く

`practice/chapter05/` を作り、`practice/chapter05/test_growth.py` に次の内容を書きます。

<!-- replay: set practice/chapter05/test_growth.py -->
```python
from practice.chapter05.growth import GrowthVector, classify_growth


def test_既存の市場に既存の製品なら市場浸透() -> None:
    vector = classify_growth(new_market=False, new_product=False)
    assert vector is GrowthVector.MARKET_PENETRATION


def test_新しい市場に既存の製品なら市場開拓() -> None:
    vector = classify_growth(new_market=True, new_product=False)
    assert vector is GrowthVector.MARKET_DEVELOPMENT


def test_既存の市場に新しい製品なら製品開発() -> None:
    vector = classify_growth(new_market=False, new_product=True)
    assert vector is GrowthVector.PRODUCT_DEVELOPMENT


def test_新しい市場に新しい製品なら多角化() -> None:
    vector = classify_growth(new_market=True, new_product=True)
    assert vector is GrowthVector.DIVERSIFICATION
```

4 つのセルを、1 つずつテストにします。2 軸の分類では、**すべてのセル** をテストに入れます。

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter05.growth'
```

### Green: 2 軸を match で分ける

`practice/chapter05/growth.py` を作ります。

<!-- replay: set practice/chapter05/growth.py -->
```python
from enum import Enum


class GrowthVector(Enum):
    """成長ベクトル"""

    MARKET_PENETRATION = "市場浸透"
    MARKET_DEVELOPMENT = "市場開拓"
    PRODUCT_DEVELOPMENT = "製品開発"
    DIVERSIFICATION = "多角化"


def classify_growth(new_market: bool, new_product: bool) -> GrowthVector:
    """市場と製品が、それぞれ既存か新規かで、成長ベクトルを決める。"""
    match (new_market, new_product):
        case (False, False):
            return GrowthVector.MARKET_PENETRATION
        case (True, False):
            return GrowthVector.MARKET_DEVELOPMENT
        case (False, True):
            return GrowthVector.PRODUCT_DEVELOPMENT
        case _:
            return GrowthVector.DIVERSIFICATION
```

<!-- replay: run -->
```text
4 passed
```

`match` の 4 つの `case` が、5.3 の表の 4 つのセルに対応します。最後を `case (True, True):` ではなく `case _:` にしたのは、Python の型の検査に「どの組でも、必ずどれかを返す」と分かるようにするためです。

### 相対的市場シェア

PPM に進みます。まず、相対的市場シェアです。割り算なので、割り切れない値と、割る数が 0 の場合を、最初からテストに入れます。`practice/chapter05/test_ppm.py` を作ります。

<!-- replay: set practice/chapter05/test_ppm.py -->
```python
import pytest

from practice.chapter05.ppm import relative_market_share


def test_相対的市場シェアは自社のシェアを最大の競合のシェアで割った値() -> None:
    assert relative_market_share(own_share=30, largest_rival_share=20) == 1.5


def test_割り切れない相対的市場シェアは小数になる() -> None:
    assert relative_market_share(10, 30) == pytest.approx(1 / 3)


def test_シェアを割合で渡しても求められる() -> None:
    assert relative_market_share(own_share=0.2, largest_rival_share=0.5) == 0.4


def test_競合のシェアが0より大きくなければ相対的市場シェアは求められない() -> None:
    with pytest.raises(ValueError, match="競合のシェアが 0 より大きく"):
        relative_market_share(own_share=30, largest_rival_share=0)
```

3 つ目のテストは、シェアを % ではなく割合（0.2 = 20%）で渡す場合です。競合のシェアが 1 より小さくても、求められることを確かめます。

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter05.ppm'
```

`practice/chapter05/ppm.py` を作ります。セルの列挙型も、ここで作っておきます。

<!-- replay: set practice/chapter05/ppm.py -->
```python
from enum import Enum


class PpmCell(Enum):
    """PPM のセル"""

    STAR = "花形"
    CASH_COW = "金のなる木"
    QUESTION_MARK = "問題児"
    DOG = "負け犬"


def relative_market_share(own_share: float, largest_rival_share: float) -> float:
    """相対的市場シェア = 自社のシェア ÷ 自社を除いた最大の競合のシェア"""
    if largest_rival_share <= 0:
        raise ValueError("競合のシェアが 0 より大きくなければ、求められない")
    return own_share / largest_rival_share
```

<!-- replay: run -->
```text
8 passed
```

件数には、成長ベクトルの 4 件も入っています。`uv run pytest practice/chapter05` は、ディレクトリの中のテストを、すべて実行するからです。

### PPM のセルに分ける

テストを先に書きます。4 つのセルと、基準ちょうどの値、基準を変えた場合です。`import` の行を書き換えます。

<!-- replay: imports practice/chapter05/test_ppm.py -->
```python
import pytest

from practice.chapter05.ppm import PpmCell, classify_ppm, relative_market_share
```

<!-- replay: add practice/chapter05/test_ppm.py -->
```python
def test_成長率が高くシェアも高ければ花形() -> None:
    assert classify_ppm(market_growth=15, relative_share=1.5) is PpmCell.STAR


def test_成長率が低くシェアが高ければ金のなる木() -> None:
    assert classify_ppm(market_growth=3, relative_share=1.5) is PpmCell.CASH_COW


def test_成長率が高くシェアが低ければ問題児() -> None:
    assert classify_ppm(market_growth=15, relative_share=0.5) is PpmCell.QUESTION_MARK


def test_成長率が低くシェアも低ければ負け犬() -> None:
    assert classify_ppm(market_growth=3, relative_share=0.5) is PpmCell.DOG


def test_基準ちょうどの値は高い側に入れる() -> None:
    assert classify_ppm(market_growth=10, relative_share=1.0) is PpmCell.STAR
    assert classify_ppm(market_growth=9.9, relative_share=0.99) is PpmCell.DOG


def test_基準の値は引数で変えられる() -> None:
    cell = classify_ppm(market_growth=8, relative_share=1.5, growth_threshold=5)
    assert cell is PpmCell.STAR
```

<!-- replay: run -->
```text
ImportError: cannot import name 'classify_ppm'
```

実装の末尾に足します。

<!-- replay: add practice/chapter05/ppm.py -->
```python
def classify_ppm(
    market_growth: float,
    relative_share: float,
    growth_threshold: float = 10.0,
    share_threshold: float = 1.0,
) -> PpmCell:
    """市場成長率（%）と相対的市場シェアで、セルを決める。基準ちょうどは高い側。"""
    high_growth = market_growth >= growth_threshold
    high_share = relative_share >= share_threshold
    match (high_growth, high_share):
        case (True, True):
            return PpmCell.STAR
        case (False, True):
            return PpmCell.CASH_COW
        case (True, False):
            return PpmCell.QUESTION_MARK
        case _:
            return PpmCell.DOG
```

<!-- replay: run -->
```text
14 passed
```

- `growth_threshold: float = 10.0` の `= 10.0` は、引数の **既定値** です。呼ぶときに渡さなければ 10.0 を使います。業界によって基準を変えたいときだけ、`growth_threshold=5` のように渡します
- 数値を、まず「高いか低いか」の 2 つの `bool` にしてから、`match` で 4 つに分けます。成長ベクトルと同じ形になりました。2 軸の分類は、**軸ごとに 2 値にしてから、組で分ける** と、どの枠組みでも同じ書き方になります
- `>=` は「以上」です。基準ちょうどを高い側に入れる、という定義が、この 1 文字に表れます。テストの `10` と `1.0` が、それを確かめます

### セルの移り変わりを表にする

最後に、セルの移り変わりです。移り変わりは、**状態**（セル）と **出来事**（市場の出来事）と **次の状態** の組で表せます。これを、辞書の中に辞書を入れた **遷移の表** にします。

テストを先に書きます。`import` の行を書き換えます。

<!-- replay: imports practice/chapter05/test_ppm.py -->
```python
import pytest

from practice.chapter05.ppm import (
    MarketEvent,
    PpmCell,
    classify_ppm,
    next_cell,
    relative_market_share,
)
```

<!-- replay: add practice/chapter05/test_ppm.py -->
```python
def test_問題児はシェアが上がると花形になる() -> None:
    assert next_cell(PpmCell.QUESTION_MARK, MarketEvent.SHARE_UP) is PpmCell.STAR


def test_花形は市場の成長が鈍ると金のなる木になる() -> None:
    cell = next_cell(PpmCell.STAR, MarketEvent.GROWTH_SLOWS)
    assert cell is PpmCell.CASH_COW


def test_表にない移り変わりは起こらない() -> None:
    with pytest.raises(ValueError, match="金のなる木 に 市場の成長が鈍る"):
        next_cell(PpmCell.CASH_COW, MarketEvent.GROWTH_SLOWS)
```

3 つ目は、起こらない移り変わりのテストです。金のなる木は、すでに成長率が低いので、「成長が鈍る」で移る先がありません。

<!-- replay: run -->
```text
ImportError: cannot import name 'MarketEvent'
```

実装の末尾に足します。

<!-- replay: add practice/chapter05/ppm.py -->
```python
class MarketEvent(Enum):
    """市場の出来事"""

    SHARE_UP = "シェアが上がる"
    SHARE_DOWN = "シェアが下がる"
    GROWTH_SLOWS = "市場の成長が鈍る"


# 遷移の表: 今のセル -> 出来事 -> 次のセル
PPM_TRANSITIONS = {
    PpmCell.QUESTION_MARK: {
        MarketEvent.SHARE_UP: PpmCell.STAR,
        MarketEvent.GROWTH_SLOWS: PpmCell.DOG,
    },
    PpmCell.STAR: {
        MarketEvent.GROWTH_SLOWS: PpmCell.CASH_COW,
        MarketEvent.SHARE_DOWN: PpmCell.QUESTION_MARK,
    },
    PpmCell.CASH_COW: {MarketEvent.SHARE_DOWN: PpmCell.DOG},
    PpmCell.DOG: {MarketEvent.SHARE_UP: PpmCell.CASH_COW},
}


def next_cell(cell: PpmCell, event: MarketEvent) -> PpmCell:
    """遷移の表で、出来事の後のセルを返す。表にない組み合わせは ValueError。"""
    transitions = PPM_TRANSITIONS[cell]
    if event not in transitions:
        raise ValueError(f"{cell.value} に {event.value} の移り変わりはない")
    return transitions[event]
```

<!-- replay: run -->
```text
17 passed
```

- `PPM_TRANSITIONS[cell]` は、今のセルから出る遷移の辞書（出来事 → 次のセル）です
- `event not in transitions` は、「その出来事のキーが、辞書にない」です。起こらない移り変わりを、エラーにします
- 移り変わりの規則を `if` で書かず、**表（データ）** にしました。第 3 章のクロス SWOT と同じ考え方です。表なので、そのまま状態機械図を生成できます（次の節）

### Refactor: 完成した実装

完成形 `lib/chapter05/growth.py`・`lib/chapter05/ppm.py` と見比べてください。章全体のテストは次のとおりです。

```bash
uv run pytest test/chapter05
```

```text
17 passed
```

### 予想の答え合わせ

遷移の表 `PPM_TRANSITIONS` から **生成した** 状態機械図です。手で描いた図と見比べてください。

<!-- diagram: ch05-ppm-transitions -->
```plantuml
@startuml
title PPM のセルの移り変わり（第 5 章）
state "STAR「花形」" as STAR
state "CASH_COW「金のなる木」" as CASH_COW
state "QUESTION_MARK「問題児」" as QUESTION_MARK
state "DOG「負け犬」" as DOG
[*] --> QUESTION_MARK
QUESTION_MARK --> STAR : シェアが上がる
QUESTION_MARK --> DOG : 市場の成長が鈍る
STAR --> CASH_COW : 市場の成長が鈍る
STAR --> QUESTION_MARK : シェアが下がる
CASH_COW --> DOG : シェアが下がる
DOG --> CASH_COW : シェアが上がる
@enduml
```

見比べる観点です。

- **遷移の数**: 矢印は 6 本です。4 つのセル × 3 つの出来事 = 12 通りのうち、半分は起こりません。たとえば、花形でシェアが上がっても、花形のままです（セルは移りません）
- **2 軸との対応**: 「シェアが上がる・下がる」は左右（シェアの軸）の移動、「成長が鈍る」は上から下（成長率の軸）の移動です。斜めの移動（花形から負け犬へ一度に）は、2 つの出来事が続けて起きたときです
- **始まりの状態**: 黒丸からの矢印が、新しい事業の始まりです。この章では、問題児から始まるとしました。新しい市場は成長率が高く、参入したばかりの事業はシェアが低いからです
- **成功の道筋**: 問題児 → 花形 → 金のなる木 が、PPM の考える成功の道筋です。図の上で、この道筋をなぞってみてください

数値の問いを確かめます。次の内容を `practice/chapter05/answer.py` に保存して、`uv run python -m practice.chapter05.answer` で実行します。

```python
from lib.chapter05.growth import classify_growth
from lib.chapter05.ppm import classify_ppm, relative_market_share

print(classify_growth(new_market=True, new_product=False).value)
print(classify_growth(new_market=False, new_product=True).value)
print(relative_market_share(own_share=8, largest_rival_share=20))
businesses = [
    ("業務用厨房機器", 2, 1.6),
    ("家庭用調理家電", 12, 1.3),
    ("献立サービス", 25, 0.4),
    ("部品の受託加工", 1, 0.5),
]
for name, growth, share in businesses:
    print(name, classify_ppm(growth, share).value)
```

```text
市場開拓
製品開発
0.4
業務用厨房機器 金のなる木
家庭用調理家電 花形
献立サービス 問題児
部品の受託加工 負け犬
```

- 1 つ目の問い: 既存の製品を新しい市場に売るのは市場開拓、新しい製品を既存の市場に売るのは製品開発です
- 2 つ目の問い: 8 ÷ 20 = 0.4 です。1 より小さいので、首位ではありません
- 3 つ目の問い: 架空商事は、4 つのセルに 1 つずつ事業を持っています。業務用厨房機器で得たお金を、献立サービスに投じて花形に育てる、という資金の配分が考えられます

## 5.5 規則で言うと

1. **2 軸の分類は、軸ごとに 2 値にしてから、組を `match` で分ける。** 4 つのセルを、すべてテストにする
2. **基準の値は、既定値つきの引数にする。** 定義の違う資料や業界に、合わせられる
3. **状態の移り変わりは、遷移の表（データ）にする。** 表から状態機械図を生成でき、起こらない移り変わりはエラーにできる

| 混同しやすい点 | モデルの違い |
| :--- | :--- |
| 市場開拓と製品開発 | 2 軸のどちらが「新しい」か。`classify_growth` の引数 `new_market` と `new_product` のどちらが `True` か |
| 市場シェアと相対的市場シェア | 市場シェアは市場全体に対する割合、相対的市場シェアは最大の競合に対する比。1 以上かどうかで首位が分かるのは、相対的市場シェア |
| 金のなる木と負け犬 | どちらも成長率が低いが、相対的市場シェアが違う。負け犬は、シェアが上がれば金のなる木に移る（遷移の表の `DOG` の行） |
| 分類（`classify_ppm`）と遷移（`next_cell`） | 分類は、ある時点の数値からセルを決める。遷移は、今のセルと出来事から次のセルを決める。同じ 4 つのセルを、静的にも動的にも扱う |

**このモデルが成り立たない場面**: この章の遷移の表は、市場の成長率が下がる向きだけを扱います。技術の変化で市場が再び伸びる場合は、表にありません。また、PPM は、事業の間の相乗効果を扱いません。2 つの事業が技術を共有していると、一方から撤退すると他方のコストが上がることがありますが、このモデルでは分かりません（第 6 章で、事業のドメインと多角化の型を扱います）。

## 5.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、`classify_ppm` を書いてください |
| 生成 | 市場シェアの一覧（自社を含む、すべての会社のシェアの辞書）と自社の名前から、相対的市場シェアを求める関数 `relative_share_of(shares: dict[str, float], own: str) -> float` を、テストから書いてください。最大の競合は、自社を除いた中で、もっとも大きいシェアの会社です |
| 交互 | 第 4 章の VRIO の判定は `if` の連なりで、この章の PPM は `match` で書きました。VRIO を `match` で書かなかったのは、なぜでしょうか |
| 図 | 「市場の成長が再び高まる」という出来事を足したとき、状態機械図に足す矢印を描いてください |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 2 つの `bool` にしてから `match` で分けているか、基準ちょうどを `>=` で高い側に入れているかを確かめてください。

    **生成**: 自社を除いた辞書から、最大のシェアを求めます。

    ```python
    def relative_share_of(shares: dict[str, float], own: str) -> float:
        rivals = [share for name, share in shares.items() if name != own]
        return relative_market_share(shares[own], max(rivals))


    def test_自社を除いた最大の競合と比べる() -> None:
        shares = {"架空商事": 30.0, "A社": 20.0, "B社": 10.0}
        assert relative_share_of(shares, "架空商事") == 1.5
        assert relative_share_of(shares, "A社") == pytest.approx(20 / 30)
    ```

    **交互**: VRIO は、4 つの問いに **順序** があり、前の問いで決まると後の問いを使いません。2 軸の分類は、2 つの軸が **対等** で、両方の答えの組でセルが決まります。順序のある判定は `if` の連なり、対等な軸の組は `match`、と使い分けます。

    **図**: 成長率の軸を上に戻る、2 本の矢印を足します。金のなる木 → 花形、負け犬 → 問題児（どちらも「市場の成長が再び高まる」）です。遷移の表には、`CASH_COW` と `DOG` の行に、それぞれ 1 つずつ足すことになります。

    <!-- diagram: manual -->
    ```plantuml
    @startuml
    state "CASH_COW「金のなる木」" as CASH_COW
    state "STAR「花形」" as STAR
    state "DOG「負け犬」" as DOG
    state "QUESTION_MARK「問題児」" as QUESTION_MARK
    CASH_COW --> STAR : 市場の成長が再び高まる
    DOG --> QUESTION_MARK : 市場の成長が再び高まる
    @enduml
    ```

## 5.7 振り返り

- 予想の状態機械図で、起こらない移り変わりに矢印を描いてしまいませんでしたか
- 2 軸の分類を「軸ごとに 2 値にしてから組で分ける」形にそろえると、何がうれしいでしょうか
- 身の回りで、状態が移り変わるもの（注文: 受付 → 発送 → 到着、など）を 1 つ選び、状態と出来事を書き出してください

## 5.8 まとめ

- 成長ベクトルと PPM を、2 つの `bool` の組を `match` で分ける同じ形で書いた
- 相対的市場シェアを、割り算の境界（割る数が 0）を含めてテストした
- PPM のセルの移り変わりを遷移の表にし、表から状態機械図を生成した

第 6 章では、エンティティと集約を学び、事業ドメインと事業ポートフォリオをモデルにします。第 1 部の到達チェックもあります。

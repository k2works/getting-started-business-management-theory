---
type: Article
title: "第 18 章: ライフサイクルの状態と段階別の方針（製品とブランド）"
description: "製品の 3 層と消費財の分類を列挙型に、プロダクト・ミックスの幅と深さを変えられない値の集まりに、製品ライフサイクルを状態機械にして、段階ごとの方針を表で引く。ブランド戦略を 2 × 2 の分類で書く。第 5・12 章の道具の復習の章。"
tags: [article,business-management-theory-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-05T00:00:00Z }
---

# 第 18 章: ライフサイクルの状態と段階別の方針（製品とブランド）

## 18.1 この章の地図

マーケティング・ミックスの 4P の最初は、**製品**（Product）です。この章では、製品を 3 つの見方でモデルにします。1 つの製品が何でできているか（3 層）、会社が持つ製品の並び（プロダクト・ミックス）、そして製品が市場で生まれてから消えるまでの段階（製品ライフサイクル）です。

新しい道具は使いません。第 5 章の 2 × 2 の分類、第 2 章の値オブジェクト（`frozen=True` と `replace`）、第 12 章の状態機械を、製品の題材で組み合わせます。新しいのは、**状態ごとに方針を表で引く** 形です。段階が変われば、狙う顧客・価格・チャネルが変わります。その対応を、`if` を並べずに、段階をキーにした辞書に置きます。

| 項目 | 内容 |
| :--- | :--- |
| 企業経営理論の題材 | 製品の 3 層（核・形態・付随機能）、消費財の分類（最寄品・買回品・専門品）、プロダクト・ミックス（幅と深さ）、製品ライフサイクルと段階別の方針、ブランド戦略（ライン拡張・ブランド拡張・マルチブランド・新ブランド） |
| 新しく使う Python | 新出なし（`Enum`・`dataclass(frozen=True)`・`replace`・`match` の復習） |
| 新しく使うモデリング | 状態ごとの方針を表で引く（状態をキーにした辞書）、ほかの章の列挙型（採用者区分）を値として持つ |
| 完成形 | `ProductLayer`・`ProductClass`・`ProductItem`・`ProductMix`、`PlcStage`・`PlcEvent`・`PLC_TRANSITIONS`・`StagePolicy`・`PLC_POLICIES`・`plc_policy`、`BrandStrategy`・`brand_strategy`。そのテスト |
| ファイル | 実装: `lib/chapter18/product.py`／テスト: `test/chapter18/`（自分で書くときは `practice/chapter18/`） |
| 前提 | 第 5 章（2 × 2 の分類）、第 2 章（値オブジェクトと `replace`）、第 12 章（状態機械）、第 17 章（採用者区分） |

### 用語とコードの対応

| 企業経営理論の言葉 | 意味 | コードの名前 |
| :--- | :--- | :--- |
| 製品の 3 層 | 顧客が本当に求める便益（核）、それを形にした品質・デザイン・ブランド（形態）、保証・配送・アフターサービス（付随機能） | `ProductLayer` |
| 消費財の分類 | 買い方の違いで分けた、最寄品・買回品・専門品 | `ProductClass` |
| 製品品目 | 製品ラインの中の、1 つ 1 つの製品 | `ProductItem` |
| プロダクト・ミックス | 会社が売る製品品目のすべて。幅（ラインの数）と深さ（ラインの中の品目の数） | `ProductMix`、`width`、`depth` |
| 製品ライフサイクル | 導入期・成長期・成熟期・衰退期の 4 つの段階 | `PlcStage`、`PLC_TRANSITIONS` |
| 段階別の方針 | 段階ごとの目的・狙う顧客・価格・チャネル | `StagePolicy`、`plc_policy` |
| ブランド戦略 | 製品カテゴリとブランド名の新旧で分けた 4 つの戦略 | `BrandStrategy`、`brand_strategy` |

## 18.2 予想する

架空商事の製品は、湯沸かしのライン（電気ケトル・浄水フィルター）と、調理のライン（炊飯器・スマート調理鍋・オーブンレンジ）の 5 品目です。

1. このプロダクト・ミックスの幅と、調理のラインの深さはいくつですか。掃除機（掃除のライン）を足すと、幅と深さはどう変わりますか
2. 成熟期の製品に、新しい用途が見つかりました。次はどの段階ですか。衰退期の製品は、成長期に戻れますか
3. 調理家電で知られた今のブランド名のまま、掃除機を売り出します。ブランド戦略のどれですか
4. **図を描く**: 製品ライフサイクルの 4 つの段階と、段階を進める出来事を、状態機械図に描いてください。戻る矢印はありますか

## 18.3 製品とライフサイクルの考え方

### 製品の 3 層と消費財の分類

コトラー（P. Kotler）は、製品を 3 つの層で考えました。内側の **製品の核** は、顧客が本当に求める便益です（炊飯器なら「おいしいご飯」）。それを形にしたのが **製品の形態**（品質・機能・デザイン・ブランド名・パッケージ）、外側が **製品の付随機能**（保証・配送・取り付け・アフターサービス）です。競争が進むと、核と形態では差が付きにくくなり、付随機能で差を付けます。

消費財は、買い方で 3 つに分かれます。この分類は、第 19 章のチャネルの幅を決める手がかりになります。

| 分類 | 買い方 | 例 |
| :--- | :--- | :--- |
| 最寄品 | よく買い、比べる手間をかけず、近くで買う | 浄水フィルター、日用品 |
| 買回品 | いくつかの店で、品質・価格・デザインを比べて買う | 炊飯器、衣料品 |
| 専門品 | 特定のブランドを、手間をかけても探して買う | 高級なオーブンレンジ、高級時計 |

### プロダクト・ミックス

**プロダクト・ミックス** は、会社が売る製品品目のすべてです。**幅** は製品ラインの数、**深さ** はラインの中の品目の数です。幅を広げると、いろいろな顧客に売れますが、経営資源が分散します。深さを増すと、1 つの市場の細かいニーズに応えられますが、品目どうしで売上を食い合うことがあります。

### 製品ライフサイクル

製品の売上と利益は、時間とともに 4 つの段階を進みます。段階ごとに、狙う顧客（第 17 章の採用者区分）と、マーケティングの方針が変わります。

| 段階 | 目的 | 狙う顧客 | 価格 | チャネル |
| :--- | :--- | :--- | :--- | :--- |
| 導入期 | 製品を知ってもらい、試してもらう | 革新者 | コストに上乗せ | 選択的 |
| 成長期 | シェアを最大にする | 初期採用者 | 市場浸透の価格 | 開放的に広げる |
| 成熟期 | シェアを守り、利益を最大にする | 前期・後期多数採用者 | 競合に対抗する | さらに開放的に |
| 衰退期 | 支出を減らし、収穫する | 採用遅滞者 | 値下げ | 採算の悪い店を減らす |

成熟期の製品に新しい用途や新しい顧客が見つかると、売上がもう一度伸びることがあります（再成長）。この記事は、これを成熟期から成長期に戻る遷移にします。衰退期から戻る遷移は置きません。

### ブランド戦略

新しい製品を出すとき、製品カテゴリが既存か新規か、ブランド名が既存か新規かで、4 つの戦略に分かれます。

| | 既存のブランド名 | 新しいブランド名 |
| :--- | :--- | :--- |
| 既存の製品カテゴリ | ライン拡張（味・色・サイズを足す） | マルチブランド（同じカテゴリに別のブランド） |
| 新しい製品カテゴリ | ブランド拡張（名前を別のカテゴリに使う） | 新ブランド |

## 18.4 プロダクト・ミックス

### Red: 幅と深さのテストを書く

`practice/chapter18/` を作り、`practice/chapter18/test_product.py` に次の内容を書きます。

<!-- replay: set practice/chapter18/test_product.py -->
```python
import pytest

from practice.chapter18.product import ProductClass, ProductItem, ProductMix


def mix() -> ProductMix:
    return ProductMix(
        (
            ProductItem("電気ケトル", "湯沸かし", ProductClass.CONVENIENCE),
            ProductItem("浄水フィルター", "湯沸かし", ProductClass.CONVENIENCE),
            ProductItem("炊飯器", "調理", ProductClass.SHOPPING),
            ProductItem("スマート調理鍋", "調理", ProductClass.SHOPPING),
            ProductItem("オーブンレンジ", "調理", ProductClass.SPECIALTY),
        )
    )


def test_幅は製品ラインの数で深さはライン内の品目の数() -> None:
    assert mix().width == 2
    assert mix().depth("調理") == 3
    assert mix().depth("湯沸かし") == 2
    assert mix().depth("掃除") == 0


def test_同じ名前の品目は2つ持てない() -> None:
    kettle = ProductItem("電気ケトル", "湯沸かし", ProductClass.CONVENIENCE)
    with pytest.raises(ValueError, match="同じ名前の品目"):
        ProductMix((kettle, kettle))


def test_ラインを足すと幅が増え品目を足すと深さが増える() -> None:
    wider = mix().add(ProductItem("掃除機", "掃除", ProductClass.SHOPPING))
    assert (wider.width, wider.depth("掃除")) == (3, 1)
    deeper = mix().add(ProductItem("電気ポット", "湯沸かし", ProductClass.CONVENIENCE))
    assert (deeper.width, deeper.depth("湯沸かし")) == (2, 3)
    assert mix().width == 2
```

- `mix()` は、架空商事の 5 品目のプロダクト・ミックスを作る関数です。テストごとに新しく作ります
- 足したときのテストの最後の行は、`add` の後も **元のミックスが変わらない** ことを確かめます（第 2 章と同じ、値オブジェクト）

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter18.product'
```

### Green: 幅と深さを品目から求める

`practice/chapter18/product.py` を作ります。

<!-- replay: set practice/chapter18/product.py -->
```python
from dataclasses import dataclass, replace
from enum import Enum


class ProductLayer(Enum):
    """製品の 3 層"""

    CORE = "製品の核"
    ACTUAL = "製品の形態"
    AUGMENTED = "製品の付随機能"


class ProductClass(Enum):
    """消費財の分類"""

    CONVENIENCE = "最寄品"
    SHOPPING = "買回品"
    SPECIALTY = "専門品"


@dataclass(frozen=True)
class ProductItem:
    """製品品目"""

    name: str
    line: str
    product_class: ProductClass


@dataclass(frozen=True)
class ProductMix:
    """プロダクト・ミックス"""

    products: tuple[ProductItem, ...]

    def __post_init__(self) -> None:
        names = [product.name for product in self.products]
        if len(names) != len(set(names)):
            raise ValueError("同じ名前の品目は 2 つ持てない")

    @property
    def width(self) -> int:
        """幅: 製品ラインの数。"""
        return len({product.line for product in self.products})

    def depth(self, line: str) -> int:
        """深さ: 製品ラインの中の品目の数。"""
        return sum(1 for product in self.products if product.line == line)

    def add(self, product: ProductItem) -> "ProductMix":
        return replace(self, products=(*self.products, product))
```

<!-- replay: run -->
```text
3 passed
```

- `ProductMix` は、品目の組（`tuple`）だけを持ちます。幅と深さは、属性に持たず、品目から求めます。幅を属性に持つと、品目を足したときに直し忘れます
- `width` は、品目のラインの名前を集合にして数えます。同じラインの品目が何個あっても、1 つと数えます
- `__post_init__` は、同じ名前の品目を止めます。`add` は、`replace` で品目を 1 つ足した **新しい** ミックスを返します

## 18.5 製品ライフサイクルと段階別の方針

### Red: 段階の遷移と方針のテストを足す

`practice/chapter18/test_product.py` の import を、次のように書き換えます。

<!-- replay: imports practice/chapter18/test_product.py -->
```python
import pytest

from lib.chapter12.state_machine import StateMachine
from lib.chapter17.consumer import AdopterCategory
from practice.chapter18.product import (
    PLC_TRANSITIONS,
    PlcEvent,
    PlcStage,
    ProductClass,
    ProductItem,
    ProductMix,
    plc_policy,
)
```

ファイルの末尾に、次のテストを足します。

<!-- replay: add practice/chapter18/test_product.py -->
```python
def test_製品ライフサイクルは導入から衰退へ進む() -> None:
    machine = StateMachine(PLC_TRANSITIONS, PlcStage.INTRODUCTION)
    machine.fire(PlcEvent.TAKE_OFF)
    machine.fire(PlcEvent.SLOW_DOWN)
    assert machine.fire(PlcEvent.DECLINE) is PlcStage.DECLINE
    assert not machine.can_fire(PlcEvent.TAKE_OFF)


def test_成熟期に新しい用途が見つかると成長期に戻る() -> None:
    machine = StateMachine(PLC_TRANSITIONS, PlcStage.MATURITY)
    assert machine.fire(PlcEvent.NEW_USE) is PlcStage.GROWTH


def test_段階ごとに狙う顧客は採用者区分の順に進む() -> None:
    customers = [plc_policy(stage).customers for stage in PlcStage]
    assert customers[0] == (AdopterCategory.INNOVATORS,)
    assert customers[-1] == (AdopterCategory.LAGGARDS,)
    flat = [category for group in customers for category in group]
    assert flat == list(AdopterCategory)


def test_成長期は市場浸透の価格で開放的なチャネル() -> None:
    policy = plc_policy(PlcStage.GROWTH)
    assert policy.price == "市場浸透の価格"
    assert policy.channel == "開放的に広げる"
```

- 状態機械は、第 12 章の `StateMachine` をそのまま使います。衰退期からは、どの出来事も起こせません（`can_fire` が `False`）
- 狙う顧客のテストは、4 つの段階の顧客を順につなげると、採用者区分の 5 つが **定義の順に** 並ぶことを確かめます。段階と採用者区分の対応がずれると落ちます

<!-- replay: run -->
```text
ImportError: cannot import name 'PLC_TRANSITIONS' from 'practice.chapter18.product'
```

### Green: 段階をキーにした方針の表

`practice/chapter18/product.py` の import を書き換えます。

<!-- replay: imports practice/chapter18/product.py -->
```python
from dataclasses import dataclass, replace
from enum import Enum

from lib.chapter17.consumer import AdopterCategory
```

ファイルの末尾に、次の内容を足します。

<!-- replay: add practice/chapter18/product.py -->
```python
class PlcStage(Enum):
    """製品ライフサイクルの段階"""

    INTRODUCTION = "導入期"
    GROWTH = "成長期"
    MATURITY = "成熟期"
    DECLINE = "衰退期"


class PlcEvent(Enum):
    """製品ライフサイクルの出来事"""

    TAKE_OFF = "売上が急に伸び始める"
    SLOW_DOWN = "伸びが鈍る"
    DECLINE = "売上が減り始める"
    NEW_USE = "新しい用途が見つかる"


PLC_TRANSITIONS = {
    PlcStage.INTRODUCTION: {PlcEvent.TAKE_OFF: PlcStage.GROWTH},
    PlcStage.GROWTH: {PlcEvent.SLOW_DOWN: PlcStage.MATURITY},
    PlcStage.MATURITY: {
        PlcEvent.DECLINE: PlcStage.DECLINE,
        PlcEvent.NEW_USE: PlcStage.GROWTH,
    },
}


@dataclass(frozen=True)
class StagePolicy:
    """段階別の方針"""

    objective: str
    customers: tuple[AdopterCategory, ...]
    price: str
    channel: str


_A = AdopterCategory


PLC_POLICIES = {
    PlcStage.INTRODUCTION: StagePolicy(
        "製品を知ってもらい、試してもらう", (_A.INNOVATORS,), "コストに上乗せ", "選択的"
    ),
    PlcStage.GROWTH: StagePolicy(
        "シェアを最大にする", (_A.EARLY_ADOPTERS,), "市場浸透の価格", "開放的に広げる"
    ),
    PlcStage.MATURITY: StagePolicy(
        "シェアを守り、利益を最大にする",
        (_A.EARLY_MAJORITY, _A.LATE_MAJORITY),
        "競合に対抗する",
        "さらに開放的に",
    ),
    PlcStage.DECLINE: StagePolicy(
        "支出を減らし、収穫する", (_A.LAGGARDS,), "値下げ", "採算の悪い店を減らす"
    ),
}


def plc_policy(stage: PlcStage) -> StagePolicy:
    """製品ライフサイクルの段階ごとの、マーケティングの方針。"""
    return PLC_POLICIES[stage]
```

<!-- replay: run -->
```text
7 passed
```

- `PLC_TRANSITIONS` は、第 12 章と同じ遷移の表です。成熟期だけ、出来事が 2 つあります（衰退が始まる、新しい用途が見つかる）
- `StagePolicy` は、1 つの段階の方針（目的・狙う顧客・価格・チャネル）をまとめた、変えられない値です。狙う顧客は、第 17 章の `AdopterCategory` の組です。成熟期は、前期と後期の 2 つの区分を狙います
- `PLC_POLICIES` は、段階をキーにした **方針の表** です。18.3 の表を、そのまま辞書にしました。`_A` は、表の行を短く書くための別名です（先頭の `_` は、このファイルの中だけで使う印）
- `plc_policy` は、表を引くだけです。`if stage is PlcStage.GROWTH: …` と段階ごとに分けて書くと、段階を足したときに、遷移の表と方針の `if` の 2 か所を直します。表なら、遷移の表と方針の表が同じキー（段階）で並びます

### 完成形を読む: ブランド戦略

完成形には、ブランド戦略の分類もあります。第 17 章の 2 × 2 と同じ形です。

```python
def brand_strategy(new_category: bool, new_brand: bool) -> BrandStrategy:
    """製品カテゴリとブランド名が、それぞれ既存か新規かで、戦略を決める。"""
    match (new_category, new_brand):
        case (False, False):
            return BrandStrategy.LINE_EXTENSION
        case (True, False):
            return BrandStrategy.BRAND_EXTENSION
        case (False, True):
            return BrandStrategy.MULTIBRAND
        case _:
            return BrandStrategy.NEW_BRAND
```

### Refactor: 完成した実装

完成形 `lib/chapter18/product.py` と見比べてください。完成形のテストは、ここで書いたものに、製品の 3 層の順、ブランド戦略、方針と品目が変えられないことのテストを足して、次のとおりです。

```bash
uv run pytest test/chapter18
```

```text
11 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter18/answer.py` に保存して、`uv run python -m practice.chapter18.answer` で実行します。

```python
from lib.chapter12.state_machine import StateMachine
from lib.chapter18.product import (
    PLC_TRANSITIONS,
    PlcEvent,
    PlcStage,
    ProductClass,
    ProductItem,
    ProductMix,
    brand_strategy,
)

mix = ProductMix(
    (
        ProductItem("電気ケトル", "湯沸かし", ProductClass.CONVENIENCE),
        ProductItem("浄水フィルター", "湯沸かし", ProductClass.CONVENIENCE),
        ProductItem("炊飯器", "調理", ProductClass.SHOPPING),
        ProductItem("スマート調理鍋", "調理", ProductClass.SHOPPING),
        ProductItem("オーブンレンジ", "調理", ProductClass.SPECIALTY),
    )
)
print(mix.width, mix.depth("調理"))
wider = mix.add(ProductItem("掃除機", "掃除", ProductClass.SHOPPING))
print(wider.width, wider.depth("掃除"))
machine = StateMachine(PLC_TRANSITIONS, PlcStage.MATURITY)
print(machine.fire(PlcEvent.NEW_USE).value)
print(StateMachine(PLC_TRANSITIONS, PlcStage.DECLINE).can_fire(PlcEvent.NEW_USE))
print(brand_strategy(new_category=True, new_brand=False).value)
```

```text
2 3
3 1
成長期
False
ブランド拡張
```

- 1 つ目の問い: 幅は 2（湯沸かし・調理）、調理の深さは 3 です。掃除機を足すと、幅は 3 に増え、掃除のラインの深さは 1 です。ほかのラインの深さは変わりません
- 2 つ目の問い: 成熟期から、新しい用途で成長期に戻ります。衰退期からは、この記事のモデルでは戻れません
- 3 つ目の問い: カテゴリが新しく、ブランド名は既存なので、ブランド拡張です。名前の信頼を新しいカテゴリに持ち込めますが、新しい製品が失敗すると、元のブランドの評判も傷つきます

製品ライフサイクルの状態機械図は、遷移の表から **生成した** ものです。予想で描いた図と見比べてください。

<!-- diagram: ch18-plc -->
```plantuml
@startuml
title 製品ライフサイクル（第 18 章）
state "INTRODUCTION「導入期」" as INTRODUCTION
state "GROWTH「成長期」" as GROWTH
state "MATURITY「成熟期」" as MATURITY
state "DECLINE「衰退期」" as DECLINE
[*] --> INTRODUCTION
INTRODUCTION --> GROWTH : 売上が急に伸び始める
GROWTH --> MATURITY : 伸びが鈍る
MATURITY --> DECLINE : 売上が減り始める
MATURITY --> GROWTH : 新しい用途が見つかる
@enduml
```

- 戻る矢印は、成熟期から成長期への 1 本だけです。衰退期からの矢印はありません
- 段階を進める出来事は、売上の **伸び方の変化** です。経過した年数ではありません。何年で成熟期になるかは、製品によって違います

プロダクト・ミックスと段階別の方針のクラス図です。

<!-- diagram: ch18-product -->
```plantuml
@startuml
title プロダクト・ミックスと段階別の方針（第 18 章）
hide empty members
class "ProductMix「プロダクト・ミックス」" as ProductMix {
  + / width: int
  + depth(line: str): int
  + add(product: ProductItem): ProductMix
}
class "ProductItem「製品品目」" as ProductItem {
  + name: str
  + line: str
}
enum "ProductClass「消費財の分類」" as ProductClass {
  CONVENIENCE「最寄品」
  SHOPPING「買回品」
  SPECIALTY「専門品」
}
class "StagePolicy「段階別の方針」" as StagePolicy {
  + objective: str
  + customers: tuple[AdopterCategory, ...]
  + price: str
  + channel: str
}
ProductMix --> "*" ProductItem : products
ProductItem --> "1" ProductClass : product_class
@enduml
```

- `width` の `/` は導出属性です。品目から求めます
- `StagePolicy` の `customers` は、ほかの章の列挙型の組なので、属性として出ています。方針の表（`PLC_POLICIES`）は、クラスではなくデータなので、図に出ません。表は 18.3 の表と見比べます

## 18.6 規則で言うと

1. **状態ごとに変わる方針は、状態をキーにした表に置く。** 遷移の表と方針の表が同じキーで並び、状態を足すときの直し忘れが減る
2. **数えられる値（幅・深さ）は、属性に持たず、要素から求める。** 品目を足しても、ずれない
3. **2 つの「既存か新規か」は、2 × 2 の分類にする。** ブランド戦略も、アンゾフの成長ベクトル（第 5 章）と同じ形

| 混同しやすい点 | モデルの違い |
| :--- | :--- |
| 幅と深さ | 製品ラインの数（`width`）と、1 つのラインの中の品目の数（`depth(line)`） |
| ライン拡張とマルチブランド | どちらも既存のカテゴリ。同じブランド名か、新しいブランド名か |
| ブランド拡張とライン拡張 | どちらも既存のブランド名。新しいカテゴリか、同じカテゴリか |
| 製品の形態と付随機能 | 製品そのものの品質・デザインと、製品の外のサービス（保証・配送） |

**このモデルが成り立たない場面**: 製品ライフサイクルは、すべての製品が同じ形をたどるとは限りません。導入期のまま消える製品、流行で急に伸びて急に消える製品（ファッド）、何度も再成長する製品があります。段階の判断は、売上の伸びを見た後でしか確かめられません。方針の表は一般的な傾向で、競合や会社の強みによって変わります。

## 18.7 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、製品ライフサイクルの 4 つの段階と、段階ごとの狙う顧客（採用者区分）を書いてください |
| 生成 | プロダクト・ミックスから、ラインごとの品目の名前の一覧を返す関数 `lines(mix: ProductMix) -> dict[str, list[str]]` を、テストから書いてください |
| 交互 | 第 12 章の組織のライフサイクルと、この章の製品ライフサイクルは、どちらも状態機械です。段階ごとの方針の表を、組織のライフサイクルにも置くとしたら、表の列は何になりますか |
| 図 | 18.3 の製品の 3 層を、炊飯器を例に、同心円（または入れ子の箱）の図に描いてください |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 導入期は革新者、成長期は初期採用者、成熟期は前期と後期の多数採用者、衰退期は採用遅滞者です。採用者区分の順に進みます。

    **生成**: ラインの名前をキーにした辞書に、品目の名前を足していきます。

    ```python
    def lines(mix: ProductMix) -> dict[str, list[str]]:
        result: dict[str, list[str]] = {}
        for product in mix.products:
            result.setdefault(product.line, []).append(product.name)
        return result


    def test_ラインごとの品目() -> None:
        kettle = ProductItem("電気ケトル", "湯沸かし", ProductClass.CONVENIENCE)
        rice = ProductItem("炊飯器", "調理", ProductClass.SHOPPING)
        assert lines(ProductMix((kettle, rice))) == {
            "湯沸かし": ["電気ケトル"],
            "調理": ["炊飯器"],
        }
    ```

    **交互**: 例: 段階ごとの「主な課題」「求められるリーダーの役割」「組織の構造」。起業者段階なら、課題は「リーダーシップの危機」、構造は「仕組みが少なく非公式」です。状態をキーにした表の形は同じです。

    **図**: 内側から、核（おいしいご飯が手軽に炊ける）、形態（内釜の材質・炊飯の機能・デザイン・ブランド名）、付随機能（保証・配送・修理・レシピのアプリ）です。

## 18.8 振り返り

- 予想の 2 つ目で、衰退期からも戻れると答えませんでしたか。戻れる遷移があるかは、表に書いた矢印だけで決まります
- 予想の図で、段階を進める出来事を「1 年後」のような時間にしませんでしたか。段階は、売上の伸び方で決まります

## 18.9 まとめ

- 製品の 3 層と消費財の分類を列挙型に、プロダクト・ミックスを変えられない品目の組にして、幅と深さを品目から求めた
- 製品ライフサイクルを状態機械にし、段階ごとの方針を、段階をキーにした表から引いた
- ブランド戦略を、製品カテゴリとブランド名の新旧の 2 × 2 で分類した

第 19 章では、価格とチャネルを扱います。価格の弾力性を計算し、メーカーと小売の **取引の数** を数えて、卸を通す理由を確かめます。

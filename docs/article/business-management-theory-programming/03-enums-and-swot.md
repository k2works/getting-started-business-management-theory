---
type: Article
title: "第 3 章: 列挙型とコレクションで SWOT 分析"
description: "SWOT 分析・3C 分析・クロス SWOT を題材に、選べる値が決まっているものを列挙型にし、項目の集まりをリストと辞書で扱う。"
tags: [article,business-management-theory-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-05T00:00:00Z }
---

# 第 3 章: 列挙型とコレクションで SWOT 分析

## 3.1 この章の地図

この章では、戦略を立てる前の環境の分析に使う **SWOT 分析** と **3C 分析** をモデルにし、2 つを組み合わせて戦略の候補を作る **クロス SWOT** を関数にします。

第 2 章では、戦略の階層を文字列で持ち、`__post_init__` で 3 つのどれかを確かめました。この章では、「選べる値が決まっているもの」を **列挙型** にします。打ち間違えると、実行する前にエディタや型の検査が気づいてくれます。

| 項目 | 内容 |
| :--- | :--- |
| 企業経営理論の題材 | SWOT 分析（強み・弱み・機会・脅威）、内部環境と外部環境、3C 分析（顧客・競合・自社）、クロス SWOT |
| 新しく使う Python | `Enum`（列挙型）、`list`（リスト）と `dict`（辞書）、内包表記 |
| 新しく使うモデリング | 列挙型、コレクション（「いくつか持つ」関連） |
| 完成形 | `SwotKind`・`ThreeC`・`SwotItem`・`SwotAnalysis`・`CrossStrategy` と、関数 `cross_swot`。そのテスト |
| ファイル | 実装: `lib/chapter03/swot.py`／テスト: `test/chapter03/test_swot.py`（自分で書くときは `practice/chapter03/`） |
| 前提 | 第 2 章（値オブジェクト、`frozen=True`、`__post_init__`） |

### 用語とコードの対応

| 企業経営理論の言葉 | 意味 | コードの名前 |
| :--- | :--- | :--- |
| SWOT の区分 | 強み（Strength）・弱み（Weakness）・機会（Opportunity）・脅威（Threat） | `SwotKind` |
| 内部環境 | 自社がコントロールできるもの。強みと弱み | `SwotKind.is_internal()` |
| 外部環境 | 自社がコントロールできないもの。機会と脅威 | 内部環境でないもの |
| 3C | 顧客（Customer）・競合（Competitor）・自社（Company） | `ThreeC` |
| SWOT の項目 | 区分と、どの C から見つけたかと、内容 | `SwotItem` |
| SWOT 分析 | 項目の集まり | `SwotAnalysis` |
| クロス SWOT | 内部の項目と外部の項目を組み合わせて、戦略の候補を作ること | `cross_swot`、`CrossStrategy` |

## 3.2 予想する

1. 架空商事の SWOT 分析には、強みが 2 つ、弱みが 1 つ、機会が 2 つ、脅威が 1 つあります。クロス SWOT で、「強み × 機会」の組は何組できますか。「強み × 脅威」「弱み × 機会」「弱み × 脅威」はどうですか
2. 「通信販売が広がった」という機会を、3C の「自社」から見つけた項目として登録しようとしました。この章のモデルでは、登録できるでしょうか
3. **図を描く**: SWOT 分析（`SwotAnalysis`）・SWOT の項目（`SwotItem`）・SWOT の区分（`SwotKind`）・3C（`ThreeC`）のクラス図を描いてください。区分と 3C は列挙型で、値（強み・弱みなど）を箱の中に並べます。SWOT 分析から項目へ、項目から区分と 3C へ、矢印と多重度を描いてください

列挙型の枠の例です。

<!-- diagram: manual -->
```plantuml
@startuml
hide empty members
enum "?「SWOT の区分」" as Kind {
  ?
}
class "?「SWOT の項目」" as Item
class "?「SWOT 分析」" as Analysis
Analysis --> "?" Item
Item --> "?" Kind
note right of Kind
  enum の箱には、選べる値を並べる
end note
@enduml
```

## 3.3 SWOT 分析と 3C 分析の考え方

### SWOT 分析

**SWOT 分析** は、企業を取り巻く状況を、2 つの軸で 4 つに分けて整理します。

| | プラスの要因 | マイナスの要因 |
| :--- | :--- | :--- |
| 内部環境（自社） | 強み（S） | 弱み（W） |
| 外部環境（市場・競合・社会） | 機会（O） | 脅威（T） |

内部環境は、自社で変えられるもの（技術・販売網・人材など）です。外部環境は、自社では変えられないもの（顧客の好みの変化・競合の動き・法律の改正など）です。同じ「通信販売が広がった」でも、自社にとって追い風なら機会、自社が通信販売に出遅れているなら脅威にもなります。区分は、事実そのものではなく、**自社にとっての意味** で決めます。

### 3C 分析

**3C 分析** は、顧客（市場）・競合・自社の 3 つの視点で状況を集めます。顧客と競合は、第 1 章のステークホルダーのうち、戦略を考えるときに特に重要な 2 つです。

3C と SWOT は、次のようにつながります。

- 顧客と競合から見つけた事実は、外部環境（機会・脅威）になる
- 自社から見つけた事実は、内部環境（強み・弱み）になる

この章のモデルでは、このつながりを **SWOT の項目を作るときの規則** にします。強みを顧客から見つけた、という項目は作れません。

### クロス SWOT

SWOT 分析は整理の道具で、そのままでは戦略になりません。**クロス SWOT** は、内部の項目と外部の項目を組み合わせて、戦略の候補を作ります。この記事では、4 つの組み合わせを次のように呼びます（呼び名は資料によって違います）。

| 組み合わせ | この記事の呼び名 | 考えること |
| :--- | :--- | :--- |
| 強み × 機会 | 積極化 | 強みを活かして、機会をつかむ |
| 強み × 脅威 | 差別化 | 強みを活かして、脅威を避ける |
| 弱み × 機会 | 弱点強化 | 弱みを補って、機会を逃さない |
| 弱み × 脅威 | 防衛・撤退 | 弱みと脅威が重なる所から、守るか退く |

## 3.4 ドメインモデル

### 列挙型

**列挙型**（`Enum`）は、選べる値が決まっているものを表す型です。

```python
from enum import Enum


class Color(Enum):
    RED = "赤"
    BLUE = "青"


print(Color.RED)
print(Color.RED.value)
print(Color("青"))
print(Color.RED is Color.RED)
```

```text
Color.RED
赤
Color.BLUE
True
```

- `RED = "赤"` の 1 行が、選べる値（**メンバー**）1 つです。`RED` を名前、`"赤"` を値と呼びます
- `Color("青")` のように値から、メンバーを取り出せます
- メンバーは 1 つしかないので、比べるときは `==` ではなく `is`（同じものか）を使います

この連載では、名前を英語、値を理論の用語にします。クラス図では、`RED「赤」` のように並べて描きます。

### コレクションと内包表記

**リスト**（`list`）は順のある並び、**辞書**（`dict`）は「キー → 値」の対応表です。並びから条件に合うものだけを集めるときは、**内包表記** を使います。

```python
numbers = [3, 8, 1, 6]
print([n for n in numbers if n > 2])
print({n: n * 2 for n in numbers})
```

```text
[3, 8, 6]
{3: 6, 8: 16, 1: 2, 6: 12}
```

1 行目の `[n for n in numbers if n > 2]` は、「`numbers` の `n` を順に取り出し、`n > 2` のものだけを並べたリスト」です。次の `for` 文と同じ結果になります。

```text
result = []
for n in numbers:
    if n > 2:
        result.append(n)
```

`{キー: 値 for …}` と書くと、辞書を作ります。

### Red: SWOT の区分のテストを書く

`practice/chapter03/` を作り（`mkdir practice/chapter03`）、`practice/chapter03/test_swot.py` に次の内容を書きます。

<!-- replay: set practice/chapter03/test_swot.py -->
```python
import dataclasses

import pytest

from practice.chapter03.swot import SwotKind


def test_列挙型の値は理論の用語() -> None:
    assert SwotKind.STRENGTH.value == "強み"
    assert SwotKind("脅威") is SwotKind.THREAT


def test_強みと弱みは内部環境で機会と脅威は外部環境() -> None:
    internal = [kind for kind in SwotKind if kind.is_internal()]
    assert internal == [SwotKind.STRENGTH, SwotKind.WEAKNESS]


def test_強みと機会はプラスの要因() -> None:
    favorable = [kind for kind in SwotKind if kind.is_favorable()]
    assert favorable == [SwotKind.STRENGTH, SwotKind.OPPORTUNITY]
```

`for kind in SwotKind` は、列挙型のメンバーを、定義した順に 1 つずつ取り出します。2 つ目のテストは、「内部環境のメンバーだけを集めると、強みと弱みになる」ことを確かめます。`import dataclasses` は、後で使います。

`uv run pytest practice/chapter03` で実行します。

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter03.swot'
```

### Green: 列挙型を作る

`practice/chapter03/swot.py` に、メンバーだけの列挙型を書きます。

<!-- replay: set practice/chapter03/swot.py -->
```python
from dataclasses import dataclass
from enum import Enum


class SwotKind(Enum):
    """SWOT の区分"""

    STRENGTH = "強み"
    WEAKNESS = "弱み"
    OPPORTUNITY = "機会"
    THREAT = "脅威"
```

<!-- replay: run -->
```text
2 failed, 1 passed
```

内部環境かどうかと、プラスの要因かどうかを答えるメソッドを足します。列挙型にも、メソッドを書けます。

<!-- replay: set practice/chapter03/swot.py -->
```python
from dataclasses import dataclass
from enum import Enum


class SwotKind(Enum):
    """SWOT の区分"""

    STRENGTH = "強み"
    WEAKNESS = "弱み"
    OPPORTUNITY = "機会"
    THREAT = "脅威"

    def is_internal(self) -> bool:
        """内部環境（自社）の区分なら True。"""
        return self in (SwotKind.STRENGTH, SwotKind.WEAKNESS)

    def is_favorable(self) -> bool:
        """目標の達成にプラスの区分なら True。"""
        return self in (SwotKind.STRENGTH, SwotKind.OPPORTUNITY)
```

<!-- replay: run -->
```text
3 passed
```

`self in (A, B)` は、「自分が A か B のどちらかなら真」です。

### 3C と SWOT の項目

SWOT の項目は、区分・どの C から見つけたか・内容を持つ値オブジェクトにします。3C の規則（自社なら内部、顧客と競合なら外部）を、`__post_init__` で確かめます。

テストを先に書きます。`import` の行を書き換えます。

<!-- replay: imports practice/chapter03/test_swot.py -->
```python
import dataclasses

import pytest

from practice.chapter03.swot import SwotItem, SwotKind, ThreeC
```

末尾に足します。

<!-- replay: add practice/chapter03/test_swot.py -->
```python
def test_強みと弱みは自社から見つける() -> None:
    item = SwotItem(SwotKind.STRENGTH, ThreeC.COMPANY, "調理の技術")
    assert item.source is ThreeC.COMPANY
    with pytest.raises(ValueError, match="強みと弱みは自社"):
        SwotItem(SwotKind.WEAKNESS, ThreeC.CUSTOMER, "知名度が低い")


def test_機会と脅威は顧客と競合から見つける() -> None:
    assert SwotItem(SwotKind.THREAT, ThreeC.COMPETITOR, "海外の安い製品").text
    with pytest.raises(ValueError, match="機会と脅威は顧客と競合"):
        SwotItem(SwotKind.OPPORTUNITY, ThreeC.COMPANY, "工場が新しい")


def test_SWOTの項目は作った後で変えられない() -> None:
    item = SwotItem(SwotKind.STRENGTH, ThreeC.COMPANY, "調理の技術")
    with pytest.raises(dataclasses.FrozenInstanceError):
        item.text = "販売網"  # type: ignore[misc]
```

<!-- replay: run -->
```text
ImportError: cannot import name 'SwotItem'
```

実装の末尾に足します。

<!-- replay: add practice/chapter03/swot.py -->
```python
class ThreeC(Enum):
    """3C"""

    CUSTOMER = "顧客"
    COMPETITOR = "競合"
    COMPANY = "自社"


@dataclass(frozen=True)
class SwotItem:
    """SWOT の項目"""

    kind: SwotKind
    source: ThreeC
    text: str

    def __post_init__(self) -> None:
        if self.kind.is_internal() and self.source is not ThreeC.COMPANY:
            raise ValueError("強みと弱みは自社から見つける")
        if not self.kind.is_internal() and self.source is ThreeC.COMPANY:
            raise ValueError("機会と脅威は顧客と競合から見つける")
```

<!-- replay: run -->
```text
6 passed
```

項目の区分は文字列ではなく `SwotKind` なので、`SwotItem("強味", …)` のような打ち間違いは、型の検査（mypy）が実行の前に見つけます。第 2 章の `Strategy.level` との違いです。

### SWOT 分析を作る

SWOT 分析は、項目のリストを持ちます。区分を指定して項目を取り出すメソッドと、区分ごとの数を数えるメソッドを作ります。

テストで何度も使う項目を、ファイルの上の方に名前を付けて置きます。`import` の行を書き換えます。

<!-- replay: imports practice/chapter03/test_swot.py -->
```python
import dataclasses

import pytest

from practice.chapter03.swot import SwotAnalysis, SwotItem, SwotKind, ThreeC
```

末尾に、項目とテストを足します。

<!-- replay: add practice/chapter03/test_swot.py -->
```python
S1 = SwotItem(SwotKind.STRENGTH, ThreeC.COMPANY, "調理の技術")
S2 = SwotItem(SwotKind.STRENGTH, ThreeC.COMPANY, "業務用の販売網")
W1 = SwotItem(SwotKind.WEAKNESS, ThreeC.COMPANY, "家庭での知名度が低い")
O1 = SwotItem(SwotKind.OPPORTUNITY, ThreeC.CUSTOMER, "家で料理する人が増えた")
O2 = SwotItem(SwotKind.OPPORTUNITY, ThreeC.CUSTOMER, "通信販売が広がった")
T1 = SwotItem(SwotKind.THREAT, ThreeC.COMPETITOR, "海外の安い製品")


def test_区分を指定して項目を取り出す() -> None:
    analysis = SwotAnalysis([S1, W1, O1, S2])
    assert analysis.of(SwotKind.STRENGTH) == [S1, S2]


def test_区分ごとの項目の数は項目のない区分も0で数える() -> None:
    counts = SwotAnalysis([S1, S2, O1]).counts()
    assert counts == {
        SwotKind.STRENGTH: 2,
        SwotKind.WEAKNESS: 0,
        SwotKind.OPPORTUNITY: 1,
        SwotKind.THREAT: 0,
    }
```

<!-- replay: run -->
```text
ImportError: cannot import name 'SwotAnalysis'
```

実装の末尾に足します。

<!-- replay: add practice/chapter03/swot.py -->
```python
@dataclass
class SwotAnalysis:
    """SWOT 分析"""

    items: list[SwotItem]

    def of(self, kind: SwotKind) -> list[SwotItem]:
        return [item for item in self.items if item.kind is kind]

    def counts(self) -> dict[SwotKind, int]:
        return {kind: len(self.of(kind)) for kind in SwotKind}
```

<!-- replay: run -->
```text
8 passed
```

- `of` は、項目のうち、区分が `kind` のものだけを、元の順で並べたリストを返します
- `counts` は、区分ごとに `of` で取り出した数を、辞書にします。`for kind in SwotKind` で 4 つの区分をすべて回すので、項目のない区分も 0 で入ります
- `len(…)` は、リストの要素の数です

### クロス SWOT を作る

最後に、クロス SWOT です。戦略の 4 つの呼び名を列挙型にし、内部と外部の項目の **すべての組み合わせ** を作ります。

`import` の行を書き換えます。

<!-- replay: imports practice/chapter03/test_swot.py -->
```python
import dataclasses

import pytest

from practice.chapter03.swot import (
    CrossStrategy,
    SwotAnalysis,
    SwotItem,
    SwotKind,
    ThreeC,
    cross_swot,
)
```

末尾に足します。

<!-- replay: add practice/chapter03/test_swot.py -->
```python
def test_クロスSWOTは内部と外部の項目のすべての組み合わせを作る() -> None:
    pairs = cross_swot(SwotAnalysis([S1, S2, W1, O1, O2, T1]))
    assert {strategy: len(found) for strategy, found in pairs.items()} == {
        CrossStrategy.AGGRESSIVE: 4,
        CrossStrategy.DIFFERENTIATION: 2,
        CrossStrategy.TURNAROUND: 2,
        CrossStrategy.DEFENSIVE: 1,
    }


def test_クロスSWOTの組は内部の項目と外部の項目の順() -> None:
    pairs = cross_swot(SwotAnalysis([S1, S2, W1, O1, O2, T1]))
    assert pairs[CrossStrategy.AGGRESSIVE][0] == (S1, O1)
    assert pairs[CrossStrategy.DEFENSIVE] == [(W1, T1)]


def test_脅威がなければ脅威を使う戦略の組はない() -> None:
    pairs = cross_swot(SwotAnalysis([S1, W1, O1]))
    assert pairs[CrossStrategy.DIFFERENTIATION] == []
    assert pairs[CrossStrategy.DEFENSIVE] == []
```

<!-- replay: run -->
```text
ImportError: cannot import name 'CrossStrategy'
```

実装の末尾に足します。

<!-- replay: add practice/chapter03/swot.py -->
```python
class CrossStrategy(Enum):
    """クロス SWOT の戦略"""

    AGGRESSIVE = "積極化"
    DIFFERENTIATION = "差別化"
    TURNAROUND = "弱点強化"
    DEFENSIVE = "防衛・撤退"


# クロス SWOT の戦略ごとの、（内部の区分, 外部の区分）
CROSS_PAIRS = {
    CrossStrategy.AGGRESSIVE: (SwotKind.STRENGTH, SwotKind.OPPORTUNITY),
    CrossStrategy.DIFFERENTIATION: (SwotKind.STRENGTH, SwotKind.THREAT),
    CrossStrategy.TURNAROUND: (SwotKind.WEAKNESS, SwotKind.OPPORTUNITY),
    CrossStrategy.DEFENSIVE: (SwotKind.WEAKNESS, SwotKind.THREAT),
}


def cross_swot(
    analysis: SwotAnalysis,
) -> dict[CrossStrategy, list[tuple[SwotItem, SwotItem]]]:
    """戦略ごとに、内部の項目と外部の項目の、すべての組み合わせを返す。"""
    return {
        strategy: [
            (inner, outer)
            for inner in analysis.of(internal)
            for outer in analysis.of(external)
        ]
        for strategy, (internal, external) in CROSS_PAIRS.items()
    }
```

<!-- replay: run -->
```text
11 passed
```

- `CROSS_PAIRS` は、戦略ごとに「どの内部の区分と、どの外部の区分を組み合わせるか」を表す辞書です。組み合わせの規則を、関数の中の `if` ではなく **表** として書いています。表を見れば、4 つの戦略の定義が一目で分かります
- 内包表記の `for` を 2 つ重ねると、すべての組み合わせを作ります。`for inner in …` の中で `for outer in …` を回すので、強みが 2 つ、機会が 2 つなら、2 × 2 = 4 組です
- `for strategy, (internal, external) in CROSS_PAIRS.items()` は、辞書のキーと値を順に取り出し、値のタプルを 2 つの名前に分けます

### Refactor: 完成した実装

完成形 `lib/chapter03/swot.py` と見比べてください。章全体のテストは次のとおりです。

```bash
uv run pytest test/chapter03
```

```text
11 passed
```

### 予想の答え合わせ

完成した実装から **生成した** クラス図です。

<!-- diagram: ch03-swot -->
```plantuml
@startuml
title SWOT 分析（第 3 章）
hide empty members
class "SwotAnalysis「SWOT 分析」" as SwotAnalysis {
  + of(kind: SwotKind): list[SwotItem]
  + counts(): dict[SwotKind, int]
}
class "SwotItem「SWOT の項目」" as SwotItem {
  + text: str
}
enum "SwotKind「SWOT の区分」" as SwotKind {
  STRENGTH「強み」
  WEAKNESS「弱み」
  OPPORTUNITY「機会」
  THREAT「脅威」
}
enum "ThreeC「3C」" as ThreeC {
  CUSTOMER「顧客」
  COMPETITOR「競合」
  COMPANY「自社」
}
enum "CrossStrategy「クロス SWOT の戦略」" as CrossStrategy {
  AGGRESSIVE「積極化」
  DIFFERENTIATION「差別化」
  TURNAROUND「弱点強化」
  DEFENSIVE「防衛・撤退」
}
SwotAnalysis --> "*" SwotItem : items
SwotItem --> "1" SwotKind : kind
SwotItem --> "1" ThreeC : source
@enduml
```

見比べる観点です。

- **列挙型の箱**: `enum` の箱には、属性ではなく、選べる値（メンバー）が並びます
- **多重度**: SWOT 分析は項目を `*`（いくつでも）持ち、項目は区分と 3C をちょうど `1` つずつ持ちます。コードの `list[SwotItem]` と `SwotKind` の違いが、図では `*` と `1` の違いになります
- **3C から SWOT へのつながり**: 項目から 3C への関連 `source` が、「どの C から見つけたか」を表します。自社なら内部、という規則は、図には描かれず、コードの `__post_init__` にあります。図は構造を、テストは規則を表します
- **クロス SWOT の戦略**: `CrossStrategy` は、ほかのクラスから関連がありません。関数 `cross_swot` の結果の辞書のキーとして使うだけだからです

架空商事の SWOT 分析から生成したオブジェクト図です。区分と 3C は、オブジェクト図では値として書きます。

<!-- diagram: ch03-swot-objects -->
```plantuml
@startuml
title 架空商事の SWOT 分析（第 3 章）
object ":SwotAnalysis「SWOT 分析」" as o1 {
}
object ":SwotItem「SWOT の項目」" as o2 {
  kind = STRENGTH「強み」
  source = COMPANY「自社」
  text = '調理の技術'
}
object ":SwotItem「SWOT の項目」" as o3 {
  kind = WEAKNESS「弱み」
  source = COMPANY「自社」
  text = '家庭での知名度が低い'
}
object ":SwotItem「SWOT の項目」" as o4 {
  kind = OPPORTUNITY「機会」
  source = CUSTOMER「顧客」
  text = '家で料理する人が増えた'
}
object ":SwotItem「SWOT の項目」" as o5 {
  kind = THREAT「脅威」
  source = COMPETITOR「競合」
  text = '海外の安い製品'
}
o1 --> o2 : items
o1 --> o3 : items
o1 --> o4 : items
o1 --> o5 : items
@enduml
```

数値の問いを確かめます。次の内容を `practice/chapter03/answer.py` に保存して、`uv run python -m practice.chapter03.answer` で実行します。

```python
from lib.chapter03.swot import SwotAnalysis, SwotItem, SwotKind, ThreeC, cross_swot

analysis = SwotAnalysis(
    [
        SwotItem(SwotKind.STRENGTH, ThreeC.COMPANY, "調理の技術"),
        SwotItem(SwotKind.STRENGTH, ThreeC.COMPANY, "業務用の販売網"),
        SwotItem(SwotKind.WEAKNESS, ThreeC.COMPANY, "家庭での知名度が低い"),
        SwotItem(SwotKind.OPPORTUNITY, ThreeC.CUSTOMER, "家で料理する人が増えた"),
        SwotItem(SwotKind.OPPORTUNITY, ThreeC.CUSTOMER, "通信販売が広がった"),
        SwotItem(SwotKind.THREAT, ThreeC.COMPETITOR, "海外の安い製品"),
    ]
)
for strategy, pairs in cross_swot(analysis).items():
    print(strategy.value, len(pairs))
try:
    SwotItem(SwotKind.OPPORTUNITY, ThreeC.COMPANY, "通信販売が広がった")
except ValueError as error:
    print(error)
```

```text
積極化 4
差別化 2
弱点強化 2
防衛・撤退 1
機会と脅威は顧客と競合から見つける
```

- 1 つ目の問い: 組の数は、内部の項目の数 × 外部の項目の数です。強み 2 × 機会 2 = 4、強み 2 × 脅威 1 = 2、弱み 1 × 機会 2 = 2、弱み 1 × 脅威 1 = 1 です
- 2 つ目の問い: 登録できません。機会は外部環境なので、自社から見つけた項目にはできないからです。`try:` と `except ValueError as error:` は、エラーを受け止めて、その説明文を表示する書き方です（第 16 章で詳しく扱います）

組の数は、項目が増えると掛け算で増えます。実際の分析では、すべての組を戦略にするのではなく、意味のある組を選んで戦略の候補にします。

## 3.5 規則で言うと

1. **選べる値が決まっているものは、列挙型にする。** 打ち間違いを、実行の前に見つけられる
2. **組み合わせの規則は、表（辞書）にする。** `if` を重ねるより、規則の全体が読みやすい
3. **構造は図に、規則はテストに書く。** 「自社なら内部」は、クラス図には描けない

| 混同しやすい点 | モデルの違い |
| :--- | :--- |
| 内部環境と外部環境 | 区分の属性 `is_internal()` で分かれる。自社でコントロールできるか、で決まる |
| 機会と脅威 | 同じ事実でも、自社にとってプラスかマイナスかで区分が変わる。モデルでは、事実（`text`）と区分（`kind`）を別の属性にしている |
| SWOT と 3C | 3C は「どこから事実を集めるか」（`source`）、SWOT は「その事実が自社にとって何か」（`kind`）。1 つの項目が両方を持つ |
| 文字列と列挙型 | 第 2 章の `Strategy.level`（文字列）は、作るときまで誤りに気づかない。列挙型は、選べる値の外を書けない |

**このモデルが成り立たない場面**: この章のモデルでは、1 つの項目は 1 つの区分にしか入りません。「通信販売が広がった」が、ある事業には機会で、別の事業には脅威になる、という場合は、事業ごとに別の SWOT 分析を作る必要があります（事業は第 6 章）。また、PEST 分析（政治・経済・社会・技術）のように、外部環境をさらに細かく分ける見方は、このモデルには入っていません。

## 3.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、`SwotKind` と `SwotAnalysis.of` を書いてください |
| 生成 | SWOT 分析から、外部環境の項目だけを集めるメソッドと同じ働きの関数 `external_items(analysis: SwotAnalysis) -> list[SwotItem]` を、テストから書いてください |
| 交互 | 第 2 章の `Strategy.level` を、列挙型 `StrategyLevel` を使って書き直すとき、`__post_init__` の確認は要るでしょうか |
| 図 | 架空商事の SWOT 分析に「業務用の販売網」（強み・自社）を足したときの、オブジェクト図を描いてください（箱を 1 つと、矢印を 1 本足します） |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 列挙型のメンバーの値が理論の用語になっているか、`of` が元の順を保っているかを確かめてください。

    **生成**: 内部環境でない項目を集めます。

    ```python
    def external_items(analysis: SwotAnalysis) -> list[SwotItem]:
        return [item for item in analysis.items if not item.kind.is_internal()]


    def test_外部環境の項目だけを集める() -> None:
        strength = SwotItem(SwotKind.STRENGTH, ThreeC.COMPANY, "調理の技術")
        threat = SwotItem(SwotKind.THREAT, ThreeC.COMPETITOR, "海外の安い製品")
        assert external_items(SwotAnalysis([strength, threat])) == [threat]
    ```

    **交互**: 要りません。属性の型が `StrategyLevel` なら、3 つのメンバーのどれかしか入らないからです（型の検査をしない実行では、別の値を渡せてしまうので、厳密にするなら確認を残します）。

    ```python
    class StrategyLevel(Enum):
        CORPORATE = "全社戦略"
        BUSINESS = "事業戦略"
        FUNCTIONAL = "機能戦略"


    def test_交互の解答() -> None:
        assert StrategyLevel("事業戦略") is StrategyLevel.BUSINESS
    ```

    **図**: `:SwotItem「SWOT の項目」` の箱を 1 つ足し、`kind = STRENGTH「強み」`、`source = COMPANY「自社」`、`text = '業務用の販売網'` を書きます。SWOT 分析の箱から、`items` の矢印を 1 本足します。クラス図は変わりません（`*` は、いくつでもよいからです）。

## 3.7 振り返り

- 予想した組の数は合っていましたか。掛け算になることに、気づきましたか
- 3C と SWOT のつながりを、`__post_init__` の規則にしたことで、何が防げるようになりましたか
- 身の回りで、列挙型にできそうなもの（選べる値が決まっているもの）を 3 つ挙げてください

## 3.8 まとめ

- SWOT の区分・3C・クロス SWOT の戦略を、列挙型にした
- SWOT の項目に、どの C から見つけたかを持たせ、内部と外部の規則を `__post_init__` で確かめた
- 項目の集まりをリストで持ち、内包表記で取り出し・数え・組み合わせた

第 4 章では、順序のある判定を学び、VRIO 分析で経営資源の強さを判定します。

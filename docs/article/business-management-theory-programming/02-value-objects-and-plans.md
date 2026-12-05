---
type: Article
title: "第 2 章: 値オブジェクトと経営計画"
description: "経営理念・ビジョン・戦略・計画の階層と、計画の期間・ローリングプランを題材に、値で比べて作った後で変えない「値オブジェクト」を作り、クラス図とオブジェクト図で表す。"
tags: [article,business-management-theory-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-05T00:00:00Z }
---

# 第 2 章: 値オブジェクトと経営計画

## 2.1 この章の地図

この章では、企業の **経営計画** を、いくつかのクラスに分けてモデルにします。そこで使うのが、**値オブジェクト** という設計の道具です。金額や期間のように、「値そのもの」に意味があり、作った後で変えないクラスのことです。

前の章では、企業を 1 つのクラスにしました。

<!-- diagram: ch01-company -->
```plantuml
@startuml
title 企業（第 1 章）
hide empty members
class "Company「企業」" as Company {
  + name: str
  + sales: int
  + purchases: int
  + value_added(): int
  + value_added_ratio(): float
}
@enduml
```

この章では、クラスが 4 つになり、クラスどうしの **関連**（矢印）が出てきます。

| 項目 | 内容 |
| :--- | :--- |
| 企業経営理論の題材 | 経営理念 → ビジョン → 戦略 → 計画の階層、戦略の 3 階層（全社・事業・機能）、計画の期間（短期・中期・長期）、ローリングプランとコンティンジェンシープラン |
| 新しく使う Python | `@dataclass(frozen=True)`、`__post_init__`、`@property`、`dataclasses.replace` |
| 新しく使うモデリング | 値オブジェクト、関連と多重度、オブジェクト図 |
| 完成形 | `Money`・`PlanPeriod`・`Strategy`・`ManagementPlan` の 4 つのクラスと、そのテスト |
| ファイル | 実装: `lib/chapter02/plan.py`／テスト: `test/chapter02/test_plan.py`（自分で書くときは `practice/chapter02/`） |
| 前提 | 第 1 章（テストの書き方、`@dataclass`、クラス図の 3 段） |

### 用語とコードの対応

| 企業経営理論の言葉 | 意味 | コードの名前 |
| :--- | :--- | :--- |
| 経営理念 | 企業が何のために存在するか。めったに変えない | `ManagementPlan.philosophy` |
| ビジョン | 理念に向けて、将来どうなりたいか | `ManagementPlan.vision` |
| 戦略 | ビジョンに近づくための、大きな方針 | `Strategy` |
| 戦略の階層 | 全社戦略・事業戦略・機能戦略の 3 つ | `Strategy.level` |
| 計画期間 | 計画が対象にする年の範囲 | `PlanPeriod` |
| 短期・中期・長期 | 計画期間の長さによる区分 | `PlanPeriod.horizon()` |
| 売上高の目標 | 計画期間で目指す売上高 | `ManagementPlan.sales_target`（`Money`） |
| ローリングプラン | 毎年、期間をずらして計画を作り直すこと | `ManagementPlan.rolled()` |

## 2.2 予想する

コードを読む前に、次の問いに自分で答えてください。

1. 2027 年から 3 年間の計画があります。終わりの年は何年ですか。また、短期・中期・長期のどれですか（2.3 の区分を使います）
2. この計画を、1 年後にローリングしました。新しい計画期間は、何年から何年ですか
3. 500 万円を表す `Money(500)` を 2 つ作って `==` で比べると、`True` と `False` のどちらになりますか
4. **図を描く**: 経営計画（`ManagementPlan`）・戦略（`Strategy`）・計画期間（`PlanPeriod`）・金額（`Money`）の 4 つのクラスのクラス図を描いてください。経営計画は、理念・ビジョン・いくつかの戦略・計画期間・売上高の目標を持ちます。経営計画から、ほかの 3 つのクラスへ矢印を引き、矢印の先に「いくつ持つか」（1 か、複数を表す `*`）を書いてください

図の枠の例です。

<!-- diagram: manual -->
```plantuml
@startuml
hide empty members
class "?「経営計画」" as Plan
class "?「戦略」" as Strategy
class "?「計画期間」" as Period
class "?「金額」" as Money
Plan --> "?" Strategy
Plan --> "?" Period
Plan --> "?" Money
note bottom of Plan
  属性と操作を書き入れ、
  矢印の先の「?」に 1 か * を書く
end note
@enduml
```

## 2.3 経営理念から計画までの考え方

### 理念・ビジョン・戦略・計画の階層

企業の方向づけは、変わりにくいものから変わりやすいものへ、次の順に階層をなします。

<!-- diagram: manual -->
```plantuml
@startuml
title 理念から計画までの階層
rectangle "経営理念\n何のために存在するか" as P
rectangle "ビジョン\n将来どうなりたいか" as V
rectangle "戦略\nどうやって近づくか" as S
rectangle "計画\nいつまでに何をするか" as L
P -down-> V
V -down-> S
S -down-> L
@enduml
```

上ほど抽象的で長く変わらず、下ほど具体的で、見直しも多くなります。計画は、戦略を年度や数値に落としたものです。この章では、計画に **期間** と **売上高の目標** を持たせます。

### 戦略の 3 階層

戦略は、どの範囲を決めるかで、3 つの階層に分けます。

| 階層 | 決めること | 例（架空商事） |
| :--- | :--- | :--- |
| 全社戦略 | どの事業を行うか。経営資源をどの事業に配分するか | 調理家電に経営資源を集中する |
| 事業戦略 | 1 つの事業で、どう競争するか | 家庭用調理家電で首位になる |
| 機能戦略 | 生産・販売・人事などの機能を、どう動かすか | 通信販売の比率を高める |

似た 3 つの区分に、**意思決定の 3 階層**（戦略的意思決定・管理的意思決定・業務的意思決定）があります。こちらは「何を決めるか」の性質による区分で、戦略の 3 階層は「戦略が対象にする範囲」による区分です（2.5 で表にします）。

### 計画の期間

計画は、対象にする期間の長さで呼び分けます。何年からを中期とするかは資料によって違うので、この記事では次の区分を **この記事の定義** として使います。

| 区分 | 期間 |
| :--- | :--- |
| 短期 | 1 年 |
| 中期 | 2〜5 年 |
| 長期 | 6 年以上 |

### ローリングプランとコンティンジェンシープラン

中期の計画は、作った後で状況が変わります。そこで、毎年、期間を 1 年ずらして計画を作り直します。これが **ローリングプラン** です。たとえば 2027〜2029 年の計画を、1 年後に 2028〜2030 年の計画に作り直します。理念とビジョンはそのままで、期間と目標が新しくなります。

**コンティンジェンシープラン** は、災害や大口の顧客の倒産のような、起きるかもしれない出来事に備えて、前もって用意しておく別の計画です。ローリングプランが **定期的に** 作り直すのに対し、コンティンジェンシープランは **出来事が起きたとき** に切り替えます（2.5 で表にします）。

## 2.4 ドメインモデル

### 値オブジェクト

この章のクラスは、すべて **値オブジェクト** にします。値オブジェクトは、次の 3 つの性質を持つクラスです。

| 性質 | 意味 | Python での書き方 |
| :--- | :--- | :--- |
| 値で比べる | 属性の値がすべて同じなら、等しい | `@dataclass` は、`==` を属性の比較にする |
| 作った後で変えない | 変えたいときは、新しく作る | `@dataclass(frozen=True)` |
| 作るときに正しさを確かめる | おかしな値では、作らせない | `__post_init__` で確かめる |

500 万円は、いつどこで作っても 500 万円です。「どの 500 万円か」を区別する必要はありません。金額や期間は、値オブジェクトに向いています。第 6 章では、これと対になる **エンティティ**（番号で区別するもの）を学びます。

### 新しく使う書き方

| 書き方 | 意味 |
| :--- | :--- |
| `@dataclass(frozen=True)` | 作った後で、属性に代入できないクラスにする。代入すると `FrozenInstanceError` が起きる |
| `def __post_init__(self) -> None:` | `@dataclass` のクラスで、作った直後に呼ばれるメソッド。値を確かめて、おかしければ `raise` する |
| `@property` | メソッドを、属性のように括弧なしで読めるようにする。クラス図では `/ 名前`（計算で求める属性）と書く |
| `dataclasses.replace(元, 属性=値)` | 元のインスタンスの、一部の属性だけを変えた **新しい** インスタンスを作る |
| `tuple[Strategy, ...]` | `Strategy` をいくつか並べた、変えられない並び（タプル）。`(a, b)` と書く |
| `"PlanPeriod"`（型ヒントの文字列） | クラスの中で、そのクラス自身を型に使うときは、名前を文字列で書く |

### Red: 金額のテストを書く

最初に、金額 `Money` を作ります。

1. 章のディレクトリを作ります。

    ```bash
    mkdir practice/chapter02
    ```

2. `practice/chapter02/test_plan.py` を作って、次の内容を書きます。

    <!-- replay: set practice/chapter02/test_plan.py -->
    ```python
    import dataclasses

    import pytest

    from practice.chapter02.plan import Money


    def test_同じ金額の金額は等しい() -> None:
        assert Money(500) == Money(500)
        assert Money(500) != Money(400)


    def test_金額は0以上でなければならない() -> None:
        with pytest.raises(ValueError, match="金額は 0 以上"):
            Money(-1)
    ```

3. `uv run pytest practice/chapter02` で実行します。

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter02.plan'
```

### Green: 値で比べるクラス

`practice/chapter02/plan.py` を作り、属性 1 つのクラスを書きます。

<!-- replay: set practice/chapter02/plan.py -->
```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Money:
    """金額"""

    amount: int
```

<!-- replay: run -->
```text
1 failed, 1 passed
```

1 つ目のテストは、もう通りました。`@dataclass` が、`==` を「属性の値が同じか」で比べるようにしてくれるからです。2 つ目は、負の金額を作れてしまうので失敗します。

作った直後に値を確かめる `__post_init__` を足します。

<!-- replay: set practice/chapter02/plan.py -->
```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Money:
    """金額"""

    amount: int

    def __post_init__(self) -> None:
        if self.amount < 0:
            raise ValueError("金額は 0 以上でなければならない")
```

<!-- replay: run -->
```text
2 passed
```

境界の 0 と、作った後で変えられないことも、テストで確かめます。末尾に足します。

<!-- replay: add practice/chapter02/test_plan.py -->
```python
def test_金額は0でもよい() -> None:
    assert Money(0).amount == 0


def test_金額は作った後で変えられない() -> None:
    money = Money(500)
    with pytest.raises(dataclasses.FrozenInstanceError):
        money.amount = 600  # type: ignore[misc]
```

<!-- replay: run -->
```text
4 passed
```

`# type: ignore[misc]` は、型の検査（mypy）に「わざと代入している」と伝える印です。テストの実行には関係しません。

`frozen=True` を外すと、2 つ目のテストが失敗します。値オブジェクトは、変えたいときは新しく作ります。こうしておくと、ある場所で金額を書き換えたせいで、同じ金額を使う別の場所の値まで変わる、という事故が起きません。

### 計画期間を作る

計画期間 `PlanPeriod` は、始まりの年と年数を持ちます。終わりの年は、2 つから計算で求めます。区分（短期・中期・長期）も求めます。テストを先に書きます。`import` の行を書き換えます。

<!-- replay: imports practice/chapter02/test_plan.py -->
```python
import dataclasses

import pytest

from practice.chapter02.plan import Money, PlanPeriod
```

末尾に足します。区分のテストは、境界（1 年と 2 年、5 年と 6 年）の両側を入れます。

<!-- replay: add practice/chapter02/test_plan.py -->
```python
def test_計画期間の終わりの年は始まりの年に年数を足して1を引いた年() -> None:
    assert PlanPeriod(start_year=2027, years=3).end_year == 2029


def test_計画期間は1年以上でなければならない() -> None:
    with pytest.raises(ValueError, match="1 年以上"):
        PlanPeriod(start_year=2027, years=0)


def test_1年の計画は短期() -> None:
    assert PlanPeriod(start_year=2027, years=1).horizon() == "短期"


def test_2年から5年の計画は中期() -> None:
    assert PlanPeriod(start_year=2027, years=2).horizon() == "中期"
    assert PlanPeriod(start_year=2027, years=5).horizon() == "中期"


def test_6年以上の計画は長期() -> None:
    assert PlanPeriod(start_year=2027, years=6).horizon() == "長期"


def test_ローリングすると期間の長さを保ったまま1年後ろにずれる() -> None:
    period = PlanPeriod(start_year=2027, years=3)
    assert period.rolled() == PlanPeriod(start_year=2028, years=3)
    assert period == PlanPeriod(start_year=2027, years=3)
```

<!-- replay: run -->
```text
ImportError: cannot import name 'PlanPeriod'
```

最後のテストの 2 行目は、ローリングした後も、元の期間が変わっていないことを確かめます。`rolled()` は、元を書き換えずに、新しい期間を返します。

実装の末尾に足します。

<!-- replay: add practice/chapter02/plan.py -->
```python
@dataclass(frozen=True)
class PlanPeriod:
    """計画期間"""

    start_year: int
    years: int

    def __post_init__(self) -> None:
        if self.years < 1:
            raise ValueError("計画期間は 1 年以上でなければならない")

    @property
    def end_year(self) -> int:
        return self.start_year + self.years - 1

    def horizon(self) -> str:
        """短期（1 年）・中期（2〜5 年）・長期（6 年以上）を返す。この記事の定義。"""
        if self.years <= 1:
            return "短期"
        if self.years <= 5:
            return "中期"
        return "長期"

    def rolled(self) -> "PlanPeriod":
        """期間の長さを保ったまま、1 年後ろにずらした期間を返す。"""
        return PlanPeriod(self.start_year + 1, self.years)
```

<!-- replay: run -->
```text
10 passed
```

- `end_year` は `@property` なので、`period.end_year` と括弧なしで読みます。終わりの年は、始まりの年と年数から必ず決まるので、属性として別に持ちません（第 1 章の「計算で求められる値を、属性として二重に持たない」）
- `horizon()` は、上から順に条件を調べ、当てはまったところで `return` します。1 年以下なら短期、そうでなく 5 年以下なら中期、どちらでもなければ長期です（判定の順は第 4 章で詳しく扱います）
- `rolled()` の戻り値の型 `"PlanPeriod"` は文字列です。クラスの定義の途中では、`PlanPeriod` という名前がまだできていないからです

### 戦略と経営計画を作る

戦略 `Strategy` は、階層と内容を持ちます。階層は、3 つのどれかに限ります。経営計画 `ManagementPlan` は、理念・ビジョン・戦略の並び・計画期間・売上高の目標を持ちます。

テストを先に書きます。`import` の行を書き換えます。

<!-- replay: imports practice/chapter02/test_plan.py -->
```python
import dataclasses

import pytest

from practice.chapter02.plan import ManagementPlan, Money, PlanPeriod, Strategy
```

末尾に足します。`_plan()` は、テストで使う経営計画を作る補助の関数です。名前が `test_` で始まらないので、pytest はテストとして実行しません。

<!-- replay: add practice/chapter02/test_plan.py -->
```python
def test_戦略の階層は全社と事業と機能のどれか() -> None:
    strategy = Strategy(level="事業戦略", statement="家庭用で首位になる")
    assert strategy.level == "事業戦略"
    with pytest.raises(ValueError, match="戦略の階層"):
        Strategy(level="部門戦略", statement="家庭用で首位になる")


def test_計画期間と戦略も作った後で変えられない() -> None:
    period = PlanPeriod(start_year=2027, years=3)
    with pytest.raises(dataclasses.FrozenInstanceError):
        period.years = 5  # type: ignore[misc]
    strategy = Strategy(level="全社戦略", statement="調理家電に集中する")
    with pytest.raises(dataclasses.FrozenInstanceError):
        strategy.level = "事業戦略"  # type: ignore[misc]


def _plan() -> ManagementPlan:
    return ManagementPlan(
        philosophy="食の時間を、もっと楽しく",
        vision="家庭の台所の定番になる",
        strategies=(Strategy(level="全社戦略", statement="調理家電に集中する"),),
        period=PlanPeriod(start_year=2027, years=3),
        sales_target=Money(9000),
    )


def test_経営計画をローリングすると理念とビジョンと戦略はそのまま() -> None:
    rolled = _plan().rolled(sales_target=Money(9500))
    assert rolled.philosophy == "食の時間を、もっと楽しく"
    assert rolled.vision == "家庭の台所の定番になる"
    assert rolled.strategies == _plan().strategies


def test_経営計画をローリングすると期間がずれて目標が新しくなる() -> None:
    plan = _plan()
    rolled = plan.rolled(sales_target=Money(9500))
    assert rolled.period == PlanPeriod(start_year=2028, years=3)
    assert rolled.sales_target == Money(9500)
    assert plan.sales_target == Money(9000)


def test_経営計画も作った後で変えられない() -> None:
    plan = _plan()
    with pytest.raises(dataclasses.FrozenInstanceError):
        plan.vision = "世界一になる"  # type: ignore[misc]
```

`strategies=(Strategy(...),)` の最後の `,` は、要素が 1 つのタプルを作る書き方です（`(a)` は、ただの括弧になります）。

<!-- replay: run -->
```text
ImportError: cannot import name 'ManagementPlan'
```

実装の先頭の `import` を書き換え、階層の一覧を表す定数を足します。

<!-- replay: imports practice/chapter02/plan.py -->
```python
from dataclasses import dataclass, replace

STRATEGY_LEVELS = ("全社戦略", "事業戦略", "機能戦略")
```

末尾に、2 つのクラスを足します。

<!-- replay: add practice/chapter02/plan.py -->
```python
@dataclass(frozen=True)
class Strategy:
    """戦略"""

    level: str
    statement: str

    def __post_init__(self) -> None:
        if self.level not in STRATEGY_LEVELS:
            raise ValueError(f"戦略の階層は {STRATEGY_LEVELS} のどれか")


@dataclass(frozen=True)
class ManagementPlan:
    """経営計画"""

    philosophy: str
    vision: str
    strategies: tuple[Strategy, ...]
    period: PlanPeriod
    sales_target: Money

    def rolled(self, sales_target: Money) -> "ManagementPlan":
        """期間を 1 年ずらし、売上高の目標を見直した、新しい計画を返す。"""
        return replace(self, period=self.period.rolled(), sales_target=sales_target)
```

<!-- replay: run -->
```text
15 passed
```

- `self.level not in STRATEGY_LEVELS` は、「階層が、一覧のどれでもない」ときに真になります
- `f"…{STRATEGY_LEVELS}…"` は、文字列の中に値を埋め込む書き方（f 文字列）です
- `replace(self, period=..., sales_target=...)` は、理念・ビジョン・戦略はそのままで、期間と目標だけを変えた **新しい** 経営計画を作ります。元の計画は変わりません

階層を文字列で持つと、`"事業戦略"` を `"事業戦力"` と打ち間違えても、実行するまで気づきません。`__post_init__` で確かめていますが、選べる値が決まっているものには、もっとよい書き方があります。第 3 章の **列挙型** です。

### Refactor: 完成した実装

これで、完成形と同じになりました。`practice/chapter02/plan.py` を、完成形 `lib/chapter02/plan.py` と見比べてください。

章全体のテストは次のとおりです。

```bash
uv run pytest test/chapter02
```

```text
15 passed
```

### 予想の答え合わせ

完成した 4 つのクラスから **生成した** クラス図です。手で描いた図と見比べてください。

<!-- diagram: ch02-plan -->
```plantuml
@startuml
title 経営計画（第 2 章）
hide empty members
class "ManagementPlan「経営計画」" as ManagementPlan {
  + philosophy: str
  + vision: str
  + rolled(sales_target: Money): ManagementPlan
}
class "Strategy「戦略」" as Strategy {
  + level: str
  + statement: str
}
class "PlanPeriod「計画期間」" as PlanPeriod {
  + start_year: int
  + years: int
  + / end_year: int
  + horizon(): str
  + rolled(): PlanPeriod
}
class "Money「金額」" as Money {
  + amount: int
}
ManagementPlan --> "*" Strategy : strategies
ManagementPlan --> "1" PlanPeriod : period
ManagementPlan --> "1" Money : sales_target
@enduml
```

見比べる観点です。

- **関連と属性の違い**: 経営計画の箱の中に `period: PlanPeriod` と書かず、`PlanPeriod` への矢印にしています。属性の型が、図にある別のクラスのときは、矢印（**関連**）で描きます。矢印の横の `period` は、その関連の名前（コードの属性の名前）です
- **多重度**: 矢印の先の `1` は「ちょうど 1 つ」、`*` は「いくつでも（0 個も含む）」です。コードの型 `tuple[Strategy, ...]` が `*` に、`PlanPeriod` が `1` に対応します
- **計算で求める属性**: `/ end_year` の `/` は、ほかの属性から計算で求める属性（導出属性）の印です。`@property` が、これになります

次の図は、架空商事の経営計画を 1 つ作って、その **インスタンス** から生成した **オブジェクト図** です。クラス図が「型紙」なのに対して、オブジェクト図は「型紙から作った 1 つの例」を描きます。

<!-- diagram: ch02-plan-objects -->
```plantuml
@startuml
title 架空商事の経営計画（第 2 章）
object ":ManagementPlan「経営計画」" as o1 {
  philosophy = '食の時間を、もっと楽しく'
  vision = '家庭の台所の定番になる'
}
object ":Strategy「戦略」" as o2 {
  level = '全社戦略'
  statement = '調理家電に経営資源を集中する'
}
object ":Strategy「戦略」" as o3 {
  level = '事業戦略'
  statement = '家庭用調理家電で首位になる'
}
object ":PlanPeriod「計画期間」" as o4 {
  start_year = 2027
  years = 3
}
object ":Money「金額」" as o5 {
  amount = 9000
}
o1 --> o2 : strategies
o1 --> o3 : strategies
o1 --> o4 : period
o1 --> o5 : sales_target
@enduml
```

- 箱の名前の先頭の `:` は、「このクラスの、名前のないインスタンス」という印です
- クラス図の `*` は、オブジェクト図では、同じ名前（`strategies`）の矢印が何本も出ることになります。ここでは戦略が 2 つです

次に、数値の問いを確かめます。次の内容を `practice/chapter02/answer.py` に保存して、`uv run python -m practice.chapter02.answer` で実行します。

```python
from lib.chapter02.plan import Money, PlanPeriod

period = PlanPeriod(start_year=2027, years=3)
print(period.end_year)
print(period.horizon())
print(period.rolled())
print(Money(500) == Money(500))
```

```text
2029
中期
PlanPeriod(start_year=2028, years=3)
True
```

- 1 つ目の問い: 2027・2028・2029 の 3 年なので、終わりの年は 2029 年です。2027 + 3 = 2030 としないよう、1 を引きます。3 年は中期です
- 2 つ目の問い: 2028〜2030 年です。`print` で表示すると、`@dataclass` が属性の名前と値を並べてくれます
- 3 つ目の問い: `True` です。値オブジェクトは、別々に作っても、値が同じなら等しくなります

## 2.5 規則で言うと

1. **値に意味があるものは、値オブジェクトにする。** 値で比べ、作った後で変えず、作るときに正しさを確かめる
2. **変えたいときは、新しく作る。** `rolled()` や `replace` のように、元を残して新しいインスタンスを返す
3. **属性の型が別のクラスなら、クラス図では関連で描く。** 多重度は、型（1 つか、並びか）から決まる

| 混同しやすい点 | モデルの違い |
| :--- | :--- |
| 戦略の 3 階層と意思決定の 3 階層 | 戦略の 3 階層は「戦略が対象にする範囲」（会社全体・1 つの事業・1 つの機能）、意思決定の 3 階層は「決めることの性質」（戦略的・管理的・業務的）。この章のモデルでは、前者を `Strategy.level` にしました。後者を持たせるなら、別の属性になります |
| ローリングプランとコンティンジェンシープラン | ローリングプランは **定期的に** 期間をずらした新しい計画を作る（`rolled()`。毎年呼ぶ）。コンティンジェンシープランは、**出来事が起きたとき** に切り替える、前もって用意した別の計画。モデルにするなら、経営計画が「切り替え先の計画」と「切り替える出来事」を持つ関連になります（練習問題） |
| 経営理念とビジョン | 理念は「何のために」で、めったに変えない。ビジョンは「将来どうなりたいか」で、時期を区切って見直す。この章のモデルでは、どちらもローリングしても変えない属性にしました |
| クラス図とオブジェクト図 | クラス図は型（属性の名前と型、多重度）、オブジェクト図は具体的な値（`years = 3`）を描く |

**このモデルが成り立たない場面**: この章の `Money` は、単位（円・ドル）を持たず、すべて万円とみなしています。通貨の違う金額を足すと、誤った結果になります。また、`PlanPeriod` は年単位で、半期や月の計画は表せません。期間の区分（中期を 2〜5 年とする）は、この記事の定義です。

## 2.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、`Money` と `PlanPeriod` を、テストから書き直してください |
| 生成 | 2 つの金額を足した金額を返す関数 `add_money(a: Money, b: Money) -> Money` を、テストから書いてください |
| 多様 | 2026 年から 6 年間の計画の、終わりの年と区分を、手で求めてから確かめてください |
| 図 | 経営計画が、コンティンジェンシープラン（切り替え先の経営計画）を 0 個か 1 個持てるように広げたときの、クラス図を描いてください |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 次の 3 点を確かめてください。

    - `@dataclass(frozen=True)` を付けたか
    - `__post_init__` で、金額は 0 以上、期間は 1 年以上を確かめたか
    - `end_year` を属性として持たず、`@property` で求めたか

    **生成**: 足した結果も値オブジェクトなので、新しい `Money` を返します。

    ```python
    def add_money(a: Money, b: Money) -> Money:
        return Money(a.amount + b.amount)


    def test_金額を足すと新しい金額になる() -> None:
        assert add_money(Money(300), Money(200)) == Money(500)
    ```

    **多様**: 2026・2027・…・2031 の 6 年なので、終わりの年は 2031 年、区分は長期です。

    ```python
    def test_多様の解答() -> None:
        period = PlanPeriod(start_year=2026, years=6)
        assert period.end_year == 2031
        assert period.horizon() == "長期"
    ```

    **図**: 経営計画から経営計画自身への矢印を足し、多重度を `0..1`（0 個か 1 個）にします。コードでは、属性 `contingency: ManagementPlan | None` になります。切り替える出来事も持たせるなら、`trigger: str` を属性に足します。

    <!-- diagram: manual -->
    ```plantuml
    @startuml
    hide empty members
    class "ManagementPlan「経営計画」" as ManagementPlan {
      + philosophy: str
      + vision: str
      + trigger: str
    }
    ManagementPlan --> "0..1" ManagementPlan : contingency
    @enduml
    ```

## 2.7 振り返り

- 予想した図の矢印の多重度は、生成した図と一致しましたか
- 「変えずに新しく作る」書き方（`rolled()`）に、違和感はありましたか。元の計画が残ると、何がうれしいでしょうか
- 身の回りで、値で比べればよいもの（金額・日付・住所）と、区別が要るもの（人・注文）を、3 つずつ挙げてください

## 2.8 まとめ

- 金額・計画期間・戦略・経営計画を、値オブジェクト（`@dataclass(frozen=True)` と `__post_init__`）にした
- 計画期間の区分（短期・中期・長期）と、ローリング（期間を 1 年ずらした新しい計画）を、テストで確かめた
- 属性の型が別のクラスのときは、クラス図で関連と多重度を描き、具体的な値はオブジェクト図で描いた

第 3 章では、列挙型とコレクションを学び、SWOT 分析と 3C 分析、クロス SWOT をモデルにします。

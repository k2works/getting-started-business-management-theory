---
type: Article
title: "第 6 章: エンティティと集約（事業ドメインと事業ポートフォリオ）"
description: "事業ドメイン・多角化・事業ポートフォリオ・経験曲線を題材に、番号で区別するエンティティと、規則を守る単位である集約を作り、集約の境界をクラス図で描く。第 1 部の到達チェックつき。"
tags: [article,business-management-theory-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-05T00:00:00Z }
---

# 第 6 章: エンティティと集約（事業ドメインと事業ポートフォリオ）

## 6.1 この章の地図

第 5 章では、事業を「市場成長率と相対的市場シェアの組」として扱いました。しかし、事業は数値の組ではありません。売上高が変わっても、名前が変わっても、「業務用厨房機器の事業」は同じ事業です。

この章では、こうした「中身が変わっても同じものとして追いかけたいもの」を **エンティティ** にします。そして、複数の事業をまとめた **事業ポートフォリオ** を、規則を守る単位である **集約** にします。第 1 部（ドメインモデルの基礎）の最後の章です。

| 項目 | 内容 |
| :--- | :--- |
| 企業経営理論の題材 | 事業ドメイン（誰に・何を・どのように）、企業ドメインと事業ドメイン、多角化（関連型・非関連型）、相乗効果と相補効果、事業ポートフォリオ、規模の経済・範囲の経済・経験曲線 |
| 新しく使う Python | 同一性（`is`）と等価性（`==`）、`__eq__` と `__hash__`、集合（`set`）、`sum` と `for` の組み合わせ、`math.pow` と `math.log2` |
| 新しく使うモデリング | エンティティ、集約と集約の根、集約の境界の図 |
| 完成形 | `Domain`・`DiversificationType`・`diversification_type`・`Business`・`Portfolio`、関数 `experience_curve_cost`。そのテスト |
| ファイル | 実装: `lib/chapter06/portfolio.py`・`lib/chapter06/experience.py`／テスト: `test/chapter06/`（自分で書くときは `practice/chapter06/`） |
| 前提 | 第 2 章（値オブジェクト）、第 5 章（PPM の `classify_ppm`） |

### 用語とコードの対応

| 企業経営理論の言葉 | 意味 | コードの名前 |
| :--- | :--- | :--- |
| 事業ドメイン | 事業の活動の範囲。誰に（顧客）・何を（ニーズ）・どのように（技術）で定める | `Domain` |
| 多角化の型 | 新しい事業が、今の事業と顧客か技術を共有するか | `DiversificationType`、`diversification_type` |
| 事業 | 番号で区別される、会社の 1 つの事業 | `Business` |
| 事業ポートフォリオ | 会社が持つ事業の組み合わせ | `Portfolio` |
| 売上高の構成比 | 事業の売上高 ÷ 全事業の売上高の合計 | `Portfolio.sales_share` |
| 習熟率 | 累積生産量が 2 倍になったときの、1 個当たりのコストの倍率 | `learning_rate` |
| 経験曲線 | 累積生産量が増えるにつれて、1 個当たりのコストが下がる関係 | `experience_curve_cost` |

## 6.2 予想する

架空商事の 4 つの事業の事業ドメインです。

| 事業 | 誰に | 何を | どのように |
| :--- | :--- | :--- | :--- |
| 業務用厨房機器 | 飲食店 | 早く大量に調理したい | 加熱の制御 |
| 家庭用調理家電 | 家庭 | 手軽においしく作りたい | 加熱の制御 |
| 献立サービス | 家庭 | 献立を考える手間を減らしたい | アプリと通信 |
| 部品の受託加工 | 機械の会社 | 部品を安く作りたい | 金属の加工 |

1. 業務用厨房機器の会社が、家庭用調理家電に進出するのは、関連型と非関連型のどちらの多角化ですか。部品の受託加工に進出するのは、どちらですか
2. 番号 `B1` で売上高 4,800 万円の事業と、番号 `B1` で売上高 5,000 万円の事業を `==` で比べると、`True` と `False` のどちらになるべきでしょうか
3. 4 つの事業の売上高は、4,800・2,600・600・1,000 万円です。合計と、業務用厨房機器の構成比はいくつですか
4. 最初の 1 個のコストが 100 万円、習熟率が 80% の製品を作ります。累積で 4 個目と 8 個目のコストはいくつですか
5. **図を描く**: 事業ポートフォリオ（`Portfolio`）・事業（`Business`）・事業ドメイン（`Domain`）のクラス図を描いてください。事業ポートフォリオは事業をいくつか持ち、事業は事業ドメインを 1 つ持ちます。3 つのクラスを、外から 1 つのまとまりとして扱うことを示す **枠** で囲んでください

## 6.3 事業ドメインと多角化の考え方

### 事業ドメイン

**ドメイン** は、企業や事業の活動の範囲です。この章では、エーベルの考え方にならい、事業ドメインを次の 3 つで定めます。

- **誰に**（顧客）
- **何を**（顧客のニーズ・機能）
- **どのように**（技術）

ドメインを「調理家電」のように **製品で** 定めると（物理的定義）、製品が古くなったときに事業の行き先を見失います。「家庭で、手軽においしく作りたい、を叶える」のように **顧客のニーズで** 定めると（機能的定義）、製品が変わっても事業の方向が保てます。ただし、広げすぎると、何をする会社かが分からなくなります。

会社全体の範囲を **企業ドメイン**、1 つの事業の範囲を **事業ドメイン** と呼びます。企業ドメインは全社戦略で、事業ドメインは事業戦略で決めます（第 2 章の戦略の 3 階層）。

### 多角化の型

第 5 章の成長ベクトルの「多角化」は、新しい市場に新しい製品で出ることでした。多角化は、今の事業と何を共有するかで、2 つに分けます。

| 型 | 共有するもの | 例（架空商事） |
| :--- | :--- | :--- |
| 関連型 | 顧客か技術の、少なくとも一方 | 業務用厨房機器 → 家庭用調理家電（加熱の制御の技術を共有） |
| 非関連型 | どちらも共有しない | 業務用厨房機器 → 部品の受託加工 |

関連型の多角化は、共有する資源から **相乗効果**（シナジー。1 + 1 が 2 より大きくなる）を得やすくなります。非関連型は、相乗効果は小さいものの、需要の波が違う事業を組み合わせて、全体の売上を安定させる **相補効果** をねらえます。

### 3 つの経済性と経験曲線

| 経済性 | 何が効くか | 例 |
| :--- | :--- | :--- |
| 規模の経済 | 一度に作る量が多いほど、1 個当たりのコストが下がる | 大きな工場の設備の費用を、多くの製品で分け合う |
| 範囲の経済 | 複数の事業で資源を共有すると、別々に行うよりコストが下がる | 加熱の制御の技術を、業務用と家庭用で使い回す（関連型の多角化の根拠） |
| 経験の経済（経験曲線） | 累積で作った量が多いほど、慣れや工夫で 1 個当たりのコストが下がる | 作り続けるほど、作業が速くなり、無駄が減る |

**経験曲線** は、累積生産量が 2 倍になるたびに、1 個当たりのコストが一定の割合（**習熟率**）になる、という関係です。習熟率が 80% なら、1 個目が 100 のとき、2 個目は 80、4 個目は 64 です。式にすると次のとおりです。

$$n 個目のコスト = 1 個目のコスト \times n^{\log_2 習熟率}$$

$\log_2 習熟率$ は「2 を何乗すると習熟率になるか」で、習熟率が 1 より小さいので負の数になります。そのため、$n$ が大きいほどコストは小さくなります。PPM で相対的市場シェアを重んじるのは、シェアが高い企業ほど累積生産量が多く、経験曲線でコストが低くなるからです。

事業ポートフォリオを見直す方法には、ほかに、業務を外部に任せる **アウトソーシング**、事業の構成そのものを組み替える **リストラクチャリング**、業務の進め方を根本から作り直す **リエンジニアリング** があります。この章ではモデルにしません。

## 6.4 ドメインモデル

### エンティティと値オブジェクト

第 2 章の値オブジェクトは、値で比べました。この章の **事業** は、違います。

| | 値オブジェクト | エンティティ |
| :--- | :--- | :--- |
| 例 | 金額・計画期間・事業ドメイン | 事業 |
| 等しいとは | 属性の値が、すべて同じ | **識別子**（番号）が同じ |
| 変わるか | 変えない。新しく作る | 属性は変わる。番号は変えない |

売上高が増えた事業は、別の事業になったのではありません。同じ事業の売上高が変わったのです。エンティティは、番号のような **識別子** で、同じものかどうかを決めます。Python には、「同じ」を調べる書き方が 2 つあります。

- `==` は **等価性**: 中身が等しいか。クラスでは、メソッド `__eq__` が決める
- `is` は **同一性**: メモリ上で、まったく同じ 1 つのものか

エンティティでは、`__eq__` を自分で書き、「番号が同じなら等しい」にします。

### Red: 事業ドメインと多角化の型

`practice/chapter06/` を作り、`practice/chapter06/test_portfolio.py` に次の内容を書きます（4 つの事業ドメインを、上の方に置きます）。

<!-- replay: set practice/chapter06/test_portfolio.py -->
```python
import dataclasses

import pytest

from practice.chapter06.portfolio import (
    DiversificationType,
    Domain,
    diversification_type,
)

KITCHEN = Domain("飲食店", "早く大量に調理したい", "加熱の制御")
HOME = Domain("家庭", "手軽においしく作りたい", "加熱の制御")
SERVICE = Domain("家庭", "献立を考える手間を減らしたい", "アプリと通信")
PARTS = Domain("機械の会社", "部品を安く作りたい", "金属の加工")


def test_ドメインは誰に何をどのようにの3つが同じなら等しい() -> None:
    assert Domain("家庭", "手軽においしく作りたい", "加熱の制御") == HOME


def test_ドメインは作った後で変えられない() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        HOME.customers = "飲食店"  # type: ignore[misc]


def test_技術を共有する多角化は関連型() -> None:
    assert diversification_type(KITCHEN, HOME) is DiversificationType.RELATED


def test_顧客を共有する多角化は関連型() -> None:
    assert diversification_type(HOME, SERVICE) is DiversificationType.RELATED


def test_顧客も技術も共有しない多角化は非関連型() -> None:
    assert diversification_type(KITCHEN, PARTS) is DiversificationType.UNRELATED
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter06.portfolio'
```

### Green: 事業ドメインは値オブジェクト

事業ドメインは、3 つの値で決まる値オブジェクトです。`practice/chapter06/portfolio.py` を作ります。

<!-- replay: set practice/chapter06/portfolio.py -->
```python
from dataclasses import dataclass
from enum import Enum


@dataclass(frozen=True)
class Domain:
    """事業ドメイン"""

    customers: str
    needs: str
    technology: str


class DiversificationType(Enum):
    """多角化の型"""

    RELATED = "関連型"
    UNRELATED = "非関連型"


def diversification_type(current: Domain, new: Domain) -> DiversificationType:
    """顧客か技術のどちらかを共有すれば関連型、どちらも共有しなければ非関連型。"""
    if current.customers == new.customers or current.technology == new.technology:
        return DiversificationType.RELATED
    return DiversificationType.UNRELATED
```

<!-- replay: run -->
```text
5 passed
```

`A or B` は、A と B の少なくとも一方が真なら真です。「顧客か技術の、少なくとも一方を共有する」が、そのままコードになります。

### Red: 事業は番号で区別する

事業 `Business` を作ります。番号・名前・事業ドメイン・売上高・市場成長率・相対的市場シェアを持ち、第 5 章の `classify_ppm` で PPM のセルを求めます。テストを先に書きます。`import` の行を書き換えます。

<!-- replay: imports practice/chapter06/test_portfolio.py -->
```python
import dataclasses

import pytest

from lib.chapter05.ppm import PpmCell
from practice.chapter06.portfolio import (
    Business,
    DiversificationType,
    Domain,
    diversification_type,
)
```

第 5 章のコードは、完成形の `lib.chapter05` から読み込みます。自分の第 5 章のコードと違っていても、この章の作業を進められるようにするためです。

末尾に足します。`_business` は、番号と売上高だけを変えて、事業を作る補助の関数です。引数の既定値（第 5 章）を使っています。

<!-- replay: add practice/chapter06/test_portfolio.py -->
```python
def _business(business_id: str = "B1", sales: int = 4800) -> Business:
    return Business(business_id, "業務用厨房機器", KITCHEN, sales, 2.0, 1.6)


def test_事業は売上高が違っても番号が同じなら同じ事業() -> None:
    assert _business("B1", sales=4800) == _business("B1", sales=5000)


def test_事業は属性が同じでも番号が違えば別の事業() -> None:
    assert _business("B1") != _business("B2")
    assert _business("B1") != "B1"


def test_同じ番号の事業は集合で1つに数える() -> None:
    assert len({_business("B1", 4800), _business("B1", 5000)}) == 1


def test_事業はPPMのセルを求められる() -> None:
    assert _business().ppm_cell() is PpmCell.CASH_COW
```

`{a, b}` は **集合**（`set`）です。同じものを 1 つにまとめる入れ物で、`len` で数を数えると、重なりを除いた数になります。

実装の先頭の `import` に、第 5 章の関数を足します。

<!-- replay: imports practice/chapter06/portfolio.py -->
```python
from dataclasses import dataclass
from enum import Enum

from lib.chapter05.ppm import PpmCell, classify_ppm
```

<!-- replay: run -->
```text
ImportError: cannot import name 'Business'
```

### Green: 番号で比べる

`@dataclass` だけでクラスを書くと、`==` は **すべての属性** を比べます（値オブジェクトの比べ方）。それでは、売上高の違う `B1` どうしが等しくなりません。また、`frozen=True` でない `@dataclass` は、集合に入れるための値（ハッシュ）を持たないので、集合に入れると `TypeError: unhashable type` になります。そこで、`__eq__` と `__hash__` を自分で書きます。実装の末尾に足します。

<!-- replay: add practice/chapter06/portfolio.py -->
```python
@dataclass
class Business:
    """事業"""

    business_id: str
    name: str
    domain: Domain
    sales: int
    market_growth: float
    relative_share: float

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Business) and other.business_id == self.business_id

    def __hash__(self) -> int:
        return hash(self.business_id)

    def ppm_cell(self) -> PpmCell:
        return classify_ppm(self.market_growth, self.relative_share)
```

<!-- replay: run -->
```text
9 passed
```

- `__eq__` は、`==` で比べるときに呼ばれます。`isinstance(other, Business)` は「相手が事業か」です。事業でないもの（文字列 `"B1"` など）とは、等しくしません
- `__hash__` は、集合や辞書のキーに入れるときに使う値です。**等しいものは、同じハッシュを返す** 決まりがあるので、`__eq__` と同じく番号から作ります
- クラスに `__eq__` を自分で書くと、`@dataclass` は自分の `__eq__` を作らず、書いたものを使います
- `__eq__` と `__hash__` を消して実行し直すと、「番号が同じなら同じ事業」と「集合で 1 つに数える」の 2 つのテストが失敗します。試してみてください

### 集約: 事業ポートフォリオ

事業ポートフォリオは、事業をいくつか持ちます。ここで守りたい規則があります。

- 同じ番号の事業を、2 つ持たない
- 売上高は、0 以上にする

この規則を守る責任を、事業ポートフォリオに持たせます。事業を足すのも、売上高を変えるのも、**事業ポートフォリオを通して** 行います。このように、規則を一緒に守る範囲を **集約** と呼び、外から操作するときの入り口になるクラスを **集約の根** と呼びます。この章の集約は、事業ポートフォリオ（根）・事業・事業ドメインの 3 つです。

テストを先に書きます。`import` の行を書き換えます。

<!-- replay: imports practice/chapter06/test_portfolio.py -->
```python
import dataclasses

import pytest

from lib.chapter05.ppm import PpmCell
from practice.chapter06.portfolio import (
    Business,
    DiversificationType,
    Domain,
    Portfolio,
    diversification_type,
)
```

末尾に足します。

<!-- replay: add practice/chapter06/test_portfolio.py -->
```python
def _portfolio() -> Portfolio:
    portfolio = Portfolio("架空商事")
    portfolio.add(Business("B1", "業務用厨房機器", KITCHEN, 4800, 2.0, 1.6))
    portfolio.add(Business("B2", "家庭用調理家電", HOME, 2600, 12.0, 1.3))
    portfolio.add(Business("B3", "献立サービス", SERVICE, 600, 25.0, 0.4))
    portfolio.add(Business("B4", "部品の受託加工", PARTS, 1000, 1.0, 0.5))
    return portfolio


def test_事業ポートフォリオに事業を加えて番号で探せる() -> None:
    assert _portfolio().find("B3").name == "献立サービス"


def test_同じ番号の事業は加えられない() -> None:
    portfolio = _portfolio()
    with pytest.raises(ValueError, match="事業 B1 は、すでにある"):
        portfolio.add(_business("B1"))


def test_事業の売上高は集約の根を通して変える() -> None:
    portfolio = _portfolio()
    portfolio.change_sales("B3", 900)
    assert portfolio.find("B3").sales == 900


def test_売上高を負にはできない() -> None:
    with pytest.raises(ValueError, match="売上高は 0 以上"):
        _portfolio().change_sales("B3", -1)


def test_事業ポートフォリオの売上高は事業の売上高の合計() -> None:
    assert _portfolio().total_sales() == 9000


def test_事業の売上高の構成比() -> None:
    assert _portfolio().sales_share("B1") == pytest.approx(4800 / 9000)


def test_PPMのセルごとに事業の名前を並べる() -> None:
    assert _portfolio().cells() == {
        PpmCell.STAR: ["家庭用調理家電"],
        PpmCell.CASH_COW: ["業務用厨房機器"],
        PpmCell.QUESTION_MARK: ["献立サービス"],
        PpmCell.DOG: ["部品の受託加工"],
    }
```

<!-- replay: run -->
```text
ImportError: cannot import name 'Portfolio'
```

実装の末尾に足します。

<!-- replay: add practice/chapter06/portfolio.py -->
```python
@dataclass
class Portfolio:
    """事業ポートフォリオ"""

    company_name: str
    businesses: tuple[Business, ...] = ()

    def add(self, business: Business) -> None:
        if business in self.businesses:
            raise ValueError(f"事業 {business.business_id} は、すでにある")
        self.businesses = (*self.businesses, business)

    def find(self, business_id: str) -> Business:
        for business in self.businesses:
            if business.business_id == business_id:
                return business
        raise ValueError(f"事業 {business_id} はない")

    def change_sales(self, business_id: str, sales: int) -> None:
        if sales < 0:
            raise ValueError("売上高は 0 以上でなければならない")
        self.find(business_id).sales = sales

    def total_sales(self) -> int:
        return sum(business.sales for business in self.businesses)

    def sales_share(self, business_id: str) -> float:
        total = self.total_sales()
        if total == 0:
            raise ValueError("売上高の合計が 0 なので、構成比は求められない")
        return self.find(business_id).sales / total

    def cells(self) -> dict[PpmCell, list[str]]:
        return {
            cell: [b.name for b in self.businesses if b.ppm_cell() is cell]
            for cell in PpmCell
        }
```

<!-- replay: run -->
```text
16 passed
```

- `business in self.businesses` は、並びの中に「`==` で等しいもの」があるかを調べます。`Business` の `==` は番号で比べるので、同じ番号の事業を見つけられます。エンティティの `__eq__` が、集約の規則を支えています
- 事業の並びを、リストではなく **タプル** にしました。タプルは要素を足せないので、外のコードが `portfolio.businesses.append(…)` として、`add` の確認を飛ばすことができません。足すときは、`(*古い並び, 新しい事業)` で新しいタプルを作り直します（`*` は、並びの中身を展開する書き方です）
- `find` の `for` は、見つかった所で `return` します（第 4 章の早期リターン）。最後まで見つからなければ、エラーにします
- `sum(business.sales for business in self.businesses)` は、内包表記の `[ ]` を省いた形で、売上高を順に足します

Python では、`portfolio.find("B3").sales = -1` と書けば、根を通さずに売上高を変えられてしまいます。言語が守ってくれない所は、「集約の中の事業は、根のメソッドを通して変える」という **約束** とテストで守ります。

### 経験曲線

最後に、経験曲線を関数にします。`practice/chapter06/test_experience.py` を作ります。

<!-- replay: set practice/chapter06/test_experience.py -->
```python
import pytest

from practice.chapter06.experience import experience_curve_cost


def test_最初の1個のコストはそのまま() -> None:
    assert experience_curve_cost(100, learning_rate=0.8, cumulative_units=1) == 100


def test_累積生産量が2倍になるとコストは習熟率の倍になる() -> None:
    assert experience_curve_cost(100, 0.8, 2) == pytest.approx(80)
    assert experience_curve_cost(100, 0.8, 4) == pytest.approx(64)


def test_2のべき乗でない累積生産量でも求められる() -> None:
    assert experience_curve_cost(100, 0.8, 3) == pytest.approx(70.21, abs=0.01)


def test_習熟率は0より大きく1以下() -> None:
    with pytest.raises(ValueError, match="習熟率は 0 より大きく 1 以下"):
        experience_curve_cost(100, 0.0, 2)
    with pytest.raises(ValueError, match="習熟率は 0 より大きく 1 以下"):
        experience_curve_cost(100, 1.01, 2)


def test_累積生産量は1以上() -> None:
    with pytest.raises(ValueError, match="累積生産量は 1 以上"):
        experience_curve_cost(100, 0.8, 0)
```

`pytest.approx(70.21, abs=0.01)` は、「70.21 との差が 0.01 以内」です。3 個目のコストは、手で計算しにくい値なので、小数第 2 位までで確かめます。

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter06.experience'
```

`practice/chapter06/experience.py` を作ります。

<!-- replay: set practice/chapter06/experience.py -->
```python
import math


def experience_curve_cost(
    first_unit_cost: float, learning_rate: float, cumulative_units: int
) -> float:
    """累積生産量が 2 倍になるたびに、1 個当たりのコストが習熟率の倍になる。"""
    if not 0 < learning_rate <= 1:
        raise ValueError("習熟率は 0 より大きく 1 以下でなければならない")
    if cumulative_units < 1:
        raise ValueError("累積生産量は 1 以上でなければならない")
    return first_unit_cost * math.pow(cumulative_units, math.log2(learning_rate))
```

<!-- replay: run -->
```text
21 passed
```

- `0 < learning_rate <= 1` は、「0 より大きく、かつ 1 以下」を 1 つの式で書いたものです
- `math.log2(x)` は「2 を何乗すると x になるか」、`math.pow(a, b)` は「a の b 乗」です。6.3 の式が、そのままコードになります
- 習熟率が 0 だと、`log2` が求められません。1 を超えると、作るほどコストが上がり、経験曲線の考えに合いません。どちらもエラーにします

### Refactor: 完成した実装

完成形 `lib/chapter06/portfolio.py`・`lib/chapter06/experience.py` と見比べてください。完成形のテストには、本文で書かなかった境界のテストが 4 つ多く入っています（ない番号を探す、売上高を 0 にする、事業のない構成比、習熟率が 1）。章全体のテストは次のとおりです。

```bash
uv run pytest test/chapter06
```

```text
25 passed
```

### 予想の答え合わせ

完成した実装から **生成した** クラス図です。集約の境界を、枠で囲んで生成しています。

<!-- diagram: ch06-portfolio -->
```plantuml
@startuml
title 事業ポートフォリオ（第 6 章）
hide empty members
package "事業ポートフォリオの集約" <<Rectangle>> {
class "Portfolio「事業ポートフォリオ」" as Portfolio {
  + company_name: str
  + add(business: Business): None
  + find(business_id: str): Business
  + change_sales(business_id: str, sales: int): None
  + total_sales(): int
  + sales_share(business_id: str): float
  + cells(): dict[PpmCell, list[str]]
}
class "Business「事業」" as Business {
  + business_id: str
  + name: str
  + sales: int
  + market_growth: float
  + relative_share: float
  + ppm_cell(): PpmCell
}
class "Domain「事業ドメイン」" as Domain {
  + customers: str
  + needs: str
  + technology: str
}
}
Portfolio *-- "*" Business : businesses
Business *-- "1" Domain : domain
@enduml
```

見比べる観点です。

- **黒いひし形（コンポジション）**: 第 2・3 章の矢印（`-->`）と違い、持つ側に黒いひし形が付いています。「部分として持ち、部分は全体の外では使わない」という、強い持ち方です。集約の中のクラスどうしの関連を、この形で描きました
- **集約の境界の枠**: 枠の外のコードは、枠の中では根（事業ポートフォリオ）だけに触れます。売上高の変更も、根の `change_sales` を通します
- **識別子**: 事業だけが `business_id` を持ちます。事業ドメインは値オブジェクトなので、識別子を持ちません
- **操作の多さ**: 根に操作が集まっています。規則を守る責任が根にあるからです

数値の問いを確かめます。次の内容を `practice/chapter06/answer.py` に保存して、`uv run python -m practice.chapter06.answer` で実行します。

```python
from lib.chapter06.experience import experience_curve_cost
from lib.chapter06.portfolio import Business, Domain, Portfolio, diversification_type

kitchen = Domain("飲食店", "早く大量に調理したい", "加熱の制御")
home = Domain("家庭", "手軽においしく作りたい", "加熱の制御")
service = Domain("家庭", "献立を考える手間を減らしたい", "アプリと通信")
parts = Domain("機械の会社", "部品を安く作りたい", "金属の加工")
print(diversification_type(kitchen, home).value)
print(diversification_type(kitchen, parts).value)

before = Business("B1", "業務用厨房機器", kitchen, 4800, 2.0, 1.6)
after = Business("B1", "業務用厨房機器", kitchen, 5000, 2.0, 1.6)
print(before == after)

portfolio = Portfolio("架空商事")
portfolio.add(before)
portfolio.add(Business("B2", "家庭用調理家電", home, 2600, 12.0, 1.3))
portfolio.add(Business("B3", "献立サービス", service, 600, 25.0, 0.4))
portfolio.add(Business("B4", "部品の受託加工", parts, 1000, 1.0, 0.5))
print(portfolio.total_sales())
print(f"{portfolio.sales_share('B1'):.3f}")

for units in [1, 2, 4, 8, 16]:
    print(units, f"{experience_curve_cost(100, 0.8, units):.1f}")
```

```text
関連型
非関連型
True
9000
0.533
1 100.0
2 80.0
4 64.0
8 51.2
16 41.0
```

- 1 つ目の問い: 家庭用調理家電へは、加熱の制御の技術を共有するので関連型です。部品の受託加工へは、顧客も技術も共有しないので非関連型です
- 2 つ目の問い: `True` です。売上高が変わっても、番号が同じなので同じ事業です
- 3 つ目の問い: 合計は 9,000 万円、業務用厨房機器の構成比は 4,800 ÷ 9,000 ≒ 0.533（約 53%）です。`f"{値:.3f}"` は、小数第 3 位まで表示する書き方です
- 4 つ目の問い: 4 個目は 64 万円、8 個目は 51.2 万円です。累積生産量が 2 倍になるたびに 0.8 倍になるので、16 個目は 40.96 万円です。下がり方は、作るほど緩やかになります

経験曲線は値を動かすと理解が進む題材ですが、この章では表で代えました。練習問題で、習熟率を変えて確かめてください。

## 6.5 規則で言うと

1. **「どれか」を問うものはエンティティ、「どんな値か」を問うものは値オブジェクトにする。** エンティティは識別子で比べる
2. **規則を一緒に守る範囲を集約にし、外からは集約の根を通して操作する。** 規則の確認を、根のメソッドに集める
3. **等しさを自分で決めたら、ハッシュもそろえる。** 等しいものは、同じハッシュを返す

| 混同しやすい点 | モデルの違い |
| :--- | :--- |
| 値オブジェクトとエンティティ | 値オブジェクト（`Domain`）は全属性で比べ、変えない。エンティティ（`Business`）は番号で比べ、属性が変わる |
| 関連型と非関連型の多角化 | `diversification_type` で、顧客か技術を共有するか。モデルでは、2 つの事業ドメインの属性を比べる |
| 相乗効果と相補効果 | 相乗効果は **資源を共有する関連** から生まれる（2 つの事業が同じ技術を指す）。相補効果は **需要の波を足し合わせる計算** から生まれる（月ごとの売上高を足すと、波が打ち消し合う）。この章のモデルは前者だけを表し、後者には月ごとの売上高が要る |
| 規模の経済と経験曲線 | 規模の経済は **一度に作る量**、経験曲線は **累積で作った量** で、コストが下がる。経験曲線の関数の引数は、累積生産量 |
| 企業ドメインと事業ドメイン | この章の `Domain` は、事業ドメイン（事業ごとに 1 つ）。企業ドメインを持たせるなら、事業ポートフォリオの属性になる |

**このモデルが成り立たない場面**: この章の事業は、1 つの事業ドメインしか持ちません。複数の顧客層にまたがる事業は表せません。また、経験曲線の習熟率を一定としていますが、実際には、技術が成熟すると下がり方が鈍ります。事業の売上高も 1 つの値だけで、年ごとの変化は持ちません（時間のあるデータは第 14 章）。

## 6.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、`Business` の `__eq__` と `__hash__`、`Portfolio.add` を書いてください |
| 生成 | 事業ポートフォリオから事業を取り除くメソッドと同じ働きの関数 `remove_business(portfolio: Portfolio, business_id: str) -> None` を、テストから書いてください。ない番号はエラーにします |
| 多様 | 習熟率を 0.9 にすると、16 個目のコストはいくつになりますか。0.8 のときと比べてください |
| 図 | 事業ポートフォリオに、企業ドメイン（`Domain`）を 1 つ持たせたときのクラス図を描いてください。企業ドメインは、集約の境界の中と外の、どちらに置きますか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: `__eq__` が番号だけで比べているか、`__hash__` も番号から作っているか、`add` が `in` で重なりを確かめているかを確かめてください。

    **生成**: 番号の違う事業だけを残した、新しいタプルにします。ない番号は、`find` のエラーに任せます。

    ```python
    def remove_business(portfolio: Portfolio, business_id: str) -> None:
        target = portfolio.find(business_id)
        portfolio.businesses = tuple(b for b in portfolio.businesses if b != target)


    def test_事業を取り除く() -> None:
        domain = Domain("家庭", "手軽においしく作りたい", "加熱の制御")
        portfolio = Portfolio("架空商事")
        portfolio.add(Business("B1", "家庭用調理家電", domain, 2600, 12.0, 1.3))
        remove_business(portfolio, "B1")
        assert portfolio.total_sales() == 0
        with pytest.raises(ValueError):
            remove_business(portfolio, "B1")
    ```

    **多様**: 0.9 のときは約 65.6 万円です。0.8 のとき（約 41.0 万円）より、下がり方が緩やかです。習熟率は、1 に近いほど、作り慣れてもコストが下がりません。

    ```python
    def test_多様の解答() -> None:
        assert experience_curve_cost(100, 0.9, 16) == pytest.approx(65.61)
    ```

    **図**: 事業ポートフォリオから事業ドメインへ、`company_domain` の関連（多重度 1）を足します。企業ドメインは事業ポートフォリオの一部なので、集約の境界の中に置き、コンポジションで描きます。事業ドメインと同じ `Domain` クラスを使うので、`Domain` への関連が 2 本になります。

## 6.7 振り返り

- 予想の問い 2 で、`True` と答えましたか。第 2 章の金額（値オブジェクト）との違いを、自分の言葉で説明できますか
- 集約の根を通さずに売上高を変えるコードを書くと、どの規則が破られるでしょうか
- 身の回りで、エンティティ（番号や名前で追いかけるもの）と値オブジェクト（値だけが大切なもの）を、3 つずつ挙げてください

## 6.8 到達チェック（第 1 部）

第 1〜6 章の内容を、**本文を見ずに、白紙に** 書き出してください。書けなかった項目の章に戻ります。

| 書き出す項目 | 戻る章 |
| :--- | :--- |
| 値オブジェクトとエンティティの違いを、例を 1 つずつ挙げて説明する | 第 2・6 章 |
| 集約の境界と集約の根を、事業ポートフォリオのクラス図で **描く** | 第 6 章 |
| 戦略の 3 階層（全社・事業・機能）と、経営計画のクラス図を **描く** | 第 2 章 |
| SWOT とクロス SWOT の関係を、オブジェクト図で **描く**（項目 4 つ） | 第 3 章 |
| VRIO の判定の順を、アクティビティ図で **描く** | 第 4 章 |
| PPM の 4 つのセルと移り変わりを、状態機械図で **描く** | 第 5 章 |
| 2 軸の分類を `match` で書くときの形（軸ごとに 2 値にしてから組で分ける） | 第 5 章 |

## 6.9 まとめ

- 事業ドメインを値オブジェクト、事業をエンティティにし、`__eq__` と `__hash__` で番号による等しさを決めた
- 事業ポートフォリオを集約の根にし、番号の重なりと売上高の規則を、根のメソッドで守った
- 多角化の型と経験曲線を関数にし、集約の境界をクラス図の枠とコンポジションで描いた

第 2 部では、データモデルに進みます。第 7 章では、同じ会社と業界を、データベースの表（テーブル）と ER 図で表し、ハーフィンダール指数を Python と SQL の両方で求めます。

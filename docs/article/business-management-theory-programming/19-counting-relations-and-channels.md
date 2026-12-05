---
type: Article
title: "第 19 章: 関係の数とチャネル（価格と流通）"
description: "需要の価格弾力性を分数で正確に計算し、値下げで売上が増えるかを確かめる。メーカーと小売の取引を、取引の相手を指すオブジェクトのつながりとして作り、線を数えて取引数最小化の原理を確かめる。チャネルの幅と VMS の 3 型を列挙型で書く。ノートブックで弾力性と取引の数を動かす。"
tags: [article,business-management-theory-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-05T00:00:00Z }
---

# 第 19 章: 関係の数とチャネル（価格と流通）

## 19.1 この章の地図

4P のうち、**価格**（Price）と **流通**（Place）を扱います。どちらも「数え方」が学びの中心です。価格の弾力性は、2 つの **変化率の比** です。流通の取引数最小化の原理は、メーカーと小売の間の **関係（線）の数** の話です。

この章では、まず弾力性を分数（`Fraction`）で正確に計算し、値下げで売上が増えるかを確かめます。次に、メーカー・卸・小売を「取引の相手を指すオブジェクト」として作り、つながりの線を数えます。式で求めた取引の数と、モデルを数えた取引の数が一致することを、テストで確かめます。数を動かしたときの変わり方は、ノートブックのスライダーで見ます。

| 項目 | 内容 |
| :--- | :--- |
| 企業経営理論の題材 | 需要の価格弾力性、新製品の価格（上澄み吸収価格と市場浸透価格）、取引数最小化の原理、チャネルの長さと幅、垂直的マーケティング・システム（VMS）の 3 型 |
| 新しく使う Python | `fractions.Fraction`（分数で正確に割る）、自分と同じ型を指す属性（`tuple["Trader", ...]`） |
| 新しく使うモデリング | 関係の数（つながりのオブジェクトを数える式との照合）、オブジェクト図で関係を描く。Jupyter Notebook で値を動かす（この連載で初めて） |
| 完成形 | `price_elasticity`・`revenue_ratio`・`PricingPolicy`・`pricing_policy`、`transaction_count`・`Trader`・`direct_channel`・`wholesale_channel`・`transactions`・`ChannelWidth`・`channel_width`・`VmsType`、ノートブックの図の `plot_price_cut`・`plot_transactions`。そのテスト |
| ファイル | 実装: `lib/chapter19/price.py`・`channel.py`・`plot.py`／テスト: `test/chapter19/`（自分で書くときは `practice/chapter19/`）／ノートブック: `notebooks/ch19_price_and_channel.ipynb` |
| 前提 | 第 11 章（自分と同じ型を指すオブジェクトとオブジェクト図）、第 18 章（消費財の分類） |

### 用語とコードの対応

| 企業経営理論の言葉 | 意味 | コードの名前 |
| :--- | :--- | :--- |
| 需要の価格弾力性 | 価格が 1% 変わったとき、需要が何 % 変わるか（この記事は大きさで表す） | `price_elasticity` |
| 値下げの後の売上の倍率 | 値下げの後の売上 ÷ 値下げの前の売上 | `revenue_ratio` |
| 上澄み吸収価格・市場浸透価格 | 新製品に高い価格を付けて早く回収するか、低い価格で早く広げるか | `PricingPolicy`、`pricing_policy` |
| 取引数最小化の原理 | 卸が間に入ると、取引の総数が減る | `transaction_count`、`transactions` |
| チャネルの幅 | 1 つの地域で、何店に扱わせるか（開放的・選択的・排他的） | `ChannelWidth`、`channel_width` |
| VMS | メーカー・卸・小売を、1 つのシステムとして統制する仕組み（企業型・契約型・管理型） | `VmsType` |

## 19.2 予想する

1. 価格を 1,000 円から 900 円に下げたら、売れた数が 1,000 個から 1,300 個に増えました。需要の価格弾力性はいくつですか。売上は増えましたか
2. メーカー 3 社と小売 4 店が、すべての相手と直接取引すると、取引は何本ですか。卸 1 社を通すと何本ですか。卸が 2 社なら何本ですか
3. 最寄品（浄水フィルター）に合うチャネルの幅は、開放的・選択的・排他的のどれですか
4. **図を描く**: メーカー 3 社（A・B・C）と小売 3 店（X・Y・Z）が、卸 1 社を通して取引しています。取引のつながりを、オブジェクト図に描いてください。直接取引のときと比べて、線は何本減りますか

## 19.3 価格と流通の考え方

### 需要の価格弾力性

**需要の価格弾力性** は、需要の変化率を、価格の変化率で割った値です。価格を下げると需要は増えるので、比は負になります。この記事は、大きさ（絶対値）で表します。

$$E = \left| \frac{(新しい需要 - 元の需要) \div 元の需要}{(新しい価格 - 元の価格) \div 元の価格} \right|$$

弾力性が 1 より大きい製品（**弾力的**）は、値下げで売上が増えます。1 より小さい製品（**非弾力的**）は、値下げで売上が減ります。この言い方は、小さな値下げ（弾力性を 1 点で測ったとき）に成り立ちます。値下げ幅が大きいと、売上が増えるには弾力性が 1 よりもう少し大きい必要があります（19.4 で確かめます）。代わりの製品が多いほど、必需品でないほど、弾力性は大きくなります。

### 新製品の価格

| 方針 | 価格 | 向いている条件 |
| :--- | :--- | :--- |
| 上澄み吸収価格（スキミング） | 高い価格で、価格に敏感でない顧客から売り、早く投資を回収する | 価格に敏感でない、まねされにくい、量でコストが下がりにくい |
| 市場浸透価格（ペネトレーション） | 低い価格で、早くシェアを取る | 価格に敏感な市場、量でコストが下がる（経験曲線）、まねされやすい |

この記事は、市場浸透価格に向く 3 つの条件のうち、**2 つ以上** が当てはまれば市場浸透価格にする、と決めます（この記事の決め方です）。

### 取引数最小化の原理とチャネル

メーカー $m$ 社と小売 $r$ 店がすべての相手と直接取引すると、取引は $m \times r$ 本です。卸 $w$ 社が間に入り、どの卸もすべてのメーカーとすべての小売と取引すると、$w \times (m + r)$ 本になります。メーカーと小売が多いほど、卸を通すと取引が大きく減ります。これを **取引数最小化の原理** といいます（ホール）。卸が増えると、取引はまた増えます。

チャネルの **長さ** は、メーカーから消費者までの段階の数です（直接販売、小売を通す、卸と小売を通す）。チャネルの **幅** は、1 つの地域で扱わせる店の数で、製品の分類（第 18 章）と対応します。

| 幅 | 扱わせる店 | 合う製品 |
| :--- | :--- | :--- |
| 開放的チャネル | できるだけ多くの店 | 最寄品 |
| 選択的チャネル | 条件に合う、限られた店 | 買回品 |
| 排他的チャネル | 地域ごとに 1 店など、特定の店だけ | 専門品 |

**垂直的マーケティング・システム（VMS）** は、メーカー・卸・小売を 1 つのシステムとして動かす仕組みです。統制の強い順に、**企業型**（資本で 1 つの会社にする）、**契約型**（フランチャイズなどの契約で結ぶ）、**管理型**（有力なメーカーなどが、規模と力で協力を引き出す）の 3 つがあります。

## 19.4 価格の弾力性

### Red: 弾力性と売上の倍率のテストを書く

`practice/chapter19/` を作り、`practice/chapter19/test_price.py` に次の内容を書きます。

<!-- replay: set practice/chapter19/test_price.py -->
```python
import pytest

from practice.chapter19.price import price_elasticity, revenue_ratio


def test_価格弾力性は需要の変化率を価格の変化率で割った値の大きさ() -> None:
    # 価格を 10% 下げて、需要が 30% 増えた
    assert price_elasticity(100, 90, 1000, 1300) == pytest.approx(3.0)
    # 価格を 20% 上げて、需要が 10% 減った
    assert price_elasticity(100, 120, 1000, 900) == pytest.approx(0.5)


def test_割り切れない変化率() -> None:
    assert price_elasticity(300, 200, 30, 40) == pytest.approx(1.0)
    assert price_elasticity(3, 2, 3, 4) == pytest.approx(1.0)
    assert price_elasticity(3, 4, 6, 5) == pytest.approx(0.5)


def test_価格が変わらなければ弾力性は求められない() -> None:
    with pytest.raises(ValueError, match="価格が変わっていない"):
        price_elasticity(100, 100, 1000, 1100)


def test_価格と需要は正() -> None:
    with pytest.raises(ValueError, match="正"):
        price_elasticity(0, 90, 1000, 1300)
    with pytest.raises(ValueError, match="正"):
        price_elasticity(100, 90, 0, 1300)
    assert price_elasticity(100, 90, 1000, 1000) == 0
    assert price_elasticity(1, 2, 2, 1) == pytest.approx(0.5)


def test_値下げの後の売上の倍率を見積もる() -> None:
    # 価格を 10% 下げると、需要は 10% × 弾力性だけ増える（直線で近づけた見積もり）
    assert revenue_ratio(0.1, 3.0) == pytest.approx(0.9 * 1.3)
    assert revenue_ratio(0.1, 1.0) == pytest.approx(0.99)
    assert revenue_ratio(0.1, 0.5) == pytest.approx(0.9 * 1.05)
    assert revenue_ratio(0.0, 2.0) == 1.0


def test_売上が増える境目は弾力性が1より少し大きいところ() -> None:
    # 10% の値下げで売上が変わらない弾力性は 1 ÷ (1 − 0.1) = 10/9
    assert revenue_ratio(0.1, 10 / 9) == pytest.approx(1.0)
    assert revenue_ratio(0.1, 1.1) < 1
    assert revenue_ratio(0.1, 1.2) > 1


def test_値下げ幅と弾力性の範囲() -> None:
    with pytest.raises(ValueError, match="値下げ幅"):
        revenue_ratio(-0.1, 1.0)
    with pytest.raises(ValueError, match="値下げ幅"):
        revenue_ratio(1.0, 1.0)
    with pytest.raises(ValueError, match="弾力性"):
        revenue_ratio(0.1, -0.1)
    assert revenue_ratio(0.99, 0.0) == pytest.approx(0.01)
```

- `test_割り切れない変化率` は、300 円から 200 円（−1/3）のように、小数で割り切れない変化率を並べます。1/3 を小数で持つと、比がちょうど 1 になりません
- `revenue_ratio` は、弾力性が一定とみて、値下げ幅から売上の倍率を見積もります。弾力性がちょうど 1 なら、10% の値下げで 0.99 倍です。1 倍ではありません
- `test_売上が増える境目は弾力性が1より少し大きいところ` は、10% の値下げで売上が変わらない弾力性 $1 \div (1 - 0.1) = 10/9$ を境に、倍率が 1 をまたぐことを確かめます。弾力性 1.1 は 1 より大きくても、売上は少し減ります

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter19.price'
```

### Green: 分数で割り、最後に小数にする

`practice/chapter19/price.py` を作ります。

<!-- replay: set practice/chapter19/price.py -->
```python
from fractions import Fraction


def price_elasticity(
    old_price: int, new_price: int, old_quantity: int, new_quantity: int
) -> float:
    """需要の価格弾力性 = |需要の変化率 ÷ 価格の変化率|（この記事は大きさで表す）。"""
    if min(old_price, new_price, old_quantity, new_quantity) <= 0:
        raise ValueError("価格と需要は正でなければならない")
    if old_price == new_price:
        raise ValueError("価格が変わっていないので、弾力性は求められない")
    quantity_rate = Fraction(new_quantity - old_quantity, old_quantity)
    price_rate = Fraction(new_price - old_price, old_price)
    return float(abs(quantity_rate / price_rate))


def revenue_ratio(price_cut: float, elasticity: float) -> float:
    """値下げの後の売上 ÷ 値下げの前の売上（弾力性が一定とみた見積もり）。

    価格は (1 − 値下げ幅) 倍、需要は (1 + 弾力性 × 値下げ幅) 倍になる。
    """
    if not 0 <= price_cut < 1:
        raise ValueError("値下げ幅は 0 以上 1 未満")
    if elasticity < 0:
        raise ValueError("弾力性は 0 以上（この記事は大きさで表す）")
    return (1 - price_cut) * (1 + elasticity * price_cut)
```

<!-- replay: run -->
```text
7 passed
```

- `Fraction(分子, 分母)` は、分数をそのまま持ちます。`Fraction(-100, 300)` は `-1/3` で、2 つの分数の割り算も分数のままです。最後に 1 回だけ `float` にします。第 15 章の `Decimal` は 10 進の小数を正確に、`Fraction` は分数を正確に扱います
- 価格が変わらないと、分母の価格の変化率が 0 になり、割れません。例外で止めます
- `revenue_ratio` は、価格が $(1 - 値下げ幅)$ 倍、需要が $(1 + 弾力性 \times 値下げ幅)$ 倍になるとみて、掛け合わせます。弾力性 1 では $(1 - c)(1 + c) = 1 - c^2$ で、値下げすれば必ず 1 倍を下回ります

### 完成形を読む: 新製品の価格

```python
def pricing_policy(
    price_sensitive: bool, scale_economies: bool, easy_to_imitate: bool
) -> PricingPolicy:
    """3 つの条件のうち 2 つ以上が当てはまれば、市場浸透価格にする（この記事の決め方）。

    価格に敏感な市場、量でコストが下がる、まねされやすい、は低い価格で早く広げる理由になる。
    """
    reasons = [price_sensitive, scale_economies, easy_to_imitate]
    if sum(reasons) >= 2:
        return PricingPolicy.PENETRATION
    return PricingPolicy.SKIMMING
```

- 3 つの真偽値の `sum` は、`True` の数です（`True` は 1、`False` は 0 として足されます）。2 × 2 の分類と違い、条件の **数** で決める規則です

## 19.5 取引の数

### Red: 式とモデルを照らすテストを書く

`practice/chapter19/test_channel.py` に次の内容を書きます。

<!-- replay: set practice/chapter19/test_channel.py -->
```python
import pytest

from practice.chapter19.channel import (
    Trader,
    direct_channel,
    transaction_count,
    transactions,
    wholesale_channel,
)


def traders(prefix: str, n: int) -> tuple[Trader, ...]:
    return tuple(Trader(f"{prefix}{i}") for i in range(1, n + 1))


def test_卸がなければ取引の数はメーカー数と小売数の積() -> None:
    assert transaction_count(makers=3, retailers=4) == 12
    assert transaction_count(makers=1, retailers=1) == 1


def test_卸が入ると取引の数は卸の数とメーカー数と小売数の和の積() -> None:
    assert transaction_count(makers=3, retailers=4, wholesalers=1) == 7
    assert transaction_count(makers=3, retailers=4, wholesalers=2) == 14


def test_取引の数を数える相手は1以上() -> None:
    with pytest.raises(ValueError, match="1 以上"):
        transaction_count(makers=0, retailers=4)
    with pytest.raises(ValueError, match="1 以上"):
        transaction_count(makers=3, retailers=0)
    with pytest.raises(ValueError, match="0 以上"):
        transaction_count(makers=3, retailers=4, wholesalers=-1)


def test_取引のモデルを数えると式と一致する() -> None:
    makers, retailers = traders("メーカー", 3), traders("小売", 4)
    direct = direct_channel(makers, retailers)
    assert transactions(direct) == transaction_count(3, 4)
    wholesaler = wholesale_channel(makers, retailers, "卸")
    assert transactions((wholesaler,)) == transaction_count(3, 4, 1)
```

- 最後のテストが、この章の中心です。メーカーと小売の `Trader` を作り、直接取引と卸を通した取引のつながりを組み立てて、線の数を数えます。数えた数が、`transaction_count` の式と一致することを確かめます。式とモデルの 2 つの方法で同じ数を求め、互いに確かめ合います

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter19.channel'
```

### Green: 取引の相手を指すオブジェクト

`practice/chapter19/channel.py` を作ります。

<!-- replay: set practice/chapter19/channel.py -->
```python
from dataclasses import dataclass


def transaction_count(makers: int, retailers: int, wholesalers: int = 0) -> int:
    """取引の数。卸がなければ メーカー × 小売、あれば 卸 × (メーカー ＋ 小売)。"""
    if makers < 1 or retailers < 1:
        raise ValueError("メーカーと小売は 1 以上でなければならない")
    if wholesalers < 0:
        raise ValueError("卸は 0 以上でなければならない")
    if wholesalers == 0:
        return makers * retailers
    return wholesalers * (makers + retailers)


@dataclass(frozen=True)
class Trader:
    """取引の相手"""

    name: str
    trades_with: tuple["Trader", ...] = ()


def direct_channel(
    makers: tuple[Trader, ...], retailers: tuple[Trader, ...]
) -> tuple[Trader, ...]:
    """卸を通さず、小売がすべてのメーカーと取引する。"""
    return tuple(Trader(retailer.name, makers) for retailer in retailers)


def wholesale_channel(
    makers: tuple[Trader, ...], retailers: tuple[Trader, ...], name: str
) -> Trader:
    """卸が、すべてのメーカーとすべての小売と取引する。"""
    return Trader(name, (*makers, *retailers))


def transactions(traders: tuple[Trader, ...]) -> int:
    """取引の線の数。"""
    return sum(len(trader.trades_with) for trader in traders)
```

<!-- replay: run -->
```text
11 passed
```

- `Trader` は、取引の相手の組（`trades_with`）を持ちます。型の `"Trader"` は、まだ定義の途中の自分の型を、文字列で書いたものです（第 11 章の組織単位の `children` と同じ）
- `direct_channel` は、小売ごとに「すべてのメーカー」を相手にした `Trader` を作ります。`wholesale_channel` は、卸 1 社が、すべてのメーカーとすべての小売を相手にします
- `transactions` は、各 `Trader` の相手の数を足します。線を 1 本ずつ、片方の端からだけ数えるので、2 回数えません。直接取引は小売の側から、卸を通す取引は卸の側から数えています

### 完成形を読む: チャネルの幅と VMS

```python
CHANNEL_FOR_CLASS = {
    ProductClass.CONVENIENCE: ChannelWidth.INTENSIVE,
    ProductClass.SHOPPING: ChannelWidth.SELECTIVE,
    ProductClass.SPECIALTY: ChannelWidth.EXCLUSIVE,
}


class VmsType(Enum):
    """垂直的マーケティング・システム"""

    ADMINISTERED = ("管理型", 1)
    CONTRACTUAL = ("契約型", 2)
    CORPORATE = ("企業型", 3)

    def __init__(self, label: str, control: int) -> None:
        self.label = label
        self.control = control

    def stronger_than(self, other: "VmsType") -> bool:
        """統制（チャネルを支配する力）が強いか。"""
        return self.control > other.control
```

- `CHANNEL_FOR_CLASS` は、第 18 章の `ProductClass` をキーにした表です。第 18 章の方針の表と同じ形です
- `VmsType` の値は、名前と統制の強さの組です（第 17 章の `AdopterCategory` と同じ書き方）。強さを数で持つので、`stronger_than` で比べられます

### Refactor: 完成した実装

完成形 `lib/chapter19/` と見比べてください。完成形のテストは、ここで書いたものに、新製品の価格、取引の相手が変えられないこと、チャネルの幅、VMS の統制の順、ノートブックの図（`lib/chapter19/plot.py`）のテストを足して、次のとおりです。

```bash
uv run pytest test/chapter19
```

```text
18 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter19/answer.py` に保存して、`uv run python -m practice.chapter19.answer` で実行します。

```python
from lib.chapter18.product import ProductClass
from lib.chapter19.channel import channel_width, transaction_count
from lib.chapter19.price import price_elasticity

print(price_elasticity(1000, 900, 1000, 1300), 900 * 1300 - 1000 * 1000)
print([transaction_count(3, 4, w) for w in range(3)])
print(channel_width(ProductClass.CONVENIENCE).value)
print(transaction_count(3, 3), transaction_count(3, 3, 1))
```

```text
3.0 170000
[12, 7, 14]
開放的チャネル
9 6
```

- 1 つ目の問い: 需要の変化率 30% を、価格の変化率 10% で割って、弾力性は 3.0 です。弾力的なので、売上は 17 万円増えます
- 2 つ目の問い: 直接なら 12 本、卸 1 社なら 7 本、卸 2 社なら 14 本です。卸が多すぎると、直接より増えます。原理は「卸を通せば必ず減る」ではありません
- 3 つ目の問い: 最寄品は、近くでいつでも買えることが大事なので、開放的チャネルです

卸を通した取引のオブジェクト図は、モデルから **生成した** ものです。予想で描いた図と見比べてください。

<!-- diagram: ch19-wholesale-objects -->
```plantuml
@startuml
title 卸を通した取引（第 19 章）
object ":Trader「取引の相手」" as o1 {
  name = '卸'
}
object ":Trader「取引の相手」" as o2 {
  name = 'メーカーA'
  trades_with = ()
}
object ":Trader「取引の相手」" as o3 {
  name = 'メーカーB'
  trades_with = ()
}
object ":Trader「取引の相手」" as o4 {
  name = 'メーカーC'
  trades_with = ()
}
object ":Trader「取引の相手」" as o5 {
  name = '小売X'
  trades_with = ()
}
object ":Trader「取引の相手」" as o6 {
  name = '小売Y'
  trades_with = ()
}
object ":Trader「取引の相手」" as o7 {
  name = '小売Z'
  trades_with = ()
}
o1 --> o2 : trades_with
o1 --> o3 : trades_with
o1 --> o4 : trades_with
o1 --> o5 : trades_with
o1 --> o6 : trades_with
o1 --> o7 : trades_with
@enduml
```

- 線は、卸から 6 本です。直接取引なら、小売 3 店がメーカー 3 社とそれぞれ結ぶ 9 本なので、3 本減ります
- メーカーと小売の `trades_with` は空です。線は卸の側から数えるので、相手の側には持たせていません

取引の相手と VMS のクラス図です。

<!-- diagram: ch19-channel -->
```plantuml
@startuml
title 取引の相手と VMS（第 19 章）
hide empty members
class "Trader「取引の相手」" as Trader {
  + name: str
}
enum "VmsType「垂直的マーケティング・システム」" as VmsType {
  ADMINISTERED「管理型」
  CONTRACTUAL「契約型」
  CORPORATE「企業型」
}
Trader --> "*" Trader : trades_with
@enduml
```

- `Trader` から `Trader` 自身への関連（多重度 `*`）が、自分と同じ型を指す属性です。第 11 章の組織単位の木と同じ、自己参照の関連です。ただし木ではありません。1 つのメーカーを、いくつもの小売や卸が指します。また、`Trader` は変えられないので、作った後に相手を足せません。先に作った相手だけを指すので、輪（A が B を指し、B が A を指す）はできません

### ノートブックで試す

弾力性と取引の数を、スライダーで動かして確かめます。ノートブックは `notebooks/ch19_price_and_channel.ipynb` です。アプリのディレクトリ（`apps/business-management-theory-programming/python`）で、次のコマンドで JupyterLab を起動し、メニューの Run → Run All Cells で上から順に実行します。

```bash
uv run jupyter lab --notebook-dir notebooks
```

- **値下げ幅と弾力性**: 弾力性を 1.0 にすると、値下げすれば売上の倍率の線は必ず 1 を下回ります。3.0 にすると、値下げ幅 30% あたりで線がいちばん高くなり、それより下げると倍率が戻ります
- **メーカー・小売・卸の数**: メーカーと小売を増やすほど、直接取引（左の棒）は掛け算で増え、卸を通した取引（右の棒）は足し算でしか増えません。卸の数を 3 にすると、右の棒が左を超える組み合わせがあります

図の中の文字は英語です（日本語のフォントがない環境でも表示できるように）。図を描く関数は `lib/chapter19/plot.py` にあり、テスト（`test/sliders/`）がスライダーの端の値でも図が描けることを確かめています。

## 19.6 規則で言うと

1. **比は、分数のまま計算して、最後に小数にする。** 割り切れない変化率の比を、誤差なく求められる
2. **数を式で求めたら、モデルを作って数えた数と照らす。** 2 つの方法が一致すれば、式とモデルの両方を信じられる
3. **関係の数は、片方の端からだけ数える。** 線を両方の端に持たせると、2 回数えるか、片方を直し忘れる

| 混同しやすい点 | モデルの違い |
| :--- | :--- |
| チャネルの長さと幅 | 段階の数（メーカー → 卸 → 小売）と、1 つの段階で扱う店の数 |
| 選択的チャネルと排他的チャネル | 条件に合う限られた店か、地域ごとに特定の店だけか |
| 契約型 VMS と管理型 VMS | 契約で結ぶか、契約なしに力で協力を引き出すか |
| 弾力性 1 と売上 | 弾力性 1 でも、値下げの後の売上は少し減る（$1 - c^2$ 倍） |

**このモデルが成り立たない場面**: 取引数最小化の原理は、どの卸もすべてのメーカーと小売と取引する、と置いています。実際には、卸が扱う製品や地域が分かれています。また、ネット通販のように、メーカーが多くの消費者と直接取引する費用が下がると、卸を通す理由は小さくなります。弾力性は、価格の変え幅によって値が変わります。`revenue_ratio` の「弾力性が一定」は、小さな値下げのときの見積もりです。

## 19.7 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、取引の数の式（卸なし・卸あり）を書き、メーカー 3 社・小売 4 店・卸 1 社の数を求めてください |
| 生成 | メーカー $m$ 社と小売 $r$ 店のとき、卸 1 社を通したほうが取引が少なくなるかを返す関数 `wholesaler_reduces(makers, retailers) -> bool` を、テストから書いてください |
| 交互 | 第 17 章の採用者区分と、この章の弾力性は、どちらも「割合」を求めました。採用者区分は小数（`float`）と `round` で、弾力性は `Fraction` で計算しました。違いの理由は何ですか |
| 図 | メーカー 2 社・卸 2 社・小売 3 店で、どの卸もすべてのメーカーと小売と取引する、オブジェクト図を描いてください。線は何本ですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 卸なしは $m \times r$、卸ありは $w \times (m + r)$ です。12 本と 7 本です。

    **生成**: 2 つの式を比べます。メーカーか小売が 1 社のときと、どちらも 2 社のときは、卸を通しても減りません。

    ```python
    def wholesaler_reduces(makers: int, retailers: int) -> bool:
        return transaction_count(makers, retailers, 1) < transaction_count(
            makers, retailers
        )


    def test_卸を通しても取引の数が減らない組み合わせ() -> None:
        assert wholesaler_reduces(3, 4)
        assert not wholesaler_reduces(1, 4)
        assert not wholesaler_reduces(2, 2)
    ```

    **交互**: 採用者区分は、境目（2.5%、16% など）が小数で決まっていて、小数の誤差を `round` で消せば足ります。弾力性は、2 つの比の比で、1/3 のような割り切れない値どうしを割ります。分数のまま割らないと、ちょうど 1 などの値が出ません。

    **図**: 卸それぞれが、メーカー 2 社と小売 3 店の 5 本を持ち、合わせて $2 \times (2 + 3) = 10$ 本です。直接なら $2 \times 3 = 6$ 本なので、この数では卸 2 社を通すと増えます。

## 19.8 振り返り

- 予想の 1 つ目で、需要が増えたから売上も増えた、とだけ答えませんでしたか。売上が増えるかは、弾力性が 1 より大きいかで決まります
- 予想の 2 つ目で、卸 2 社でも減ると答えませんでしたか。式を書くと、卸の数が掛け算で効くことが分かります

## 19.9 まとめ

- 需要の価格弾力性を `Fraction` で正確に計算し、値下げの後の売上の倍率を見積もった
- メーカー・卸・小売を、取引の相手を指すオブジェクトとして組み立て、線を数えて、取引の数の式と照らした
- チャネルの幅を製品の分類の表から引き、VMS の 3 型を統制の強さで比べた。ノートブックで弾力性と取引の数を動かした

第 20 章では、プロモーションと顧客の価値を扱い、連載の総まとめをします。RFM 分析で顧客に点を付け、顧客生涯価値を計算し、連載で作ったテーブルを 1 枚の ER 図にします。

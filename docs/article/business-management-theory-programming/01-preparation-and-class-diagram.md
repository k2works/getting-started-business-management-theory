---
type: Article
title: "第 1 章: 準備とはじめてのクラス図"
description: "企業の活動と付加価値を題材に、テストを先に書いて関数とクラスを作り、そのクラスを UML のクラス図で読み書きする。"
tags: [article,business-management-theory-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-05T00:00:00Z }
---

# 第 1 章: 準備とはじめてのクラス図

## 1.1 この章の地図

この章では、企業が新しく生み出した価値を表す **付加価値** を、Python の関数とクラスにします。そして、作ったクラスを **UML のクラス図** で表します。テストを先に書いてから関数を作る手順（テスト駆動開発、TDD）も、ここで体験します。

この連載では、企業経営理論の用語を、2 つの形でプログラムにします。

- **ドメインモデル**: 用語を、クラス（データと操作のまとまり）と、クラスどうしの関係にしたもの。第 1〜6 章で学びます
- **データモデル**: 同じ用語を、データベースの表（テーブル）と、表どうしの関係にしたもの。第 7 章から学びます

どちらも、UML の図で表してから、コードにします。この章は、その最初の 1 つ（クラスが 1 つだけのドメインモデル）です。

| 項目 | 内容 |
| :--- | :--- |
| 企業経営理論の題材 | 企業の活動（調達 → 変換 → 販売）、付加価値、付加価値率、ゴーイングコンサーン |
| 新しく使う Python | pytest（`def test_…` と `assert`）、関数（`def`）。クラス（`@dataclass`）は、読み方の紹介だけです（詳しくは第 2 章） |
| 新しく使うモデリング | クラス図の読み方（クラス名・属性・操作） |
| 完成形 | 付加価値と付加価値率を求める 2 つの関数と、企業を表すクラス `Company`。そのテスト |
| ファイル | 実装: `lib/chapter01/company.py`／テスト: `test/chapter01/test_company.py`（自分で書くときは、`practice/chapter01/` に、同じ名前で作ります） |
| 前提 | なし。企業経営とプログラミングの知識は要りません |

### 用語とコードの対応

| 企業経営理論の言葉 | 意味 | コードの名前 |
| :--- | :--- | :--- |
| 売上高 | 製品やサービスを売って得た金額 | `sales` |
| 外部から買った額 | 材料・部品・外注など、ほかの会社から買ったものの金額 | `purchases` |
| 付加価値 | 売上高から、外部から買った額を引いた額。企業が新しく生み出した価値 | `value_added` |
| 付加価値率 | 売上高のうち、付加価値の割合 | `value_added_ratio` |
| 企業 | 名前・売上高・外部から買った額を持ち、付加価値を求められるもの | `Company` クラス |

## 1.2 環境を準備する

### 必要なもの

| 必要なもの | 説明 |
| :--- | :--- |
| ターミナル | コマンドを打ち込む画面。Windows は「PowerShell」、macOS は「ターミナル」を、検索して開きます |
| Git | サンプルコードを入手するための道具。無いときは、ZIP ファイルでも入手できます（後述） |
| uv | Python と、必要なライブラリを用意する道具。次の手順でインストールします |
| エディタ | コードを書くための道具。[VS Code](https://code.visualstudio.com/) などをお勧めします |
| 紙と鉛筆 | 「予想する」で、図を手で描きます |

Python 本体を、先に入れておく必要はありません。uv が、必要な版（Python 3.12）を、自動で用意します。初回は、ダウンロードのために、インターネットへの接続が必要で、時間がかかります。

### コマンドの実行のしかた

この記事のコマンドは、コードブロックの内容を、そのままターミナルに貼り付けて、Enter キーを押して実行します。`$` や `>` のようなプロンプトの記号は、書いていません。

### uv をインストールする

Windows の PowerShell では、次のコマンドを実行します。

```bash
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

macOS と Linux では、次のコマンドを実行します。

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

どちらも、インターネット上のスクリプトを実行するコマンドです。実行する前に、[公式の案内](https://docs.astral.sh/uv/getting-started/installation/) に同じコマンドが書かれていることを確かめてください。インストールしたら、ターミナルを開き直して、バージョンが表示されることを確かめます。

```bash
uv --version
```

### サンプルコードを入手する

```bash
git clone https://github.com/k2works/getting-started-business-management-theory.git
```

Git が無いときは、[リポジトリのページ](https://github.com/k2works/getting-started-business-management-theory) の「Code」ボタンから「Download ZIP」を選んで入手し、展開します。

### テストが動くことを確かめる

サンプルコードは、`apps/business-management-theory-programming/python/` にあります。そこへ移動して、ライブラリを用意し、第 1 章の完成形のテストを実行します（ZIP で入手したときは、1 行目のフォルダの名前を、展開したフォルダの名前に置き換えます）。

```bash
cd getting-started-business-management-theory/apps/business-management-theory-programming/python
```

```bash
uv sync
```

```bash
uv run pytest test/chapter01
```

```text
11 passed
```

実際の画面には、ほかに、実行した場所やかかった時間も表示されます。この記事では、結果の行だけを載せます。この先のコマンドは、すべて `apps/business-management-theory-programming/python/` で実行します。

### 完成形と、自分のコード

準備の確認で、テストが**最初から通った**のは、リポジトリに、完成した実装とテストが入っているからです。

| ディレクトリ | 中身 | 使い方 |
| :--- | :--- | :--- |
| `lib/chapterNN/` | 各章の完成した実装 | 答え合わせ用。自分のコードを書き終えてから開く |
| `test/chapterNN/` | 各章の完成したテスト | 答え合わせ用 |
| `practice/chapterNN/` | **自分のコードを書く場所** | 章ごとに、自分で作る |

完成形を写すだけでは、テストを先に書く体験になりません。先に自分で考えて、書いてから、`lib/` と `test/` を開いて、答え合わせをしてください。

## 1.3 予想する

コードを読む前に、次の問いに自分で答えてみてください。紙に書くのがお勧めです。

1. ある会社の 1 年の売上高は 1,200 万円で、材料や部品などを、ほかの会社から 900 万円で買いました。この会社の付加価値は、いくらですか
2. この会社の付加価値率（売上高のうち、付加価値の割合）は、いくつですか
3. 売上高が 100 万円で、ほかの会社から 120 万円で買ったとき、付加価値はどうなりますか
4. **図を描く**: 「企業」を、1.4 の最後で説明するクラス図の書き方で、紙に描いてください。企業は、名前・売上高・外部から買った額の 3 つの値を持ち、付加価値と付加価値率を求められます。値と操作には、1.1 の「コードの名前」を使います

図の枠の例です。中身は、自分で書き入れてください。

<!-- diagram: manual -->
```plantuml
@startuml
hide empty members
class "?「企業」" as Blank {
}
note right of Blank
  1 段目: クラスの名前
  2 段目: 属性（持っている値）
  3 段目: 操作（求められること）
end note
@enduml
```

## 1.4 企業の活動と付加価値の考え方

### 企業の活動

企業は、ほかの会社や人から材料・部品・サービスを買い（**調達**）、それを製品やサービスに作り変え（**変換**）、顧客に売ります（**販売**）。この流れを、UML の **アクティビティ図** で表します。角の丸い四角が活動、矢印が順番です。

<!-- diagram: manual -->
```plantuml
@startuml
title 企業の活動
start
:調達する\n（材料・部品・サービスを外部から買う）;
:変換する\n（製品・サービスに作り変える）;
:販売する\n（顧客に売る）;
:売上高を得る;
stop
@enduml
```

### 付加価値

売上高のうち、外部から買った分は、ほかの会社が生み出した価値です。売上高から、外部から買った額を引いた残りが、その企業が変換の活動で **新しく生み出した価値**、つまり **付加価値** です。

$$付加価値 = 売上高 - 外部から買った額$$

$$付加価値率 = 付加価値 \div 売上高$$

付加価値は、社員の給料・設備の費用・利益などの元手になります。付加価値率が高いほど、売上高のうち、自社の働きで生み出した部分が多いことを表します。

付加価値の求め方には、この引き算の方法（控除法）のほかに、給料・利益などを足し合わせる方法（加算法）もあります。何を「外部から買った額」に数えるかも、資料によって違います。この記事では、上の引き算を **この記事の定義** として使います。

外部から買った額が売上高を超えると、付加価値は負になります。その企業は、価値を生み出すどころか、減らしていることになります。

### 企業が続く前提

企業は、ずっと続いていくことを前提に活動します。これを **ゴーイングコンサーン**（継続企業の前提）と呼びます。そのため企業は、1 回の取引の損得だけでなく、付加価値を生み出し続けられるかを考えます。また企業は、外の環境（顧客・取引先・社会）とやり取りしながら活動する **オープンシステム** で、顧客・社員・株主・取引先などの **ステークホルダー**（利害関係者）と関わります。ステークホルダーは、第 3 章の 3C 分析で、クラス図の関係として扱います。

### クラス図の書き方

**クラス** は、「名前の付いた、データ（値）と操作のまとまり」です。UML の **クラス図** では、クラスを 3 段の箱で描きます。例として、この章とは別の「製品」を描きます。

<!-- diagram: manual -->
```plantuml
@startuml
hide empty members
class "Product「製品」" as Product {
  + name: str
  + price: int
  + cost: int
  + profit(): int
}
@enduml
```

| 段 | 書くこと | 例 |
| :--- | :--- | :--- |
| 1 段目 | クラスの名前。この連載では、コードの名前（英語）と理論の用語（日本語）を並べる | `Product「製品」` |
| 2 段目 | **属性**: クラスが持つ値。`名前: 型` の形 | `price: int`（価格は整数） |
| 3 段目 | **操作**: クラスに頼めること。`名前(引数): 戻り値の型` の形 | `profit(): int`（利益を整数で返す） |

先頭の `+` は、「外から使ってよい」（公開）という印です。型の `str` は文字列、`int` は整数、`float` は小数です。

## 1.5 ドメインモデル

### コードの読み方（最小限）

読むために、最低限の対応を表にします。**全部を覚える必要はありません。** 分からなくなったときに、この表に戻ってきてください。

| 書き方 | 意味 | 詳しくは |
| :--- | :--- | :--- |
| `def 名前(引数):` | 関数を作る。引数を受け取って結果を返す処理に、名前を付ける | この章 |
| `return 値` | 関数の結果を返す | この章 |
| `sales: int` | 引数 `sales` は整数（`int`）を渡す、という**型ヒント**。クラス図の `sales: int` と同じ書き方 | 第 2 章 |
| `-> float` / `-> None` | 関数が返す値の型ヒント。テストの関数には `-> None` を付ける | 第 2 章 |
| `a / b` | 割り算。結果は、割り切れても小数（`float`）になる | 第 2 章 |
| `if 条件:` | 条件が成り立つときだけ、字下げした中の処理を実行する | 第 4 章 |
| `raise ValueError(...)` | 「この入力は、おかしい」と、エラーを起こして知らせる | 第 4 章 |
| `@dataclass` と `class 名前:` | 属性を並べるだけで、クラスを作る | 第 2 章 |
| `from ... import ...` | 他のファイルで作った関数などを読み込む | 第 6 章 |

テストのコードには、次の書き方が出てきます。

| 書き方 | 意味 |
| :--- | :--- |
| `def test_名前() -> None:` | テストを 1 つ作る。pytest は、`test_` で始まる名前の関数を実行する。名前は日本語でよい。「何を確かめるか」を文章で書く |
| `assert 式` | 式が成り立つ（`True` になる）ことを確かめる。成り立たなければ、テストは失敗する |
| `==` | 左と右が等しいかを調べる（`=` は、値を名前に結び付ける別の意味） |
| `with pytest.raises(ValueError, match="…"):` | 中の処理で `ValueError` が起き、その説明文に「…」が含まれることを確かめる |
| `pytest.approx(値)` | 小数を「ほぼ等しい」で比べる。割り切れない小数は、`==` でぴったり比べられない |

### Red: 最初のテストを書く

最初に、実装がまだない関数のテストを書きます。

1. 章のディレクトリを作ります。

    ```bash
    mkdir practice/chapter01
    ```

2. `practice/chapter01/test_company.py` を作って、次の内容を書きます。ファイル名は `test_` で始めます。期待する値は、紙で計算して書きます。

    <!-- replay: set practice/chapter01/test_company.py -->
    ```python
    from practice.chapter01.company import value_added


    def test_付加価値は売上高から外部から買った額を引いた値() -> None:
        assert value_added(sales=1200, purchases=900) == 300
    ```

3. テストを実行します。

    ```bash
    uv run pytest practice/chapter01
    ```

関数がないので、失敗します。**失敗を確かめることが大切です。**

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter01.company'
```

### Green: 最小の実装で通す

テストを通す最小の実装は、式をそのまま書くことです。`practice/chapter01/company.py` を作って、次の内容を書きます。

<!-- replay: set practice/chapter01/company.py -->
```python
def value_added(sales: int, purchases: int) -> int:
    return sales - purchases
```

もう一度、`uv run pytest practice/chapter01` を実行します。

<!-- replay: run -->
```text
1 passed
```

### 次のテストを足す

外部から何も買わない場合と、買った額が売上高を超える場合も、確かめます。テストのファイルの末尾に、書き足します。

<!-- replay: add practice/chapter01/test_company.py -->
```python
def test_外部から何も買わなければ付加価値は売上高と同じ() -> None:
    assert value_added(sales=500, purchases=0) == 500


def test_外部から買った額が売上高を超えると付加価値は負になる() -> None:
    assert value_added(sales=100, purchases=120) == -20
```

<!-- replay: run -->
```text
3 passed
```

この 2 つは、実装を変えなくても通ります。それでも残すのは、「付加価値は負になってよい」という、1.4 で決めた定義の記録になるからです。

次に、おかしな入力を考えます。売上高や、外部から買った額が負というのは、ありえません。ファイルの先頭を、次のようにします。`import pytest` と `from` の行の間は、1 行空けます（完成形と同じ形です）。

<!-- replay: imports practice/chapter01/test_company.py -->
```python
import pytest

from practice.chapter01.company import value_added
```

末尾に次のテストを書き足します。

<!-- replay: add practice/chapter01/test_company.py -->
```python
def test_売上高と外部から買った額は0以上でなければならない() -> None:
    with pytest.raises(ValueError, match="売上高は 0 以上"):
        value_added(sales=-1, purchases=0)
    with pytest.raises(ValueError, match="外部から買った額は 0 以上"):
        value_added(sales=100, purchases=-1)
```

実行すると、失敗します。今の実装は、負の値でも、そのまま引き算するからです。

<!-- replay: run -->
```text
1 failed, 3 passed
```

入力を確かめる 4 行を足します。

<!-- replay: set practice/chapter01/company.py -->
```python
def value_added(sales: int, purchases: int) -> int:
    if sales < 0:
        raise ValueError("売上高は 0 以上でなければならない")
    if purchases < 0:
        raise ValueError("外部から買った額は 0 以上でなければならない")
    return sales - purchases
```

<!-- replay: run -->
```text
4 passed
```

`<` は「より小さい」です。0 は許すので、`<= 0` ではなく `< 0` を使います。

### 付加価値率を求める

付加価値率の関数 `value_added_ratio` を作ります。先に、テストを書きます。`import` の行を、次のように書き換えます。

<!-- replay: imports practice/chapter01/test_company.py -->
```python
import pytest

from practice.chapter01.company import value_added, value_added_ratio
```

末尾に、次のテストを足します。2 つ目は割り切れない場合、3 つ目は、売上高が 0 で割り算ができない場合です。

<!-- replay: add practice/chapter01/test_company.py -->
```python
def test_付加価値率は付加価値を売上高で割った値() -> None:
    assert value_added_ratio(sales=1200, purchases=900) == 0.25


def test_割り切れない付加価値率は小数になる() -> None:
    assert value_added_ratio(sales=300, purchases=200) == pytest.approx(1 / 3)


def test_付加価値率を求めるには売上高が0より大きくなければならない() -> None:
    with pytest.raises(ValueError, match="売上高が 0 より大きく"):
        value_added_ratio(sales=0, purchases=0)
```

実行して、失敗することを確かめます。

<!-- replay: run -->
```text
ImportError: cannot import name 'value_added_ratio'
```

実装の末尾に足します。付加価値の計算と入力の確認は、`value_added` を使います。同じ計算を 2 回書かずに済みます。

<!-- replay: add practice/chapter01/company.py -->
```python
def value_added_ratio(sales: int, purchases: int) -> float:
    if sales <= 0:
        raise ValueError("売上高が 0 より大きくなければ、付加価値率は求められない")
    return value_added(sales, purchases) / sales
```

<!-- replay: run -->
```text
7 passed
```

`1 / 3` は、0.333… と終わらない小数です。コンピューターは小数を有限の桁で持つので、`==` でぴったり比べると、計算の順によって一致しないことがあります。`pytest.approx` は、ごくわずかな違いを許して比べます。

### 企業をクラスにする

ここまでは、売上高と外部から買った額を、毎回、別々に関数に渡していました。この 2 つは、どちらも「ある企業の」値です。そこで、名前・売上高・外部から買った額を 1 つにまとめた **企業のクラス** を作ります。

テストを先に書きます。`import` の行を書き換えて、末尾に足します。

<!-- replay: imports practice/chapter01/test_company.py -->
```python
import pytest

from practice.chapter01.company import Company, value_added, value_added_ratio
```

<!-- replay: add practice/chapter01/test_company.py -->
```python
def test_企業は名前と売上高と外部から買った額を持つ() -> None:
    company = Company(name="架空商事", sales=1200, purchases=900)
    assert company.name == "架空商事"
    assert company.sales == 1200
    assert company.purchases == 900


def test_企業の付加価値と付加価値率は関数と同じ値になる() -> None:
    company = Company(name="架空商事", sales=1200, purchases=900)
    assert company.value_added() == 300
    assert company.value_added_ratio() == 0.25
```

`Company(name="架空商事", ...)` は、クラスから、具体的な 1 社を作る書き方です。作ったもの（ここでは `company`）を **インスタンス** と呼びます。`company.name` で、そのインスタンスの属性を読みます。`company.value_added()` で、操作を呼び出します。

<!-- replay: run -->
```text
ImportError: cannot import name 'Company'
```

実装の先頭に `from dataclasses import dataclass` を、末尾にクラスを足します。`@dataclass` を付けると、属性を `名前: 型` と並べるだけで、クラスを作れます（詳しくは第 2 章）。`def` を字下げしてクラスの中に書くと、そのクラスの操作（**メソッド**）になります。メソッドの最初の引数 `self` は、そのインスタンス自身です。

<!-- replay: imports practice/chapter01/company.py -->
```python
from dataclasses import dataclass
```

<!-- replay: add practice/chapter01/company.py -->
```python
@dataclass
class Company:
    """企業"""

    name: str
    sales: int
    purchases: int

    def value_added(self) -> int:
        return value_added(self.sales, self.purchases)

    def value_added_ratio(self) -> float:
        return value_added_ratio(self.sales, self.purchases)
```

<!-- replay: run -->
```text
9 passed
```

メソッドの中の `value_added(self.sales, self.purchases)` は、メソッド自身ではなく、ファイルの上で作った関数 `value_added` を呼びます（メソッドは、`self.value_added()` と書かないと呼べません）。名前が同じなのは、どちらも同じ「付加価値」を表すからです。

クラスの直後の `"""企業"""` は、**docstring**（説明の文）です。この連載では、1 行目に理論の用語を書きます。クラス図の「`Company「企業」`」は、この 1 行目から作ります。

### Refactor: 完成した実装

テストがすべて通ったら、読みやすく整えます。ここでは、2 つの関数に、何を返すかを説明する docstring を足します。完成した `company.py` です。

<!-- replay: set practice/chapter01/company.py -->
```python
from dataclasses import dataclass


def value_added(sales: int, purchases: int) -> int:
    """付加価値 = 売上高 − 外部から買った額 を返す。企業が新しく生み出した価値。"""
    if sales < 0:
        raise ValueError("売上高は 0 以上でなければならない")
    if purchases < 0:
        raise ValueError("外部から買った額は 0 以上でなければならない")
    return sales - purchases


def value_added_ratio(sales: int, purchases: int) -> float:
    """付加価値率 = 付加価値 ÷ 売上高 を返す。売上高のうち、自社で生み出した割合。"""
    if sales <= 0:
        raise ValueError("売上高が 0 より大きくなければ、付加価値率は求められない")
    return value_added(sales, purchases) / sales


@dataclass
class Company:
    """企業"""

    name: str
    sales: int
    purchases: int

    def value_added(self) -> int:
        return value_added(self.sales, self.purchases)

    def value_added_ratio(self) -> float:
        return value_added_ratio(self.sales, self.purchases)
```

テストを実行して、件数が変わらないことを確かめます。

<!-- replay: run -->
```text
9 passed
```

**テストが通っているから、安心して書き換えられます。**

完成形のテストです。自分で書いたものより、境界のテストが 2 つ多く入っています（売上高が 0 の付加価値、売上高が 1 の付加価値率）。`test/chapter01/test_company.py` は `lib.` から読み込みます。自分のファイルでは、`lib.` を `practice.` にします。

```python
import pytest

from lib.chapter01.company import Company, value_added, value_added_ratio


def test_付加価値は売上高から外部から買った額を引いた値() -> None:
    assert value_added(sales=1200, purchases=900) == 300


def test_外部から何も買わなければ付加価値は売上高と同じ() -> None:
    assert value_added(sales=500, purchases=0) == 500


def test_外部から買った額が売上高を超えると付加価値は負になる() -> None:
    assert value_added(sales=100, purchases=120) == -20


def test_売上高と外部から買った額は0以上でなければならない() -> None:
    with pytest.raises(ValueError, match="売上高は 0 以上"):
        value_added(sales=-1, purchases=0)
    with pytest.raises(ValueError, match="外部から買った額は 0 以上"):
        value_added(sales=100, purchases=-1)


def test_売上高が0でも付加価値は求められる() -> None:
    assert value_added(sales=0, purchases=0) == 0


def test_付加価値率は付加価値を売上高で割った値() -> None:
    assert value_added_ratio(sales=1200, purchases=900) == 0.25


def test_割り切れない付加価値率は小数になる() -> None:
    assert value_added_ratio(sales=300, purchases=200) == pytest.approx(1 / 3)


def test_付加価値率を求めるには売上高が0より大きくなければならない() -> None:
    with pytest.raises(ValueError, match="売上高が 0 より大きく"):
        value_added_ratio(sales=0, purchases=0)


def test_売上高が1でも付加価値率は求められる() -> None:
    assert value_added_ratio(sales=1, purchases=0) == 1


def test_企業は名前と売上高と外部から買った額を持つ() -> None:
    company = Company(name="架空商事", sales=1200, purchases=900)
    assert company.name == "架空商事"
    assert company.sales == 1200
    assert company.purchases == 900


def test_企業の付加価値と付加価値率は関数と同じ値になる() -> None:
    company = Company(name="架空商事", sales=1200, purchases=900)
    assert company.value_added() == 300
    assert company.value_added_ratio() == 0.25
```

章全体のテストは次のとおりです。

```bash
uv run pytest test/chapter01
```

```text
11 passed
```

### 予想の答え合わせ

予想した答えを、プログラムで確かめます。まず、図です。次のクラス図は、完成した `Company` クラスから、**プログラムで生成した** ものです（生成の仕組みは、この連載の検査ツール `article_tools.render_diagrams` にあります）。手で描いた図と見比べてください。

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

見比べる観点です。

- **属性と操作を、別の段に分けたか**: 売上高のように「持っている値」は属性、付加価値のように「求められること」は操作です。付加価値を属性にすると、売上高を変えたときに、付加価値を一緒に直し忘れるおそれがあります
- **操作に、売上高を引数として書いていないか**: 操作 `value_added()` の括弧の中は空です。売上高は、そのインスタンス自身が持っているからです（コードの `self`）
- **型を書いたか**: 付加価値は整数（`int`）、付加価値率は小数（`float`）です

次に、数値です。次の内容を `practice/chapter01/answer.py` に保存して、`uv run python -m practice.chapter01.answer` で実行します（自分の実装を使うときは、`lib.` を `practice.` にします）。

```python
from lib.chapter01.company import Company

company = Company(name="架空商事", sales=1200, purchases=900)
print(company.value_added())
print(company.value_added_ratio())
loss = Company(name="赤字商事", sales=100, purchases=120)
print(loss.value_added())
```

```text
300
0.25
-20
```

- 1 つ目の問い: 付加価値は 1,200 − 900 = 300 万円です
- 2 つ目の問い: 付加価値率は 300 ÷ 1,200 = 0.25、つまり 25% です。売上高の 4 分の 3 は、ほかの会社が生み出した価値です
- 3 つ目の問い: 付加価値は −20 万円です。1.4 で決めたとおり、エラーではなく負の値になります

## 1.6 規則で言うと

1. **用語は、名前の付いた関数かクラスにする。** 理論の用語 1 つを、コードの名前 1 つにする
2. **先にテストを書く。** 手で計算できる値を期待値にする
3. **境界を確かめる。** 0 を許すか（`< 0`）、許さないか（`<= 0`）は、0 のテストで決める
4. **持つ値は属性、求めることは操作にする。** 計算で求められる値を、属性として二重に持たない

| 混同しやすい点 | 違い |
| :--- | :--- |
| 売上高と付加価値 | 売上高には、ほかの会社が生み出した価値（外部から買った額）が含まれます。付加価値は、それを引いた、自社で生み出した分です |
| 付加価値と利益 | 付加価値は、給料や設備の費用を引く前の額です。利益は、付加価値から、さらに給料などの費用を引いた残りです |
| クラスとインスタンス | クラスは「企業とは何を持ち、何ができるか」という型紙です。インスタンスは、型紙から作った具体的な 1 社（架空商事）です |
| 属性と操作 | 属性は持っている値（`sales: int`）、操作は頼めること（`value_added(): int`）です。クラス図では、別の段に書きます |

**このモデルが成り立たない場面**: この章の `Company` は、1 年分の合計だけを持ちます。月ごとの変化や、どの製品で付加価値を生んだのかは分かりません（事業ごとの分け方は第 5・6 章）。また、何を「外部から買った額」に数えるか（外注費や減価償却費を含めるか、など）で、付加価値は変わります。違う資料の付加価値を比べるときは、定義をそろえてください。

## 1.7 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、`value_added`、`value_added_ratio`、`Company` を自分で書いてください。その後、本文と見比べます |
| 生成 | 社員 1 人当たりの付加価値（付加価値 ÷ 社員の数）を求める関数 `value_added_per_employee` を、テストから書いてください。社員の数は 1 人以上とします |
| 多様 | 売上高 800 万円、外部から買った額 560 万円の会社の付加価値率を、手で計算してから確かめてください |
| 図 | 社員の数を持ち、1 人当たりの付加価値を求められるように `Company` を広げたときの、クラス図を描いてください |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 本文の完成形と見比べます。次の 3 点を確かめてください。

    - 売上高と外部から買った額が負のとき、`ValueError` を出しているか
    - `value_added_ratio` が、`value_added` を使っているか
    - `Company` のメソッドが、関数を呼んでいるか（同じ計算を 2 回書いていないか）

    **生成**: テストを先に書きます。

    ```python
    def test_1人当たりの付加価値は付加価値を社員の数で割った値() -> None:
        assert value_added_per_employee(sales=1200, purchases=900, employees=4) == 75


    def test_社員の数は1人以上でなければならない() -> None:
        with pytest.raises(ValueError):
            value_added_per_employee(sales=1200, purchases=900, employees=0)
    ```

    実装の例です。

    ```python
    def value_added_per_employee(sales: int, purchases: int, employees: int) -> float:
        if employees < 1:
            raise ValueError("社員の数は 1 人以上でなければならない")
        return value_added(sales, purchases) / employees
    ```

    **多様**: 付加価値は 800 − 560 = 240 万円、付加価値率は 240 ÷ 800 = 0.3 です。

    ```python
    def test_多様の解答() -> None:
        assert value_added_ratio(800, 560) == pytest.approx(0.3)
    ```

    **図**: 属性に `employees: int` を、操作に `value_added_per_employee(): float` を足します。1 人当たりの付加価値は、売上高などから求められるので、属性にはしません。

    <!-- diagram: manual -->
    ```plantuml
    @startuml
    hide empty members
    class "Company「企業」" as Company {
      + name: str
      + sales: int
      + purchases: int
      + employees: int
      + value_added(): int
      + value_added_ratio(): float
      + value_added_per_employee(): float
    }
    @enduml
    ```

## 1.8 振り返り

次の 3 つを、短くノートに書いてください。

- 予想した値と図は、答えと一致しましたか。違っていたら、何が原因でしたか
- 詰まった所はどこでしたか
- 身の回りの会社やお店で、「外部から買ったもの」と「自分で生み出したもの」を分けてみると、何が見えますか

## 1.9 まとめ

- 付加価値と付加価値率を、`value_added`、`value_added_ratio` の 2 つの関数にした
- 企業の値と操作を、`Company` クラスにまとめ、クラス図（クラス名・属性・操作の 3 段）で表した
- テストを先に書いて失敗を確かめ、最小の実装で通し、整える手順（Red → Green → Refactor）を体験した
- 図は、手で描いてから、プログラムで生成した図と見比べる

第 2 章では、値オブジェクトを学び、経営理念・ビジョン・戦略・計画の階層と、計画の期間（短期・中期・長期）をモデルにします。

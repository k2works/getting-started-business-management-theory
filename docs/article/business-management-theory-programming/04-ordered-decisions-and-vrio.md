---
type: Article
title: "第 4 章: 順序のある判定と VRIO 分析"
description: "VRIO 分析を題材に、問いの順序に意味がある判定を、条件分岐と早期リターンで書く。数えるだけの判定がなぜ誤るかを、テストで確かめる。"
tags: [article,business-management-theory-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-05T00:00:00Z }
---

# 第 4 章: 順序のある判定と VRIO 分析

## 4.1 この章の地図

第 3 章の SWOT 分析で「強み」と書いたものは、本当に競争で勝てる強みでしょうか。この章では、経営資源の強さを 4 つの問いで判定する **VRIO 分析** を、関数にします。

VRIO 分析の 4 つの問いには、**問う順序** があります。前の問いに「いいえ」と答えたら、後の問いには進みません。この章では、順序のある判定を、条件分岐と **早期リターン** で書きます。そして、「はい」の数を数えるだけの判定がなぜ誤るのかを、テストで確かめます。

| 項目 | 内容 |
| :--- | :--- |
| 企業経営理論の題材 | VRIO 分析（経済的価値・希少性・模倣困難性・組織）、競争上の意味、ポジショニング型とリソース型の戦略論、コアコンピタンス |
| 新しく使う Python | `if` の連なりと早期リターン、`not`、`bool` |
| 新しく使うモデリング | 順序のある判定（アクティビティ図で表す判定の流れ） |
| 完成形 | `VrioAssessment`・`CompetitiveImplication` と、関数 `competitive_implication`・`sustained_resources`。そのテスト |
| ファイル | 実装: `lib/chapter04/vrio.py`／テスト: `test/chapter04/test_vrio.py`（自分で書くときは `practice/chapter04/`） |
| 前提 | 第 3 章（列挙型、リストの内包表記） |

### 用語とコードの対応

| 企業経営理論の言葉 | 意味 | コードの名前 |
| :--- | :--- | :--- |
| 経営資源 | 企業が持つ、人・設備・技術・ブランド・販売網など | `VrioAssessment.resource` |
| 経済的価値（Value） | その資源で、機会を活かすか脅威を避けられるか | `valuable` |
| 希少性（Rarity） | その資源を持つ競合が少ないか | `rare` |
| 模倣困難性（Inimitability） | 持たない競合が、手に入れるのに大きなコストがかかるか | `inimitable` |
| 組織（Organization） | その資源を活かす仕組み（体制・ルール）が社内にあるか | `organized` |
| 競争上の意味 | 4 つの問いの答えから決まる、競争での位置 | `CompetitiveImplication` |

## 4.2 予想する

架空商事の 4 つの経営資源を、VRIO の 4 つの問いで評価しました（はい = ○、いいえ = ×）。

| 経営資源 | 価値 | 希少性 | 模倣困難性 | 組織 |
| :--- | :---: | :---: | :---: | :---: |
| 調理の技術 | ○ | ○ | ○ | ○ |
| 業務用の販売網 | ○ | ○ | × | ○ |
| 工場の立地 | ○ | × | × | ○ |
| 古い生産設備 | × | ○ | ○ | ○ |

1. それぞれの資源の競争上の意味は、4.3 の 5 つのどれになりますか
2. 「古い生産設備」は、4 つの問いのうち 3 つが ○ です。「調理の技術」の次に強い資源だと言えるでしょうか
3. **図を描く**: VRIO 分析の評価（`VrioAssessment`）と競争上の意味（`CompetitiveImplication`）のクラス図を描いてください。評価は、資源の名前と 4 つの問いの答え（`bool`）を持ち、競争上の意味を求められます。競争上の意味は列挙型で、5 つの値を持ちます

## 4.3 VRIO 分析の考え方

### 戦略論の 2 つの見方

企業が競争で勝つ理由の説明には、大きく 2 つの見方があります。

| 見方 | 勝つ理由 | 主に見るもの |
| :--- | :--- | :--- |
| ポジショニング型 | 儲かる業界の、有利な位置にいるから | 外部環境（業界の構造。第 8 章の 5 つの競争要因） |
| リソース型（資源に基づく見方） | ほかの企業が持たない経営資源を持つから | 内部環境（自社の経営資源） |

VRIO 分析は、リソース型の見方で、経営資源の強さを判定する枠組みです。SWOT 分析の「強み」を、さらに問い詰める道具と言えます。

### 4 つの問いと順序

VRIO 分析は、次の順に問います。どこかで「いいえ」になったら、そこで競争上の意味が決まります。

<!-- diagram: manual -->
```plantuml
@startuml
title VRIO 分析の判定の順
start
if (経済的価値があるか（V）) then (いいえ)
  :競争劣位;
  stop
endif
if (希少か（R）) then (いいえ)
  :競争均衡;
  stop
endif
if (真似されにくいか（I）) then (いいえ)
  :一時的な競争優位;
  stop
endif
if (活かす組織があるか（O）) then (いいえ)
  :活かしきれていない競争優位;
  stop
endif
:持続的な競争優位;
stop
@enduml
```

| 答え | 競争上の意味 | 理由 |
| :--- | :--- | :--- |
| V が × | 競争劣位 | 価値のない資源は、持っていても戦えない |
| V は ○、R が × | 競争均衡 | 価値はあるが、競合も持っている。持っていないと負けるが、持っていても差はつかない |
| V・R は ○、I が × | 一時的な競争優位 | 今は差がつくが、競合がすぐに真似できる |
| V・R・I は ○、O が × | 活かしきれていない競争優位 | 強い資源を持つが、活かす仕組みがない |
| すべて ○ | 持続的な競争優位 | 差が長く続く |

最後から 2 つ目の呼び名は、資料によって表し方が違うので、この記事の呼び名です。

この順序には意味があります。たとえば、価値のない資源は、どれほど希少で真似されにくくても、競争の役に立ちません。「4 つのうち 3 つが ○ だから、かなり強い」とは言えないのです。

### 真似されにくさとコアコンピタンス

資源が真似されにくくなる理由には、その資源ができるまでの歴史（時間をかけて積み上げた）、強さの理由が外から分かりにくいこと、社内の人間関係や文化に根ざしていること、などがあります。

**コアコンピタンス** は、顧客に価値をもたらし、競合に真似されにくく、いくつもの製品や事業に広げられる、企業の中核の能力です。VRIO で持続的な競争優位と判定された能力は、コアコンピタンスの候補になります。この章では、持続的な競争優位の資源を取り出す関数を作ります。

## 4.4 ドメインモデル

### 新しく使う書き方

| 書き方 | 意味 |
| :--- | :--- |
| `bool` | `True`（はい）か `False`（いいえ）の型 |
| `not x` | `x` が `True` なら `False`、`False` なら `True` |
| `if not x:` の後に `return` | 条件に当てはまったら、そこで関数を終える（**早期リターン**）。後の行は実行しない |

### Red: 両端のテストから書く

`practice/chapter04/` を作り、`practice/chapter04/test_vrio.py` に、4 つとも ○ の場合と、4 つとも × の場合のテストを書きます。`_assess` は、評価を短く作る補助の関数です。

<!-- replay: set practice/chapter04/test_vrio.py -->
```python
import dataclasses

import pytest

from practice.chapter04.vrio import (
    CompetitiveImplication,
    VrioAssessment,
    competitive_implication,
)


def _assess(v: bool, r: bool, i: bool, o: bool) -> VrioAssessment:
    return VrioAssessment("調理の技術", valuable=v, rare=r, inimitable=i, organized=o)


def test_4つの問いがすべてはいなら持続的な競争優位() -> None:
    implication = competitive_implication(_assess(True, True, True, True))
    assert implication is CompetitiveImplication.SUSTAINED_ADVANTAGE


def test_価値がなければ競争劣位() -> None:
    implication = competitive_implication(_assess(False, False, False, False))
    assert implication is CompetitiveImplication.DISADVANTAGE
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter04.vrio'
```

### Green: 数えるだけの判定

5 つの競争上の意味は、弱い順に並んでいます。「○ の数が 0 なら競争劣位、4 なら持続的な競争優位」と考えると、○ の数で判定できそうです。まず、その考えで書いてみます。`practice/chapter04/vrio.py` を作ります。

<!-- replay: set practice/chapter04/vrio.py -->
```python
from dataclasses import dataclass
from enum import Enum


class CompetitiveImplication(Enum):
    """競争上の意味"""

    DISADVANTAGE = "競争劣位"
    PARITY = "競争均衡"
    TEMPORARY_ADVANTAGE = "一時的な競争優位"
    UNEXPLOITED_ADVANTAGE = "活かしきれていない競争優位"
    SUSTAINED_ADVANTAGE = "持続的な競争優位"


@dataclass(frozen=True)
class VrioAssessment:
    """VRIO 分析"""

    resource: str
    valuable: bool
    rare: bool
    inimitable: bool
    organized: bool


def competitive_implication(assessment: VrioAssessment) -> CompetitiveImplication:
    answers = [
        assessment.valuable,
        assessment.rare,
        assessment.inimitable,
        assessment.organized,
    ]
    return list(CompetitiveImplication)[sum(answers)]
```

`sum(answers)` は、`True` を 1、`False` を 0 として足します。つまり ○ の数です。`list(CompetitiveImplication)` は、5 つのメンバーを定義の順に並べたリストで、`[番号]` で番号目（0 から数える）を取り出します。

<!-- replay: run -->
```text
2 passed
```

両端のテストは通りました。

### Red: 順序のテストを足す

予想の問い 2 の場合を、テストにします。価値がなければ、ほかの 3 つが ○ でも、競争劣位のはずです。末尾に足します。

<!-- replay: add practice/chapter04/test_vrio.py -->
```python
def test_価値がなければほかの問いがはいでも競争劣位() -> None:
    implication = competitive_implication(_assess(False, True, True, True))
    assert implication is CompetitiveImplication.DISADVANTAGE
```

<!-- replay: run -->
```text
1 failed, 2 passed
```

○ が 3 つなので、数えるだけの判定は「活かしきれていない競争優位」を返してしまいます。**両端のテストだけでは、この誤りに気づけません。** 判定の規則に順序があるときは、順序が効く場合（前の問いが ×、後の問いが ○）をテストに入れます。

### Green: 順に問い、最初の「いいえ」で決める

アクティビティ図のとおりに、上から順に問い、× なら、そこで `return` します。関数を書き換えます（`practice/chapter04/vrio.py` 全体を、次の内容にします）。

<!-- replay: set practice/chapter04/vrio.py -->
```python
from dataclasses import dataclass
from enum import Enum


class CompetitiveImplication(Enum):
    """競争上の意味"""

    DISADVANTAGE = "競争劣位"
    PARITY = "競争均衡"
    TEMPORARY_ADVANTAGE = "一時的な競争優位"
    UNEXPLOITED_ADVANTAGE = "活かしきれていない競争優位"
    SUSTAINED_ADVANTAGE = "持続的な競争優位"


@dataclass(frozen=True)
class VrioAssessment:
    """VRIO 分析"""

    resource: str
    valuable: bool
    rare: bool
    inimitable: bool
    organized: bool


def competitive_implication(assessment: VrioAssessment) -> CompetitiveImplication:
    """V → R → I → O の順に問い、最初の「いいえ」で競争上の意味を決める。"""
    if not assessment.valuable:
        return CompetitiveImplication.DISADVANTAGE
    if not assessment.rare:
        return CompetitiveImplication.PARITY
    if not assessment.inimitable:
        return CompetitiveImplication.TEMPORARY_ADVANTAGE
    if not assessment.organized:
        return CompetitiveImplication.UNEXPLOITED_ADVANTAGE
    return CompetitiveImplication.SUSTAINED_ADVANTAGE
```

<!-- replay: run -->
```text
3 passed
```

- `if not assessment.valuable:` は、「価値がないなら」です。当てはまれば、`return` で関数を終え、後の `if` は調べません
- 4 つの `if` のどれにも当てはまらなければ、最後の行に来ます。そのときは 4 つとも ○ です
- コードの `if` の並びが、アクティビティ図の判定の並びと、1 対 1 に対応します。順序を入れ替えると、判定の意味が変わります

### 残りの 3 つの場合

途中の問いで × になる 3 つの場合も、テストで確かめます。末尾に足します。

<!-- replay: add practice/chapter04/test_vrio.py -->
```python
def test_価値があっても希少でなければ競争均衡() -> None:
    implication = competitive_implication(_assess(True, False, True, True))
    assert implication is CompetitiveImplication.PARITY


def test_価値があり希少でも真似しやすければ一時的な競争優位() -> None:
    implication = competitive_implication(_assess(True, True, False, True))
    assert implication is CompetitiveImplication.TEMPORARY_ADVANTAGE


def test_組織が活かせなければ活かしきれていない競争優位() -> None:
    implication = competitive_implication(_assess(True, True, True, False))
    assert implication is CompetitiveImplication.UNEXPLOITED_ADVANTAGE
```

<!-- replay: run -->
```text
6 passed
```

どのテストも、× を 1 つだけにして、その後ろの問いは ○ にしています。後ろが ○ でも、前の × で決まることを確かめるためです。

### 評価から競争上の意味を求める

評価のインスタンスから、`assessment.implication()` と書けるように、メソッドを足します。値オブジェクトであることも確かめます。末尾に足します。

<!-- replay: add practice/chapter04/test_vrio.py -->
```python
def test_評価のメソッドは関数と同じ結果を返す() -> None:
    assessment = _assess(True, False, False, False)
    assert assessment.implication() is competitive_implication(assessment)


def test_評価は作った後で変えられない() -> None:
    assessment = _assess(True, False, False, False)
    with pytest.raises(dataclasses.FrozenInstanceError):
        assessment.rare = True  # type: ignore[misc]
```

<!-- replay: run -->
```text
1 failed, 7 passed
```

`VrioAssessment` に、メソッドを足します。クラスの部分を、次のように書き換えます。

<!-- replay: set practice/chapter04/vrio.py -->
```python
from dataclasses import dataclass
from enum import Enum


class CompetitiveImplication(Enum):
    """競争上の意味"""

    DISADVANTAGE = "競争劣位"
    PARITY = "競争均衡"
    TEMPORARY_ADVANTAGE = "一時的な競争優位"
    UNEXPLOITED_ADVANTAGE = "活かしきれていない競争優位"
    SUSTAINED_ADVANTAGE = "持続的な競争優位"


@dataclass(frozen=True)
class VrioAssessment:
    """VRIO 分析"""

    resource: str
    valuable: bool
    rare: bool
    inimitable: bool
    organized: bool

    def implication(self) -> CompetitiveImplication:
        return competitive_implication(self)


def competitive_implication(assessment: VrioAssessment) -> CompetitiveImplication:
    """V → R → I → O の順に問い、最初の「いいえ」で競争上の意味を決める。"""
    if not assessment.valuable:
        return CompetitiveImplication.DISADVANTAGE
    if not assessment.rare:
        return CompetitiveImplication.PARITY
    if not assessment.inimitable:
        return CompetitiveImplication.TEMPORARY_ADVANTAGE
    if not assessment.organized:
        return CompetitiveImplication.UNEXPLOITED_ADVANTAGE
    return CompetitiveImplication.SUSTAINED_ADVANTAGE
```

<!-- replay: run -->
```text
8 passed
```

メソッド `implication` は、クラスより後で定義した関数 `competitive_implication` を呼んでいます。メソッドの中身は、呼ばれたときに実行されるので、定義の順は問題になりません。

### 持続的な競争優位の資源を取り出す

最後に、評価の並びから、持続的な競争優位になる資源の名前だけを取り出す関数を作ります。コアコンピタンスの候補を探す道具です。`import` の行を書き換えます。

<!-- replay: imports practice/chapter04/test_vrio.py -->
```python
import dataclasses

import pytest

from practice.chapter04.vrio import (
    CompetitiveImplication,
    VrioAssessment,
    competitive_implication,
    sustained_resources,
)
```

<!-- replay: add practice/chapter04/test_vrio.py -->
```python
def test_持続的な競争優位の経営資源だけを名前で取り出す() -> None:
    assessments = [
        VrioAssessment("調理の技術", True, True, True, True),
        VrioAssessment("工場の立地", True, False, False, True),
        VrioAssessment("業務用の販売網", True, True, True, True),
    ]
    assert sustained_resources(assessments) == ["調理の技術", "業務用の販売網"]
```

<!-- replay: run -->
```text
ImportError: cannot import name 'sustained_resources'
```

<!-- replay: add practice/chapter04/vrio.py -->
```python
def sustained_resources(assessments: list[VrioAssessment]) -> list[str]:
    """持続的な競争優位になる経営資源の名前を、並びの順に返す。"""
    return [
        assessment.resource
        for assessment in assessments
        if assessment.implication() is CompetitiveImplication.SUSTAINED_ADVANTAGE
    ]
```

<!-- replay: run -->
```text
9 passed
```

### Refactor: 完成した実装

完成形 `lib/chapter04/vrio.py` と見比べてください。章全体のテストは次のとおりです。

```bash
uv run pytest test/chapter04
```

```text
9 passed
```

### 予想の答え合わせ

完成した実装から **生成した** クラス図です。

<!-- diagram: ch04-vrio -->
```plantuml
@startuml
title VRIO 分析（第 4 章）
hide empty members
class "VrioAssessment「VRIO 分析」" as VrioAssessment {
  + resource: str
  + valuable: bool
  + rare: bool
  + inimitable: bool
  + organized: bool
  + implication(): CompetitiveImplication
}
enum "CompetitiveImplication「競争上の意味」" as CompetitiveImplication {
  DISADVANTAGE「競争劣位」
  PARITY「競争均衡」
  TEMPORARY_ADVANTAGE「一時的な競争優位」
  UNEXPLOITED_ADVANTAGE「活かしきれていない競争優位」
  SUSTAINED_ADVANTAGE「持続的な競争優位」
}
@enduml
```

見比べる観点です。

- **関連がない**: 評価から競争上の意味への矢印は、ありません。評価は競争上の意味を **属性として持たず**、操作 `implication()` で **求める** からです。持つと、4 つの答えを変えたときに、意味を直し忘れるおそれがあります（第 1 章の付加価値と同じ考え方）
- **判定の順は、クラス図には描けない**: クラス図は構造だけを描きます。問いの順は、4.3 のアクティビティ図と、コードの `if` の並びと、テストが表します
- **列挙型の並び**: 5 つの値を、弱い順に並べました。並びには、図を読む人への意味しかありません。判定は、並びに頼らず `if` で決めています（数えるだけの判定は、並びに頼って誤りました）

数値の問いを確かめます。次の内容を `practice/chapter04/answer.py` に保存して、`uv run python -m practice.chapter04.answer` で実行します。

```python
from lib.chapter04.vrio import VrioAssessment

assessments = [
    VrioAssessment("調理の技術", True, True, True, True),
    VrioAssessment("業務用の販売網", True, True, False, True),
    VrioAssessment("工場の立地", True, False, False, True),
    VrioAssessment("古い生産設備", False, True, True, True),
]
for assessment in assessments:
    print(assessment.resource, assessment.implication().value)
```

```text
調理の技術 持続的な競争優位
業務用の販売網 一時的な競争優位
工場の立地 競争均衡
古い生産設備 競争劣位
```

- 1 つ目の問い: 上の出力のとおりです。調理の技術だけが、持続的な競争優位になります
- 2 つ目の問い: 言えません。「古い生産設備」は、最初の問い（価値）が × なので、競争劣位です。○ の数は 3 つで、業務用の販売網と同じですが、意味はまったく違います

## 4.5 規則で言うと

1. **問いの順に意味がある判定は、順に `if` で問い、早期リターンで書く。** コードの並びが、判定の流れの図と対応する
2. **数えるだけで済ませない。** 両端のテストだけでは、順序の誤りに気づけない。前が ×、後ろが ○ の場合をテストに入れる
3. **求められるものは、属性にせず操作にする。** 答えが変わったら、意味も変わる

| 混同しやすい点 | モデルの違い |
| :--- | :--- |
| 競争均衡と競争劣位 | どちらも差がつかないが、競争均衡は「持たないと負ける」資源（V は ○）、競争劣位は「持っていても役に立たない」資源（V が ×）。判定の最初の `if` で分かれる |
| 一時的な競争優位と持続的な競争優位 | 模倣困難性（I）の答えの違い。一時的な優位は、競合が真似したときに、競争均衡に移る |
| ポジショニング型とリソース型 | ポジショニング型は業界の構造（外部）を、リソース型は経営資源（内部）を見る。モデルでは、前者は業界のクラス（第 7・8 章）、後者は経営資源の評価（この章）になる |
| 強み（SWOT）と持続的な競争優位（VRIO） | SWOT の強みは「プラスの内部要因」という分類。VRIO は、その強みが競争でどこまで効くかの判定。強みでも、競争均衡のことがある |

**このモデルが成り立たない場面**: この章のモデルは、4 つの問いに ○ か × で答えます。実際には「やや希少」のように程度がありますが、このモデルでは表せません。また、判定は評価した時点のもので、競合が真似を進めれば、模倣困難性の答えは変わります。評価を、いつ行ったかと一緒に記録する必要があります（時間のあるデータは第 14 章）。

## 4.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、`competitive_implication` を、アクティビティ図から書いてください |
| 生成 | 評価の並びから、競争上の意味ごとの資源の数を数える関数 `count_by_implication(assessments) -> dict[CompetitiveImplication, int]` を、テストから書いてください |
| 多様 | 価値 ○・希少性 ×・模倣困難性 ○・組織 × の資源の競争上の意味を、手で判定してから確かめてください |
| 図 | 「業務用の販売網」の判定の流れを、4.3 のアクティビティ図に、通った道を太線でなぞるつもりで、紙に描いてください。どの判定で止まりますか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: `if not` の順が V → R → I → O になっているか、最後の `return` が持続的な競争優位かを確かめてください。

    **生成**: 第 3 章の `counts` と同じ形です。

    ```python
    def count_by_implication(
        assessments: list[VrioAssessment],
    ) -> dict[CompetitiveImplication, int]:
        return {
            implication: len([a for a in assessments if a.implication() is implication])
            for implication in CompetitiveImplication
        }


    def test_競争上の意味ごとに数える() -> None:
        counts = count_by_implication([VrioAssessment("技術", True, True, True, True)])
        assert counts[CompetitiveImplication.SUSTAINED_ADVANTAGE] == 1
        assert counts[CompetitiveImplication.PARITY] == 0
    ```

    **多様**: 希少性が × なので、競争均衡です。模倣困難性と組織の答えは、判定に使われません。

    ```python
    def test_多様の解答() -> None:
        assessment = VrioAssessment("例", True, False, True, False)
        assert assessment.implication() is CompetitiveImplication.PARITY
    ```

    **図**: 価値 ○ → 希少性 ○ → 模倣困難性 × で止まり、「一時的な競争優位」に進みます。組織の判定には進みません。

## 4.7 振り返り

- 予想の問い 2 で、○ の数で考えましたか。順序に気づいたのは、どの時点でしたか
- 数えるだけの判定が通ったテストと、通らなかったテストの違いは何でしたか
- 身の回りの判定で、順序に意味があるもの（たとえば、入場の確認: 券がなければ、年齢を確かめても意味がない）を挙げてください

## 4.8 まとめ

- VRIO 分析の 4 つの問いを、順に `if` で問い、早期リターンで競争上の意味を決めた
- ○ の数を数えるだけの判定は、両端のテストを通っても、順序が効く場合に誤ることを、テストで確かめた
- 判定の流れはアクティビティ図で、構造はクラス図で描き分けた

第 5 章では、2 軸の分類と状態を学び、アンゾフの成長ベクトルと PPM をモデルにします。

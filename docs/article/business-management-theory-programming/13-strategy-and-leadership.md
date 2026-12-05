---
type: Article
title: "第 13 章: 方針の差し替え（モチベーションとリーダーシップ）"
description: "期待理論を、期待と成果ごとの道具性・誘意性の積の合計にする。リーダーシップのコンティンジェンシー理論を、状況からスタイルを選ぶ関数にし、リーダーが持つ方針として差し替えられるようにする（ストラテジー）。"
tags: [article,business-management-theory-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-05T00:00:00Z }
---

# 第 13 章: 方針の差し替え（モチベーションとリーダーシップ）

## 13.1 この章の地図

第 11・12 章では、組織の形と移り変わりを扱いました。この章では、組織の中の **人** に進みます。人をやる気にさせるもの（**モチベーション**）と、人を導くはたらき（**リーダーシップ**）です。

リーダーシップの理論の多くは、「どんな状況で、どのスタイルが効果的か」を述べます。理論ごとに、状況の見方とスタイルの選び方が違います。この章では、**状況からスタイルを選ぶ方法** を関数にし、リーダーが持つ **方針** として差し替えられるようにします。選び方（アルゴリズム）を、使う側から切り離して差し替える設計を、**ストラテジー** と呼びます。

| 項目 | 内容 |
| :--- | :--- |
| 企業経営理論の題材 | 科学的管理法と人間関係論、モチベーションの内容理論（欲求段階説ほか）と過程理論（期待理論ほか）、リーダーシップの行動類型論（PM 理論ほか）とコンティンジェンシー理論（フィードラー、SL 理論ほか） |
| 新しく使う Python | 関数を値として渡す、`Callable` の型、`match` 文 |
| 新しく使うモデリング | 方針の差し替え（ストラテジー）、順序のある列挙型 |
| 完成形 | `Need`・`dominant_need`・`Outcome`・`expectancy_motivation`、`Favorableness`・`Maturity`・`Situation`・`LeadershipStyle`・`fiedler_style`・`SL_STYLES`・`situational_style`・`Leader`・`PmType`・`pm_type`。そのテスト |
| ファイル | 実装: `lib/chapter13/motivation.py`・`lib/chapter13/leadership.py`／テスト: `test/chapter13/`（自分で書くときは `practice/chapter13/`） |
| 前提 | 第 4・5 章（値の範囲の検査、2 軸の分類） |

### 用語とコードの対応

| 企業経営理論の言葉 | 意味 | コードの名前 |
| :--- | :--- | :--- |
| 欲求段階 | 低い段階から順に満たされる、5 つの欲求 | `Need`、`dominant_need` |
| 期待 | 努力すれば成果が出る、という見込み（0〜1） | `expectancy` |
| 道具性 | 成果が出れば、報酬などの結果につながる、という見込み（0〜1） | `Outcome.instrumentality` |
| 誘意性 | その結果が、本人にとってどれだけ魅力的か（-1〜1） | `Outcome.valence` |
| リーダーシップのスタイル | タスク志向・人間関係志向、教示的・説得的・参加的・委任的 | `LeadershipStyle` |
| 状況 | 状況の有利さ（フィードラー）と、部下の成熟度（SL 理論） | `Situation`、`Favorableness`、`Maturity` |

## 13.2 予想する

1. 開発部の B さんは、新しい資格の勉強をするか迷っています。勉強すれば合格できる見込み（期待）は 0.5 です。合格すると、昇給につながる見込みが 0.8 で、昇給の魅力は 1.0 です。また、転勤につながる見込みが 0.5 で、転勤の魅力は -0.4 です。期待理論で、動機づけの強さはいくつですか
2. 営業部の C さんの部下は、仕事への意欲はあるが、能力はまだ低い（成熟度 M2）状態です。SL 理論では、どのスタイルが効果的ですか。リーダーと部下の関係などからみて、状況の有利さが中程度なら、フィードラーの理論では、どちらの志向が効果的ですか
3. 目標達成のはたらきは高いが、集団を維持するはたらきは高くないリーダーは、PM 理論のどの型ですか
4. **図を描く**: リーダー・状況・スタイルのクラス図を描いてください。リーダーは、状況からスタイルを選ぶ「方針」を持ちます。方針の型を、どう書きますか

クラス図の枠の例です。

<!-- diagram: manual -->
```plantuml
@startuml
hide empty members
class "Leader「リーダー」" as Leader {
  + name: str
  + policy: ?
  + style_for(situation: Situation): LeadershipStyle
}
class "Situation「リーダーの置かれた状況」" as Situation
@enduml
```

## 13.3 モチベーションとリーダーシップの考え方

### 科学的管理法と人間関係論

テイラーの **科学的管理法** は、作業を測って標準の作業量を決め、達成に応じて賃金を払う、という管理の方法です。メイヨーらの **ホーソン実験** は、作業の条件よりも、職場の人間関係や、非公式の集団の規範が生産性に影響することを示し、**人間関係論** を生みました。人を「お金で動く存在」とみるか、「人間関係や欲求で動く存在」とみるかの違いが、その後のモチベーションの理論につながります。

### 内容理論: 何が人を動かすか

| 理論 | 考え方 |
| :--- | :--- |
| マズローの欲求段階説 | 生理的・安全・社会的・承認・自己実現の 5 段階。低い段階が満たされると、次の段階の欲求が行動を動かす |
| アルダファーの ERG 理論 | 生存・関係・成長の 3 つ。複数の欲求が同時に動くこともある |
| マグレガーの X 理論・Y 理論 | 人は仕事が嫌いで命令が要る（X）か、条件しだいで自ら責任を求める（Y）か |
| ハーズバーグの動機づけ・衛生理論 | 達成や承認は満足を生む（動機づけ要因）。給与や作業の条件は、悪いと不満を生むが、よくしても満足は生まない（衛生要因） |
| アージリスの未成熟・成熟理論 | 人は成熟に向かうが、細かく管理する組織は、それを妨げる |
| デシの内発的動機づけ | 仕事そのものの面白さによる動機づけ。外からの報酬で弱まることがある |

この章では、欲求段階説だけを実装します。5 つの欲求は **順序のある** 列挙型にし、「低い段階から見て、最初に満たされていない欲求」が行動を動かす、とします。

### 過程理論: どのように動機づけられるか

ヴルームの **期待理論** は、動機づけの強さを、次の式で表します。

**動機づけの強さ = 期待 × Σ（道具性 × 誘意性）**

努力すれば成果が出るか（期待）、成果が出れば結果（昇給・転勤など）につながるか（道具性）、その結果が魅力的か（誘意性）の 3 つの **積** です。積なので、どれかが 0 なら、動機づけは生まれません。誘意性はマイナス（避けたい結果）にもなります。結果ごとの「道具性 × 誘意性」を合計し、最後に期待を掛けます。

そのほかの過程理論には、達成したいという欲求の強い人の特徴を述べた **マクレランドの達成動機説**、明確で難しい目標が成果を高めるとする **ロックの目標設定理論** があります。仕事の性質（技能の多様性・自律性・フィードバックなど）が動機づけを左右するとする **職務特性モデル** もあります。

### リーダーシップの理論

**行動類型論** は、リーダーの行動を、2 つの軸で分けます。

- 三隅二不二の **PM 理論** は、目標達成のはたらき（Performance）と、集団を維持するはたらき（Maintenance）の高低で、PM 型・Pm 型・pM 型・pm 型の 4 つに分けます。大文字が「高い」です。PM 型が最も効果的とされます
- ブレークとムートンの **マネジリアル・グリッド** は、業績への関心と人への関心を、それぞれ 9 段階で表します

**コンティンジェンシー理論** は、効果的なスタイルは状況しだいだ、とします。

| 理論 | 状況の見方 | 効果的なスタイル |
| :--- | :--- | :--- |
| フィードラーの理論 | 状況の有利さ（リーダーと部下の関係・仕事の構造化の程度・リーダーの権限） | 状況が有利か不利ならタスク志向、中程度なら人間関係志向 |
| ハーシーとブランチャードの SL 理論 | 部下の成熟度（M1〜M4） | 成熟度が上がるほど、教示的 → 説得的 → 参加的 → 委任的 |
| ハウスのパス＝ゴール理論 | 部下の特性と、仕事の環境 | 部下が目標に至る道筋を示すスタイルを、状況から選ぶ |

この章では、フィードラーの理論と SL 理論を実装します。どちらも「状況を受け取り、スタイルを返す」関数になります。同じ形の関数なので、リーダーが **どちらの理論に従うか** を、差し替えられます。

## 13.4 モチベーション

### Red: 欲求段階と期待理論のテストを書く

`practice/chapter13/` を作り、`practice/chapter13/test_motivation.py` に次の内容を書きます。

<!-- replay: set practice/chapter13/test_motivation.py -->
```python
import dataclasses

import pytest

from practice.chapter13.motivation import (
    Need,
    Outcome,
    dominant_need,
    expectancy_motivation,
)


def test_満たされていない最も低い欲求が行動を動かす() -> None:
    assert dominant_need(set()) is Need.PHYSIOLOGICAL
    satisfied = {Need.PHYSIOLOGICAL, Need.SAFETY}
    assert dominant_need(satisfied) is Need.SOCIAL


def test_低い欲求が満たされていなければ高い欲求が満たされていても低い欲求() -> None:
    assert dominant_need({Need.PHYSIOLOGICAL, Need.SOCIAL}) is Need.SAFETY


def test_すべて満たされていれば動かす欲求はない() -> None:
    assert dominant_need(set(Need)) is None


def test_動機づけの強さは期待と道具性と誘意性の積の合計() -> None:
    outcomes = [Outcome("昇給", 0.5, 1.0), Outcome("残業が増える", 0.5, -0.5)]
    assert expectancy_motivation(0.8, outcomes) == pytest.approx(0.2)


def test_期待が0なら動機づけは生まれない() -> None:
    assert expectancy_motivation(0.0, [Outcome("昇給", 1.0, 1.0)]) == 0


def test_期待は0以上1以下() -> None:
    assert expectancy_motivation(1.0, [Outcome("昇給", 1.0, 1.0)]) == 1
    with pytest.raises(ValueError, match="期待は 0 以上 1 以下"):
        expectancy_motivation(1.1, [])
    with pytest.raises(ValueError, match="期待は 0 以上 1 以下"):
        expectancy_motivation(-0.1, [])


def test_道具性は0以上1以下で誘意性はマイナス1以上1以下() -> None:
    Outcome("境界", 0.0, -1.0)
    with pytest.raises(ValueError, match="道具性は 0 以上 1 以下"):
        Outcome("昇給", 1.5, 1.0)
    with pytest.raises(ValueError, match="道具性は 0 以上 1 以下"):
        Outcome("昇給", -0.5, 1.0)
    with pytest.raises(ValueError, match="誘意性は -1 以上 1 以下"):
        Outcome("昇給", 1.0, 1.5)
    with pytest.raises(ValueError, match="誘意性は -1 以上 1 以下"):
        Outcome("昇給", 1.0, -1.5)


def test_成果は作った後で変えられない() -> None:
    outcome = Outcome("昇給", 0.5, 1.0)
    with pytest.raises(dataclasses.FrozenInstanceError):
        outcome.valence = 0.0  # type: ignore[misc]
```

- 2 つ目のテストは、社会的欲求が満たされていても、安全の欲求が満たされていなければ、安全の欲求が行動を動かすことを確かめます。段階を飛ばしません
- 期待理論のテストの値は、0.8 × (0.5 × 1.0 + 0.5 × (-0.5)) = 0.2 です。小数の計算なので `pytest.approx` で比べます

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter13.motivation'
```

### Green: 順序のある列挙型と、積の合計

`practice/chapter13/motivation.py` を作ります。

<!-- replay: set practice/chapter13/motivation.py -->
```python
from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum


class Need(Enum):
    """欲求の段階"""

    PHYSIOLOGICAL = "生理的欲求"
    SAFETY = "安全の欲求"
    SOCIAL = "社会的欲求"
    ESTEEM = "承認の欲求"
    SELF_ACTUALIZATION = "自己実現の欲求"


def dominant_need(satisfied: set[Need]) -> Need | None:
    """低い段階から見て、最初に満たされていない欲求。すべて満たされていれば None。"""
    for need in Need:
        if need not in satisfied:
            return need
    return None


@dataclass(frozen=True)
class Outcome:
    """成果"""

    name: str
    instrumentality: float
    valence: float

    def __post_init__(self) -> None:
        if not 0 <= self.instrumentality <= 1:
            raise ValueError("道具性は 0 以上 1 以下でなければならない")
        if not -1 <= self.valence <= 1:
            raise ValueError("誘意性は -1 以上 1 以下でなければならない")


def expectancy_motivation(expectancy: float, outcomes: Sequence[Outcome]) -> float:
    """動機づけの強さ = 期待 × Σ（道具性 × 誘意性）"""
    if not 0 <= expectancy <= 1:
        raise ValueError("期待は 0 以上 1 以下でなければならない")
    return expectancy * sum(o.instrumentality * o.valence for o in outcomes)
```

<!-- replay: run -->
```text
8 passed
```

- `Need` は、定義の順が欲求の段階の順です。`for need in Need` は、生理的欲求から順に取り出します。順序は、定義の並び **だけ** で決まります
- `dominant_need` は、満たされた欲求の集合（`set`）を受け取ります。順に見て、集合にない最初の欲求を返します
- `Outcome` は、結果ごとの道具性と誘意性の組です。範囲は、作るときに `__post_init__` で検査します（第 4 章と同じ）
- `expectancy_motivation` は、式をそのまま書いた関数です。`sum(…)` で「道具性 × 誘意性」を合計し、期待を掛けます

## 13.5 リーダーシップ

### Red: 状況からスタイルを選ぶテストを書く

`practice/chapter13/test_leadership.py` に次の内容を書きます。

<!-- replay: set practice/chapter13/test_leadership.py -->
```python
import dataclasses

import pytest

from practice.chapter13.leadership import (
    Favorableness,
    Leader,
    LeadershipStyle,
    Maturity,
    PmType,
    Situation,
    fiedler_style,
    pm_type,
    situational_style,
)


def test_状況が有利か不利ならタスク志向が効果的() -> None:
    for favorableness in [Favorableness.HIGH, Favorableness.LOW]:
        situation = Situation(favorableness, Maturity.M1)
        assert fiedler_style(situation) is LeadershipStyle.TASK


def test_状況が中程度なら人間関係志向が効果的() -> None:
    situation = Situation(Favorableness.MODERATE, Maturity.M1)
    assert fiedler_style(situation) is LeadershipStyle.RELATIONSHIP


def test_部下の成熟度が上がるほど教示から委任へ移る() -> None:
    styles = [
        situational_style(Situation(Favorableness.MODERATE, maturity))
        for maturity in Maturity
    ]
    assert styles == [
        LeadershipStyle.TELLING,
        LeadershipStyle.SELLING,
        LeadershipStyle.PARTICIPATING,
        LeadershipStyle.DELEGATING,
    ]


def test_リーダーの方針を差し替えると選ぶスタイルが変わる() -> None:
    situation = Situation(Favorableness.HIGH, Maturity.M4)
    leader = Leader("開発部長", fiedler_style)
    assert leader.style_for(situation) is LeadershipStyle.TASK
    leader.policy = situational_style
    assert leader.style_for(situation) is LeadershipStyle.DELEGATING


def test_目標達成と集団維持の両方が高ければPM型() -> None:
    assert pm_type(performance_high=True, maintenance_high=True) is PmType.PM


def test_目標達成だけが高ければPm型() -> None:
    assert pm_type(performance_high=True, maintenance_high=False) is PmType.P


def test_集団維持だけが高ければpM型() -> None:
    assert pm_type(performance_high=False, maintenance_high=True) is PmType.M


def test_どちらも高くなければpm型() -> None:
    assert pm_type(performance_high=False, maintenance_high=False) is PmType.NONE


def test_状況は作った後で変えられない() -> None:
    situation = Situation(Favorableness.HIGH, Maturity.M1)
    with pytest.raises(dataclasses.FrozenInstanceError):
        situation.maturity = Maturity.M2  # type: ignore[misc]
```

- 4 つ目のテストが、この章の中心です。同じ状況（有利で、部下の成熟度は M4）でも、フィードラーの方針ならタスク志向、SL 理論の方針なら委任的です。`leader.policy = situational_style` で、方針の **関数そのもの** を差し替えます
- `fiedler_style` に括弧を付けていないことに注意してください。`fiedler_style(…)` は関数を呼んだ結果（スタイル）ですが、`fiedler_style` は関数そのもの（値）です

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter13.leadership'
```

### Green: 方針を関数の属性にする

`practice/chapter13/leadership.py` を作ります。

<!-- replay: set practice/chapter13/leadership.py -->
```python
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum


class Favorableness(Enum):
    """状況の有利さ"""

    HIGH = "有利"
    MODERATE = "中程度"
    LOW = "不利"


class Maturity(Enum):
    """部下の成熟度"""

    M1 = "低い"
    M2 = "やや低い"
    M3 = "やや高い"
    M4 = "高い"


@dataclass(frozen=True)
class Situation:
    """リーダーの置かれた状況"""

    favorableness: Favorableness
    maturity: Maturity


class LeadershipStyle(Enum):
    """リーダーシップのスタイル"""

    TASK = "タスク志向"
    RELATIONSHIP = "人間関係志向"
    TELLING = "教示的"
    SELLING = "説得的"
    PARTICIPATING = "参加的"
    DELEGATING = "委任的"


def fiedler_style(situation: Situation) -> LeadershipStyle:
    """フィードラー: 状況が有利か不利ならタスク志向、中程度なら人間関係志向。"""
    if situation.favorableness is Favorableness.MODERATE:
        return LeadershipStyle.RELATIONSHIP
    return LeadershipStyle.TASK


SL_STYLES = {
    Maturity.M1: LeadershipStyle.TELLING,
    Maturity.M2: LeadershipStyle.SELLING,
    Maturity.M3: LeadershipStyle.PARTICIPATING,
    Maturity.M4: LeadershipStyle.DELEGATING,
}


def situational_style(situation: Situation) -> LeadershipStyle:
    """SL 理論: 部下の成熟度に合わせて、スタイルを選ぶ。"""
    return SL_STYLES[situation.maturity]


@dataclass
class Leader:
    """リーダー"""

    name: str
    policy: Callable[[Situation], LeadershipStyle]

    def style_for(self, situation: Situation) -> LeadershipStyle:
        return self.policy(situation)


class PmType(Enum):
    """PM 理論の類型"""

    PM = "PM 型"
    P = "Pm 型"
    M = "pM 型"
    NONE = "pm 型"


def pm_type(performance_high: bool, maintenance_high: bool) -> PmType:
    """目標達成（P）と集団維持（M）の働きの高さで、類型を決める。"""
    match (performance_high, maintenance_high):
        case (True, True):
            return PmType.PM
        case (True, False):
            return PmType.P
        case (False, True):
            return PmType.M
        case _:
            return PmType.NONE
```

<!-- replay: run -->
```text
17 passed
```

- `Situation` は、2 つの理論が見る状況を 1 つにまとめた値です。フィードラーは `favorableness` だけを、SL 理論は `maturity` だけを見ます。どちらの方針も、同じ `Situation` を受け取れるようにするためです
- `fiedler_style` と `situational_style` は、どちらも「`Situation` を受け取り、`LeadershipStyle` を返す」関数です。この形を、型では `Callable[[Situation], LeadershipStyle]` と書きます。角括弧の中の `[Situation]` が引数の並び、最後が戻り値です
- `Leader.policy` が、その型の属性です。`style_for` は、方針を呼ぶだけです。`Leader` は、どの理論に従うかを知りません。新しい理論（たとえばパス＝ゴール理論）を足すときは、同じ形の関数を 1 つ書けば、`Leader` を変えずに使えます。これが **ストラテジー** です
- `SL_STYLES` は、成熟度 → スタイルの表です。成熟度の順と、スタイルの順が、表の 1 か所で対応します
- `pm_type` の `match (performance_high, maintenance_high):` は、2 つの値の組を、`case` の形と順に照らします。`case _:` は、どの形にも合わなかったときです。第 5 章の 2 軸の分類を、`if` ではなく `match` で書いた形です

### Refactor: 完成した実装

完成形 `lib/chapter13/` と見比べてください。章全体のテストは、次のとおりです。

```bash
uv run pytest test/chapter13
```

```text
17 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter13/answer.py` に保存して、`uv run python -m practice.chapter13.answer` で実行します。

```python
from lib.chapter13.leadership import (
    Favorableness,
    Leader,
    Maturity,
    Situation,
    fiedler_style,
    pm_type,
    situational_style,
)
from lib.chapter13.motivation import Outcome, expectancy_motivation

outcomes = [Outcome("昇給", 0.8, 1.0), Outcome("転勤", 0.5, -0.4)]
print(round(expectancy_motivation(0.5, outcomes), 2))
situation = Situation(Favorableness.MODERATE, Maturity.M2)
print(Leader("C", situational_style).style_for(situation).value)
print(Leader("C", fiedler_style).style_for(situation).value)
print(pm_type(performance_high=True, maintenance_high=False).value)
```

```text
0.3
説得的
人間関係志向
Pm 型
```

- 1 つ目の問い: 0.5 × (0.8 × 1.0 + 0.5 × (-0.4)) = 0.5 × 0.6 = 0.3 です。転勤という避けたい結果が、動機づけを下げています
- 2 つ目の問い: 意欲はあるが能力の低い M2 には、説得的（指示もするが、理由を説明し、意見も聞く）が効果的です。フィードラーの理論では、中程度の状況なので、人間関係志向です。同じ状況でも、方針によって選ぶスタイルが違います
- 3 つ目の問い: 目標達成（P）だけが高いので、Pm 型です

クラス図は、実装から **生成した** ものです。手で描いた図と見比べてください。

<!-- diagram: ch13-leadership -->
```plantuml
@startuml
title リーダーシップの状況モデル（第 13 章）
hide empty members
class "Leader「リーダー」" as Leader {
  + name: str
  + policy: Callable[[Situation], LeadershipStyle]
  + style_for(situation: Situation): LeadershipStyle
}
class "Situation「リーダーの置かれた状況」" as Situation {
}
enum "LeadershipStyle「リーダーシップのスタイル」" as LeadershipStyle {
  TASK「タスク志向」
  RELATIONSHIP「人間関係志向」
  TELLING「教示的」
  SELLING「説得的」
  PARTICIPATING「参加的」
  DELEGATING「委任的」
}
enum "Favorableness「状況の有利さ」" as Favorableness {
  HIGH「有利」
  MODERATE「中程度」
  LOW「不利」
}
enum "Maturity「部下の成熟度」" as Maturity {
  M1「低い」
  M2「やや低い」
  M3「やや高い」
  M4「高い」
}
Situation --> "1" Favorableness : favorableness
Situation --> "1" Maturity : maturity
@enduml
```

- **方針の型**: `policy: Callable[[Situation], LeadershipStyle]` は、属性として描かれます。関数は、図のクラスではないからです。方針を差し替えても、クラス図は変わりません
- **状況の値**: `Situation` は、2 つの列挙型を指す値です。`fiedler_style` や `situational_style` は、クラスに属さない関数なので、クラス図には出ません

## 13.6 規則で言うと

1. **選び方が何通りもあるなら、選び方を関数にし、使う側に値として持たせる（ストラテジー）。** 使う側は、選び方の中身を知らない
2. **差し替える関数は、同じ形（引数と戻り値の型）にそろえる。** 必要な情報を 1 つの値（`Situation`）にまとめて渡す
3. **段階の順は、列挙型の定義の順で表す。** 順を別の数や表に書かない

| 混同しやすい点 | モデルの違い |
| :--- | :--- |
| 内容理論と過程理論 | 何が人を動かすか（欲求の中身）と、どのように動機づけられるか（決まる仕組み） |
| 動機づけ要因と衛生要因 | 満たすと満足を生むか、欠けると不満を生むだけか |
| 期待と道具性 | 努力 → 成果の見込みか、成果 → 結果の見込みか |
| フィードラーと SL 理論 | 状況の有利さを見るか、部下の成熟度を見るか。`Situation` のどちらの属性を見るかの違い |

**このモデルが成り立たない場面**: 期待理論の 3 つの値は、本人の主観の見込みで、外から測るのは難しい値です。この章の数は、式の形を確かめるための例です。また、フィードラーの理論では、リーダーのスタイルは本人の特性で、変えにくいとされます。この章のように方針を差し替えられる、というのは、「状況に合うリーダーを選ぶ・配置する」と読み替えてください。

## 13.7 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、期待理論の式と、`expectancy_motivation` を書いてください |
| 生成 | 「部下の成熟度が M3 以上なら人間関係志向、そうでなければタスク志向」を選ぶ方針 `simple_style(situation: Situation) -> LeadershipStyle` を、テストから書いてください。`Leader` に渡して使えることも確かめます |
| 交互 | 第 12 章の `StateMachine` に渡す遷移の表と、この章の `Leader` に渡す方針の関数は、どちらも「仕組みに渡して差し替えるもの」です。違いは何ですか |
| 図 | 期待理論の `Outcome` と、それを使う `expectancy_motivation` の関係を、クラス図とメモで描いてください |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 動機づけの強さ = 期待 × Σ（道具性 × 誘意性）。範囲の検査も書けたかを確かめてください。

    **生成**: 成熟度を、定義の順の位置で比べます。

    ```python
    def simple_style(situation: Situation) -> LeadershipStyle:
        order = list(Maturity)
        if order.index(situation.maturity) >= order.index(Maturity.M3):
            return LeadershipStyle.RELATIONSHIP
        return LeadershipStyle.TASK


    def test_成熟度がM3以上なら人間関係志向() -> None:
        leader = Leader("営業部長", simple_style)
        assert leader.style_for(Situation(Favorableness.LOW, Maturity.M3)) is LeadershipStyle.RELATIONSHIP
        assert leader.style_for(Situation(Favorableness.LOW, Maturity.M2)) is LeadershipStyle.TASK
    ```

    `Leader` を変えずに、新しい方針を使えました。

    **交互**: 遷移の表は **データ**（状態と出来事の対応）で、`StateMachine` が表を引いて動きます。方針は **関数**（計算の手順）で、`Leader` が呼び出して動きます。表で書ける規則は表に、条件の計算が要る規則は関数にします。SL 理論のように表で書ける方針も、関数で包めば、ほかの方針と同じ形で差し替えられます。

    **図**: `Outcome` はクラス、`expectancy_motivation` はクラスに属さない関数なので、メモで添えます。

    <!-- diagram: manual -->
    ```plantuml
    @startuml
    hide empty members
    class "Outcome「成果」" as Outcome {
      + name: str
      + instrumentality: float
      + valence: float
    }
    note right of Outcome
      expectancy_motivation(expectancy, outcomes)
      = expectancy × Σ（instrumentality × valence）
    end note
    @enduml
    ```

## 13.8 振り返り

- 予想のクラス図で、方針を `FiedlerLeader` や `SlLeader` のような、リーダーの種類のクラスにしませんでしたか。理論が増えるたびに、クラスが増えます
- 期待理論の計算で、誘意性のマイナスを足し忘れませんでしたか

## 13.9 まとめ

- 欲求段階を順序のある列挙型にし、期待理論を積の合計の関数にした
- リーダーシップの 2 つの理論を、同じ形（`Callable[[Situation], LeadershipStyle]`）の関数にし、リーダーの方針として差し替えた（ストラテジー）
- PM 理論の 2 軸の分類を、`match` 文で書いた

次の第 14 章では、社員の職位と職能資格を、**いつからいつまで** という有効期間を持つ履歴で表し、賞与と退職金を計算します。

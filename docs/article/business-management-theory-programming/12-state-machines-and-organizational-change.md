---
type: Article
title: "第 12 章: 状態機械と遷移表（組織のライフサイクルと組織変革、SECI モデル）"
description: "どの遷移の表でも動かせる状態機械のクラスを、型引数を持つクラスとして作る。組織のライフサイクルと組織変革を遷移の表にし、状態機械図を生成する。SECI モデルを、知識の組から様式を決める表にする。"
tags: [article,business-management-theory-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-05T00:00:00Z }
---

# 第 12 章: 状態機械と遷移表（組織のライフサイクルと組織変革、SECI モデル）

## 12.1 この章の地図

第 11 章では、ある時点の組織の形（組織図）を木にしました。この章では、組織が **時間とともに移り変わる** 様子を扱います。

第 5 章では、PPM のセルの移り変わりを、遷移の表（`dict`）と関数 `transition` で表しました。この章では、その形を一般にして、**どの遷移の表でも動かせる状態機械のクラス** を作ります。今の状態と、たどった状態の履歴を持ち、起こらない出来事を止めます。このクラス 1 つで、組織のライフサイクルと組織変革の 2 つを動かします。

あわせて、知識の変換を表す **SECI モデル** を、「元の知識と先の知識の組」から様式を決める表にします。

| 項目 | 内容 |
| :--- | :--- |
| 企業経営理論の題材 | 組織のライフサイクルと成長の危機、官僚制の逆機能、コンティンジェンシー理論（機械的組織と有機的組織、分化と統合）、組織変革（解凍・変化・再凍結）、SECI モデル、シングルループ学習とダブルループ学習 |
| 新しく使う Python | 型引数を持つクラス（`class StateMachine[S: Enum, E: Enum]`）、`dict.get` の既定値、`next` |
| 新しく使うモデリング | 状態と履歴を持つ状態機械、同じ仕組みで複数の遷移の表を動かす、組から値を決める表 |
| 完成形 | `StateMachine`、`LifecycleStage`・`GrowthCrisis`・`LIFECYCLE_TRANSITIONS`、`ChangePhase`・`ChangeEvent`・`CHANGE_TRANSITIONS`、`Knowledge`・`SeciMode`・`SECI_CONVERSIONS`・`seci_mode`・`next_mode`。そのテスト |
| ファイル | 実装: `lib/chapter12/state_machine.py`・`lib/chapter12/change.py`・`lib/chapter12/seci.py`／テスト: `test/chapter12/`（自分で書くときは `practice/chapter12/`） |
| 前提 | 第 5 章（遷移の表と状態機械図） |

### 用語とコードの対応

| 企業経営理論の言葉 | 意味 | コードの名前 |
| :--- | :--- | :--- |
| 組織のライフサイクル | 組織が起業から成熟まで段階を追って移る、という見方 | `LifecycleStage`、`LIFECYCLE_TRANSITIONS` |
| 成長の危機 | 次の段階に移るきっかけになる、組織の行き詰まり | `GrowthCrisis` |
| 組織変革の 3 段階 | 解凍・変化・再凍結 | `ChangePhase`、`CHANGE_TRANSITIONS` |
| 暗黙知・形式知 | 言葉にしにくい経験の知識と、言葉や数式で表せる知識 | `Knowledge` |
| SECI モデル | 暗黙知と形式知の変換の 4 つの様式 | `SeciMode`、`seci_mode`、`next_mode` |

## 12.2 予想する

1. 架空商事は、創業者が 1 人で決めていた時期を過ぎ、社員が増えて、創業者 1 人では方向を示しきれなくなりました。組織のライフサイクルのどの段階で、どの危機に当たりますか。危機を越えると、どの段階に移りますか
2. 組織変革で、新しいやり方を試している途中の組織が、「新しいやり方を定着させる」前に「次の変革の必要に気づく」ことは、この章のモデルで起こりえますか
3. ベテランの調理の技術を、若手が隣で見て覚えるのは、SECI モデルのどの様式ですか。その技術をレシピの文書にするのは、どの様式ですか
4. **図を描く**: 組織変革の 3 段階を、状態機械図に描いてください。再凍結のあとは、どうなりますか

状態機械図の枠の例です。

<!-- diagram: manual -->
```plantuml
@startuml
state "解凍" as A
state "?" as B
[*] --> A
A --> B : ?
@enduml
```

## 12.3 組織の移り変わりの考え方

### 組織のライフサイクル

組織は、成長とともに、いくつかの段階を移る、という見方があります。この記事では、クインとキャメロンの段階の名前と、それぞれの段階の終わりに来る **成長の危機** で説明します。

| 段階 | 様子 | 終わりに来る危機 |
| :--- | :--- | :--- |
| 起業者段階 | 創業者が製品を作り、売る。仕組みは少ない | リーダーシップの危機（創業者 1 人では方向を示しきれない） |
| 共同体段階 | 強いリーダーのもとで、目標を共有し、一体感がある | 権限委譲の危機（下の層が、自分で決める権限を求める） |
| 公式化段階 | 規則・手続き・管理の仕組みが整う | 官僚主義の危機（規則が多すぎて、動きが遅くなる） |
| 精巧化段階 | チームや部門をまたぐ協力で、官僚主義を乗り越える | （この記事では、ここで終わりとする） |

段階は、危機という **出来事** で、決まった順に移ります。第 5 章の PPM と同じく、遷移の表にできます。

公式化段階の危機に関わるのが、**官僚制の逆機能** です。規則は、公平で予測できる仕事のために作られますが、規則を守ること自体が目的になると、変化に対応できなくなります（マートン）。

### コンティンジェンシー理論

「どんな環境でも最善の組織」はなく、環境に合う組織がよい、という考え方が **コンティンジェンシー理論**（条件適応理論）です。

- バーンズとストーカーは、安定した環境には、規則と上下の関係が明確な **機械的組織** が、変化の速い環境には、規則が少なく横の連絡が多い **有機的組織** が合う、としました
- ローレンスとローシュは、環境が不確実なほど、部門ごとの考え方の違い（**分化**）が大きくなり、それをまとめる仕組み（**統合**）も強くなければならない、としました

この章では、コンティンジェンシー理論はモデルにしません。「環境の条件から組織の型を選ぶ」形は、第 13 章で、リーダーシップの型を状況から選ぶ形として実装します。

### 組織変革

レヴィンは、組織変革を 3 つの段階で表しました。

1. **解凍**: 今のやり方では立ち行かないことを、メンバーが受け入れる
2. **変化**（移行）: 新しいやり方を試し、学ぶ
3. **再凍結**: 新しいやり方を、制度や習慣として定着させる

この記事では、再凍結のあと、次の変革の必要に気づくと、ふたたび解凍に戻る、という輪にします。ライフサイクルは一方向、組織変革は輪、という違いが、遷移の表の違いになります。

### 組織学習と SECI モデル

アージリスは、決まった目標や前提のもとで、やり方の誤りを直す学習を **シングルループ学習**、目標や前提そのものを問い直す学習を **ダブルループ学習** としました。組織変革の解凍は、ダブルループ学習が始まる場面です。

野中郁次郎らの **SECI モデル** は、組織の知識が、**暗黙知** と **形式知** の変換をくり返して増える、とします。

| 様式 | 元の知識 | 先の知識 | 例 |
| :--- | :--- | :--- | :--- |
| 共同化（Socialization） | 暗黙知 | 暗黙知 | 隣で見て、同じ経験をして覚える |
| 表出化（Externalization） | 暗黙知 | 形式知 | 経験を、言葉や図にする |
| 連結化（Combination） | 形式知 | 形式知 | 文書を組み合わせて、新しい文書にする |
| 内面化（Internalization） | 形式知 | 暗黙知 | 文書の知識を、実践して身につける |

4 つの様式は、**元の知識と先の知識の組** で決まります。また、ある様式の先の知識から、次の様式が始まります。この 2 つを、表と関数にします。

## 12.4 状態機械のクラス

### Red: 状態機械のテストを書く

`practice/chapter12/` を作ります。遷移の表は、テストの前に置きます。`practice/chapter12/change.py` に、2 つの遷移の表を書きます。

<!-- replay: set practice/chapter12/change.py -->
```python
from enum import Enum


class LifecycleStage(Enum):
    """組織のライフサイクルの段階"""

    ENTREPRENEURIAL = "起業者段階"
    COLLECTIVITY = "共同体段階"
    FORMALIZATION = "公式化段階"
    ELABORATION = "精巧化段階"


class GrowthCrisis(Enum):
    """成長の危機"""

    NEED_FOR_LEADERSHIP = "リーダーシップの危機"
    NEED_FOR_DELEGATION = "権限委譲の危機"
    RED_TAPE = "官僚主義の危機"


LIFECYCLE_TRANSITIONS = {
    LifecycleStage.ENTREPRENEURIAL: {
        GrowthCrisis.NEED_FOR_LEADERSHIP: LifecycleStage.COLLECTIVITY
    },
    LifecycleStage.COLLECTIVITY: {
        GrowthCrisis.NEED_FOR_DELEGATION: LifecycleStage.FORMALIZATION
    },
    LifecycleStage.FORMALIZATION: {GrowthCrisis.RED_TAPE: LifecycleStage.ELABORATION},
}


class ChangePhase(Enum):
    """組織変革の段階"""

    UNFREEZING = "解凍"
    MOVING = "変化"
    REFREEZING = "再凍結"


class ChangeEvent(Enum):
    """組織変革の出来事"""

    TRY_NEW_WAYS = "新しいやり方を試す"
    EMBED_NEW_WAYS = "新しいやり方を定着させる"
    NEW_NEED = "次の変革の必要に気づく"


CHANGE_TRANSITIONS = {
    ChangePhase.UNFREEZING: {ChangeEvent.TRY_NEW_WAYS: ChangePhase.MOVING},
    ChangePhase.MOVING: {ChangeEvent.EMBED_NEW_WAYS: ChangePhase.REFREEZING},
    ChangePhase.REFREEZING: {ChangeEvent.NEW_NEED: ChangePhase.UNFREEZING},
}
```

- `LIFECYCLE_TRANSITIONS` は、第 5 章の `PPM_TRANSITIONS` と同じ形（状態 → 出来事 → 次の状態）です。精巧化段階の行はありません。そこから先の移り変わりがないからです
- `CHANGE_TRANSITIONS` は、再凍結から解凍に戻る行があり、輪になります

`practice/chapter12/test_state_machine.py` に次の内容を書きます。

<!-- replay: set practice/chapter12/test_state_machine.py -->
```python
import pytest

from practice.chapter12.change import (
    CHANGE_TRANSITIONS,
    LIFECYCLE_TRANSITIONS,
    ChangeEvent,
    ChangePhase,
    GrowthCrisis,
    LifecycleStage,
)
from practice.chapter12.state_machine import StateMachine


def test_出来事で状態が移り履歴に残る() -> None:
    machine = StateMachine(LIFECYCLE_TRANSITIONS, LifecycleStage.ENTREPRENEURIAL)
    next_stage = machine.fire(GrowthCrisis.NEED_FOR_LEADERSHIP)
    assert next_stage is LifecycleStage.COLLECTIVITY
    assert machine.state is LifecycleStage.COLLECTIVITY
    assert machine.history == [
        LifecycleStage.ENTREPRENEURIAL,
        LifecycleStage.COLLECTIVITY,
    ]


def test_起こらない出来事はエラーにし状態を変えない() -> None:
    machine = StateMachine(LIFECYCLE_TRANSITIONS, LifecycleStage.ENTREPRENEURIAL)
    with pytest.raises(ValueError, match="起業者段階 で 官僚主義の危機 は起こらない"):
        machine.fire(GrowthCrisis.RED_TAPE)
    assert machine.state is LifecycleStage.ENTREPRENEURIAL
    assert machine.history == [LifecycleStage.ENTREPRENEURIAL]


def test_起こりうる出来事かを確かめられる() -> None:
    machine = StateMachine(LIFECYCLE_TRANSITIONS, LifecycleStage.ENTREPRENEURIAL)
    assert machine.can_fire(GrowthCrisis.NEED_FOR_LEADERSHIP)
    assert not machine.can_fire(GrowthCrisis.RED_TAPE)


def test_3つの危機を越えると精巧化段階に着く() -> None:
    machine = StateMachine(LIFECYCLE_TRANSITIONS, LifecycleStage.ENTREPRENEURIAL)
    for crisis in GrowthCrisis:
        machine.fire(crisis)
    assert machine.state is LifecycleStage.ELABORATION
    assert not any(machine.can_fire(crisis) for crisis in GrowthCrisis)


def test_組織変革は解凍から再凍結まで順に進み次の変革で解凍に戻る() -> None:
    machine = StateMachine(CHANGE_TRANSITIONS, ChangePhase.UNFREEZING)
    machine.fire(ChangeEvent.TRY_NEW_WAYS)
    machine.fire(ChangeEvent.EMBED_NEW_WAYS)
    machine.fire(ChangeEvent.NEW_NEED)
    assert machine.history == [
        ChangePhase.UNFREEZING,
        ChangePhase.MOVING,
        ChangePhase.REFREEZING,
        ChangePhase.UNFREEZING,
    ]


def test_組織変革は変化を飛ばして再凍結できない() -> None:
    machine = StateMachine(CHANGE_TRANSITIONS, ChangePhase.UNFREEZING)
    assert not machine.can_fire(ChangeEvent.EMBED_NEW_WAYS)
```

- 2 つ目のテストは、起こらない出来事でエラーになったあと、状態と履歴が **変わっていない** ことも確かめます
- 4 つ目のテストの `for crisis in GrowthCrisis` は、危機を定義の順に起こします。ライフサイクルの危機は、この順でしか越えられません

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter12.state_machine'
```

### Green: 型引数を持つクラスにする

`practice/chapter12/state_machine.py` を作ります。

<!-- replay: set practice/chapter12/state_machine.py -->
```python
from collections.abc import Mapping
from enum import Enum


class StateMachine[S: Enum, E: Enum]:
    """状態機械"""

    def __init__(self, transitions: Mapping[S, Mapping[E, S]], initial: S) -> None:
        self._transitions = transitions
        self.state = initial
        self.history = [initial]

    def can_fire(self, event: E) -> bool:
        return event in self._transitions.get(self.state, {})

    def fire(self, event: E) -> S:
        if not self.can_fire(event):
            raise ValueError(f"{self.state.value} で {event.value} は起こらない")
        self.state = self._transitions[self.state][event]
        self.history.append(self.state)
        return self.state
```

<!-- replay: run -->
```text
6 passed
```

- `class StateMachine[S: Enum, E: Enum]` の `S` と `E` は、**型引数** です。状態の型と出来事の型を、使うときに決めます。`StateMachine(LIFECYCLE_TRANSITIONS, LifecycleStage.ENTREPRENEURIAL)` なら、`S` は `LifecycleStage`、`E` は `GrowthCrisis` です。`S: Enum` は、`S` が列挙型でなければならない、という制約です
- 型引数のおかげで、`fire` の戻り値の型が、ライフサイクルなら `LifecycleStage`、組織変革なら `ChangePhase` になります。型の検査（mypy）が、ライフサイクルの機械に組織変革の出来事を渡す誤りを見つけられます
- `can_fire` の `self._transitions.get(self.state, {})` は、今の状態の行がない（精巧化段階のような終わりの状態）とき、空の `dict` を使います。行がない状態では、どの出来事も起こりません
- `fire` は、先に `can_fire` で確かめ、起こらない出来事なら、状態を変える **前に** エラーにします。状態と履歴は、変わりません

第 5 章の `transition` 関数は、状態を受け取って次の状態を返すだけでした。`StateMachine` は、今の状態と履歴を **持ち続け** ます。組織が今どの段階にいて、どう移ってきたかを、1 つのオブジェクトで表せます。

## 12.5 SECI モデル

### Red: 知識の組から様式を決めるテストを書く

`practice/chapter12/test_seci.py` に次の内容を書きます。

<!-- replay: set practice/chapter12/test_seci.py -->
```python
from practice.chapter12.seci import Knowledge, SeciMode, next_mode, seci_mode


def test_暗黙知から暗黙知は共同化() -> None:
    assert seci_mode(Knowledge.TACIT, Knowledge.TACIT) is SeciMode.SOCIALIZATION


def test_暗黙知から形式知は表出化() -> None:
    assert seci_mode(Knowledge.TACIT, Knowledge.EXPLICIT) is SeciMode.EXTERNALIZATION


def test_形式知から形式知は連結化() -> None:
    assert seci_mode(Knowledge.EXPLICIT, Knowledge.EXPLICIT) is SeciMode.COMBINATION


def test_形式知から暗黙知は内面化() -> None:
    assert seci_mode(Knowledge.EXPLICIT, Knowledge.TACIT) is SeciMode.INTERNALIZATION


def test_次の段階は変換の先の知識から始まる() -> None:
    mode = SeciMode.SOCIALIZATION
    order = [mode]
    for _ in range(4):
        mode = next_mode(mode)
        order.append(mode)
    assert order == [
        SeciMode.SOCIALIZATION,
        SeciMode.EXTERNALIZATION,
        SeciMode.COMBINATION,
        SeciMode.INTERNALIZATION,
        SeciMode.SOCIALIZATION,
    ]
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter12.seci'
```

### Green: 様式を組の表にする

`practice/chapter12/seci.py` を作ります。

<!-- replay: set practice/chapter12/seci.py -->
```python
from enum import Enum


class Knowledge(Enum):
    """知識の種類"""

    TACIT = "暗黙知"
    EXPLICIT = "形式知"

    def opposite(self) -> "Knowledge":
        if self is Knowledge.TACIT:
            return Knowledge.EXPLICIT
        return Knowledge.TACIT


class SeciMode(Enum):
    """知識変換の様式"""

    SOCIALIZATION = "共同化"
    EXTERNALIZATION = "表出化"
    COMBINATION = "連結化"
    INTERNALIZATION = "内面化"


SECI_CONVERSIONS = {
    SeciMode.SOCIALIZATION: (Knowledge.TACIT, Knowledge.TACIT),
    SeciMode.EXTERNALIZATION: (Knowledge.TACIT, Knowledge.EXPLICIT),
    SeciMode.COMBINATION: (Knowledge.EXPLICIT, Knowledge.EXPLICIT),
    SeciMode.INTERNALIZATION: (Knowledge.EXPLICIT, Knowledge.TACIT),
}


def seci_mode(source: Knowledge, target: Knowledge) -> SeciMode:
    """変換の元と先の知識の組で、様式を決める。"""
    return next(m for m, pair in SECI_CONVERSIONS.items() if pair == (source, target))


def next_mode(mode: SeciMode) -> SeciMode:
    """次の様式は、今の変換の先の知識から始まり、今の元と違う知識に変える。"""
    source, target = SECI_CONVERSIONS[mode]
    return seci_mode(target, source.opposite())
```

<!-- replay: run -->
```text
11 passed
```

- `SECI_CONVERSIONS` は、様式 → （元の知識, 先の知識）の表です。12.3 の表を、そのまま `dict` にしました
- `seci_mode` は、表を逆に引きます。`next(…)` は、条件に合う最初の様式を返します。4 つの組はすべて違うので、どの組にもちょうど 1 つの様式があります
- `next_mode` は、「今の先の知識から始まり、今の元と **違う** 知識に変える」様式を返します。共同化（暗黙知 → 暗黙知）の次は、暗黙知から形式知への表出化です。次の様式を表に直接書かず、知識の組から求めるので、4 つの様式の順は、表の 1 か所だけで決まります

### Refactor: 完成した実装

完成形 `lib/chapter12/` と見比べてください。章全体のテストは、次のとおりです。

```bash
uv run pytest test/chapter12
```

```text
11 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter12/answer.py` に保存して、`uv run python -m practice.chapter12.answer` で実行します。

```python
from lib.chapter12.change import (
    CHANGE_TRANSITIONS,
    LIFECYCLE_TRANSITIONS,
    ChangeEvent,
    ChangePhase,
    GrowthCrisis,
    LifecycleStage,
)
from lib.chapter12.seci import Knowledge, seci_mode
from lib.chapter12.state_machine import StateMachine

life = StateMachine(LIFECYCLE_TRANSITIONS, LifecycleStage.ENTREPRENEURIAL)
print(life.fire(GrowthCrisis.NEED_FOR_LEADERSHIP).value)
change = StateMachine(CHANGE_TRANSITIONS, ChangePhase.UNFREEZING)
change.fire(ChangeEvent.TRY_NEW_WAYS)
print(change.state.value, change.can_fire(ChangeEvent.NEW_NEED))
print(seci_mode(Knowledge.TACIT, Knowledge.TACIT).value)
print(seci_mode(Knowledge.TACIT, Knowledge.EXPLICIT).value)
```

```text
共同体段階
変化 False
共同化
表出化
```

- 1 つ目の問い: 起業者段階の終わりの、リーダーシップの危機です。越えると、強いリーダーのもとで一体感のある共同体段階に移ります
- 2 つ目の問い: 起こりません。変化の段階から出る出来事は「新しいやり方を定着させる」だけです。定着させないまま次の変革に移ると、どのやり方も根づかない、という考え方を、表の行の有無で表しています
- 3 つ目の問い: 隣で見て覚えるのは、暗黙知から暗黙知への共同化です。レシピの文書にするのは、暗黙知から形式知への表出化です

状態機械図は、遷移の表から **生成した** ものです。手で描いた図と見比べてください。

<!-- diagram: ch12-change -->
```plantuml
@startuml
title 組織変革の 3 段階（第 12 章）
state "UNFREEZING「解凍」" as UNFREEZING
state "MOVING「変化」" as MOVING
state "REFREEZING「再凍結」" as REFREEZING
[*] --> UNFREEZING
UNFREEZING --> MOVING : 新しいやり方を試す
MOVING --> REFREEZING : 新しいやり方を定着させる
REFREEZING --> UNFREEZING : 次の変革の必要に気づく
@enduml
```

- 再凍結から解凍へ戻る線があり、輪になります。終わりの状態（`[*]` へ向かう線）はありません

組織のライフサイクルの状態機械図です。こちらは一方向で、精巧化段階から出る線はありません。

<!-- diagram: ch12-lifecycle -->
```plantuml
@startuml
title 組織のライフサイクル（第 12 章）
state "ENTREPRENEURIAL「起業者段階」" as ENTREPRENEURIAL
state "COLLECTIVITY「共同体段階」" as COLLECTIVITY
state "FORMALIZATION「公式化段階」" as FORMALIZATION
state "ELABORATION「精巧化段階」" as ELABORATION
[*] --> ENTREPRENEURIAL
ENTREPRENEURIAL --> COLLECTIVITY : リーダーシップの危機
COLLECTIVITY --> FORMALIZATION : 権限委譲の危機
FORMALIZATION --> ELABORATION : 官僚主義の危機
@enduml
```

2 つの図は、同じ `state_diagram` 関数で、違う遷移の表から生成しました。`StateMachine` のクラスと同じく、図の生成も、遷移の表の中身を知りません。

## 12.6 規則で言うと

1. **移り変わりの規則は、遷移の表（データ）にし、動かす仕組み（クラス）と分ける。** 表を差し替えれば、同じ仕組みで別の移り変わりを動かせる
2. **起こらない出来事は、状態を変える前に止める。** 途中まで変わった状態を残さない
3. **組で決まる値は、組をキーにした表にする。** 様式の順のように、表から導けるものは、別に書かない

| 混同しやすい点 | モデルの違い |
| :--- | :--- |
| ライフサイクルと組織変革 | ライフサイクルは一方向で終わりがある。組織変革は輪になる。遷移の表の行の違い |
| 表出化と連結化 | 表出化は暗黙知から形式知、連結化は形式知から形式知。元の知識が違う |
| シングルループとダブルループ | 前提を変えずにやり方を直すか、前提そのものを問い直すか |
| 機械的組織と有機的組織 | 規則と上下の関係が明確か、規則が少なく横の連絡が多いか。合う環境が違う |

**このモデルが成り立たない場面**: 実際の組織は、ライフサイクルの段階を飛ばしたり、戻ったりします。危機を越えられずに衰える組織もあります。この章のモデルは、理論の **典型の順** を表したもので、個々の組織の歴史を説明するものではありません。

## 12.7 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、`StateMachine` の `can_fire` と `fire` を書いてください |
| 生成 | `StateMachine` を継承し、最初の状態に戻すメソッド `reset() -> None` を足したクラス `ResettableMachine` を、テストから書いてください。履歴は、最初の状態だけにします |
| 交互 | 第 5 章の `transition` 関数と、この章の `StateMachine` のクラスは、どちらも遷移の表を使います。それぞれ、どんな場面に向きますか |
| 図 | SECI モデルの 4 つの様式の移り変わりを、状態機械図に描いてください |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: `get` の既定値の空の `dict`、エラーにしてから状態を変える順、履歴への追加があるかを確かめてください。

    **生成**: 最初の状態を、履歴の先頭から取り出します。継承するクラスにも、型引数を書きます。

    ```python
    class ResettableMachine[S: Enum, E: Enum](StateMachine[S, E]):
        def reset(self) -> None:
            self.state = self.history[0]
            self.history = [self.state]


    def test_最初の状態に戻す() -> None:
        machine = ResettableMachine(CHANGE_TRANSITIONS, ChangePhase.UNFREEZING)
        machine.fire(ChangeEvent.TRY_NEW_WAYS)
        machine.reset()
        assert machine.state is ChangePhase.UNFREEZING
        assert machine.history == [ChangePhase.UNFREEZING]
    ```

    **交互**: `transition` 関数は、状態を持たないので、「この状態でこの出来事が起きたら、どうなるか」を調べるのに向きます。`StateMachine` は、今の状態と履歴を持ち続けるので、1 つの組織の移り変わりを追うのに向きます。

    **図**: 様式を状態に、知識の変換を出来事にします。内面化から共同化に戻り、輪になります（知識が螺旋のように増える、という意味で、SECI の **スパイラル** と呼ばれます）。

    <!-- diagram: manual -->
    ```plantuml
    @startuml
    state "共同化" as S
    state "表出化" as E
    state "連結化" as C
    state "内面化" as I
    [*] --> S
    S --> E : 暗黙知を言葉にする
    E --> C : 形式知を組み合わせる
    C --> I : 形式知を実践する
    I --> S : 身についた知識を共有する
    @enduml
    ```

## 12.8 振り返り

- 予想の状態機械図で、再凍結のあとを終わりにしませんでしたか。この記事のモデルでは、次の変革で解凍に戻ります
- 第 5 章の遷移の表と、この章の遷移の表の形が同じことに気づきましたか

## 12.9 まとめ

- 型引数を持つ `StateMachine` のクラスを作り、ライフサイクルと組織変革の 2 つの遷移の表を、同じ仕組みで動かした
- 起こらない出来事は、状態を変える前に止め、状態と履歴を守った
- SECI モデルを、知識の組から様式を決める表と、次の様式を求める関数にした

次の第 13 章では、リーダーシップのスタイルを状況から選ぶ **方針** を、関数として差し替えられるようにします。

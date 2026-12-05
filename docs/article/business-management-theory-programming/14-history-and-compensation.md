---
type: Article
title: "第 14 章: 履歴と有効期間（雇用管理と報酬）"
description: "昇進と昇格を、職位と職能資格の 2 つの履歴として、有効期間つきで持つ。ある日の値を問い合わせ、賞与とポイント制の退職金を計算する。表では、有効期間の列と、ある日を含む行を選ぶ条件で履歴を扱う。第 3 部の到達チェックつき。"
tags: [article,business-management-theory-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-05T00:00:00Z }
---

# 第 14 章: 履歴と有効期間（雇用管理と報酬）

## 14.1 この章の地図

社員の職位は、一般から主任へ、主任から課長へと変わります。今の職位だけを持つと、「去年の 4 月 1 日の職位は何だったか」に答えられません。退職金のように、在籍した間のすべての等級から計算する値もあります。

この章では、値が **いつからいつまで** 有効だったかを持つ **履歴** を扱います。履歴の 1 行は、値と **有効期間** の組です。ドメインモデルでは、どの値の履歴にも使える型引数つきのクラスにし、データモデルでは、有効期間の 2 つの列を持つ表にします。

題材は、人的資源管理です。**昇進**（職位が上がる）と **昇格**（職能資格の等級が上がる）を、別の 2 つの履歴として持ちます。そして、評価から賞与を、等級の履歴から退職金を計算します。第 3 部（組織）の最後の章です。

| 項目 | 内容 |
| :--- | :--- |
| 企業経営理論の題材 | 雇用管理（採用・配置・昇進と昇格・退職）、人事評価と心理的誤差、昇給（定期昇給とベースアップ）、基本給の種類、賞与、退職金（ポイント制、確定給付と確定拠出）、能力開発（OJT と Off-JT） |
| 新しく使う Python | `datetime.date`、`dataclasses.replace`、`field(default_factory=…)`、`@classmethod`、値を組で持つ列挙型 |
| 新しく使うモデリング | 履歴と有効期間、ある日の値（`as_of`）、有効期間の列を持つ履歴の表 |
| 完成形 | `Period`・`Entry`・`History`・`Position`・`Grade`・`Employee`、`BasePay`・`Rating`・`bonus`・`months_between`・`GRADE_POINTS`・`point_retirement_allowance`・`RetirementPlan`、`HISTORY_SCHEMA`・`connect_history`・`load_history_sample`・`AS_OF`・`position_as_of`・`headcount_by_position`・`load_grades`。そのテスト |
| ファイル | 実装: `lib/chapter14/history.py`・`lib/chapter14/pay.py`・`lib/chapter14/history_table.py`／テスト: `test/chapter14/`（自分で書くときは `practice/chapter14/`）／データ: `data/position_history.csv`・`data/grade_history.csv` |
| 前提 | 第 11 章（組織単位と社員の表）、第 12 章（型引数を持つクラス） |

### 用語とコードの対応

| 企業経営理論の言葉 | 意味 | コードの名前 |
| :--- | :--- | :--- |
| 職位 | 組織の中の役職（一般・主任・課長・部長・社長） | `Position` |
| 職能資格の等級 | 仕事をこなす能力の段階 | `Grade` |
| 昇進・昇格 | 職位が上がること、職能資格の等級が上がること | `Employee.promote`、`Employee.upgrade` |
| 人事評価 | 社員の働きを、決まった基準で評価すること | `Rating` |
| 賞与 | 基本給とは別に、業績や評価に応じて払う給与 | `bonus` |
| ポイント制の退職金 | 在籍の年ごとに等級に応じたポイントを積み、累計に単価を掛ける退職金 | `GRADE_POINTS`、`point_retirement_allowance` |

## 14.2 予想する

1. 佐藤さんは、2020 年 4 月 1 日に、一般・1 等級で入社しました。2023 年 4 月 1 日に 2 等級になり、2024 年 4 月 1 日に主任になりました。2023 年 10 月 1 日の職位と等級は何ですか。2 つの変化は、それぞれ昇進と昇格のどちらですか
2. この記事の賞与は、基本給 × 支給月数 × 評価の係数とします。評価の係数は S が 1.2、A が 1.1、B が 1.0、C が 0.9、D が 0.8 です（この記事の例です）。基本給 300,000 円、支給月数 2.5 か月、評価 A の賞与はいくらですか
3. この記事のポイント表では、1 年に付くポイントは 1 等級が 10、2 等級が 20 です。1 等級を 5 年、2 等級を 3 年 6 か月務めて退職しました。1 ポイントの単価が 10,000 円なら、退職金はいくらですか。1 年に満たない期間は月割りにします
4. **図を描く**: 社員と、職位の履歴の表を、ER 図に描いてください。職位の履歴の表には、どんな列が要りますか。主キーは何にしますか

## 14.3 雇用管理と報酬の考え方

### 雇用管理

雇用管理は、人を **採用** し、仕事に **配置** し、**異動** させ、**退職** までを管理することです。景気の悪化などで人を減らす **雇用調整** には、残業を減らす・採用を止める・配置転換・出向・希望退職などの段階があります。

社員の格付けには、2 つの軸があります。

| 軸 | 意味 | 上がること |
| :--- | :--- | :--- |
| 職位 | 組織の中の役職。ポストの数に限りがある | **昇進** |
| 職能資格の等級 | 仕事をこなす能力の段階。ポストの数に関係なく上がれる | **昇格** |

職能資格制度では、能力が上がれば、課長のポストが空いていなくても、課長に相当する等級に昇格できます。昇進と昇格は、別々の時期に起こります。この章では、2 つを **別の履歴** として持ちます。1 つの履歴にまとめると、「等級だけが上がった日」と「職位だけが上がった日」を区別できません。

### 人事評価

人事評価の基準には、仕事の成果をみる **業績**、仕事に必要な力をみる **能力**、仕事への取り組みの姿勢をみる **情意** があります。評価する人の心の動きから生まれる誤り（**心理的誤差**）が知られています。

- **ハロー効果**: 目立つ 1 つの長所や短所に引きずられて、ほかの項目まで同じように評価する
- **寛大化傾向・厳格化傾向・中心化傾向**: 全体に甘く、厳しく、あるいは差をつけずに中ほどに評価する
- **論理的誤差・対比誤差・期末誤差**: 関係がありそうな項目を同じに、評価する人自身と比べて、評価の時期に近い出来事を大きく評価する

防ぐ施策には、評価の基準を明確にする、評価する人を訓練する、複数の人で評価する（多面評価）、などがあります。中心化傾向などは、評価の **分布** を数えると見つけられます（練習問題）。

### 報酬

昇給には、賃金表に沿って年齢や勤続で上がる **定期昇給** と、賃金表そのものを引き上げる **ベースアップ** があります。基本給は、何に応じて決めるかで分かれます。

| 基本給の種類 | 何に応じて決めるか |
| :--- | :--- |
| 年功給 | 年齢・勤続年数 |
| 職能給 | 職務遂行能力（職能資格の等級） |
| 職務給 | 職務の価値（仕事の難しさや責任） |
| 成果給 | 仕事の成果 |

**賞与** は、会社の業績や本人の評価に応じて払う給与です。この記事では、基本給 × 支給月数 × 評価の係数とします。係数の値は、この記事の例です。

### 退職金

**ポイント制の退職金** は、在籍した年ごとに、その年の等級（や職位）に応じたポイントを積み、退職するときに、ポイントの累計 × 1 ポイントの単価で計算します。退職する理由（自己都合・会社都合）で係数を掛けることもあります。最後の給与で決める方式と違い、在籍の間の **すべての** 等級が退職金に反映されます。だから、等級の履歴が要ります。

退職給付の制度には、もらえる額が先に決まり、運用の結果の不足を会社が負う **確定給付** と、払い込む額（掛金）が先に決まり、運用の結果を社員が負う **確定拠出** があります。社員が自社の株を少しずつ買う **従業員持株制度** もあります。

能力開発には、仕事をしながら教わる **OJT**、仕事を離れて研修で学ぶ **Off-JT**、本人が自ら学ぶ **自己啓発** があります。社員の将来の道筋を、配置と教育を組み合わせて計画することを、**キャリア開発**（CDP）といいます。この章では、能力開発はモデルにしません。

### 履歴と有効期間

履歴の 1 行は、値と、その値が有効だった期間です。この記事では、有効期間を **始まりの日を含み、終わりの日を含まない** 期間にします。2023 年 4 月 1 日から 2024 年 4 月 1 日までの行は、2024 年 3 月 31 日までを含み、4 月 1 日を含みません。次の行が 4 月 1 日から始まれば、2 つの行は、すき間も重なりもなくつながります。終わりの日がない行は、今も続いている行です。

## 14.4 履歴のドメインモデル

### Red: 有効期間と履歴のテストを書く

`practice/chapter14/` を作り、`practice/chapter14/test_history.py` に次の内容を書きます。

<!-- replay: set practice/chapter14/test_history.py -->
```python
from datetime import date

import pytest

from practice.chapter14.history import Employee, Grade, History, Period, Position


def test_有効期間は終わりの日を含まない() -> None:
    period = Period(date(2024, 4, 1), date(2025, 4, 1))
    assert period.contains(date(2024, 4, 1))
    assert period.contains(date(2025, 3, 31))
    assert not period.contains(date(2025, 4, 1))
    assert not period.contains(date(2024, 3, 31))


def test_終わりが始まりより前の有効期間は作れない() -> None:
    with pytest.raises(ValueError, match="終わりは始まりより後"):
        Period(date(2024, 4, 1), date(2024, 4, 1))


def test_履歴はある日の値を答える() -> None:
    history: History[Position] = History()
    history.change(Position.STAFF, date(2020, 4, 1))
    history.change(Position.CHIEF, date(2023, 4, 1))
    assert history.as_of(date(2019, 3, 31)) is None
    assert history.as_of(date(2023, 3, 31)) is Position.STAFF
    assert history.as_of(date(2023, 4, 1)) is Position.CHIEF


def test_変わった日にいまの行を閉じる() -> None:
    history: History[Position] = History()
    history.change(Position.STAFF, date(2020, 4, 1))
    history.change(Position.CHIEF, date(2023, 4, 1))
    first, second = history.entries
    assert first.period == Period(date(2020, 4, 1), date(2023, 4, 1))
    assert second.period == Period(date(2023, 4, 1))


def test_昇格しても昇進するとは限らない() -> None:
    employee = Employee.hire("佐藤", date(2020, 4, 1), Position.STAFF, Grade.G1)
    employee.upgrade(Grade.G2, date(2023, 4, 1))
    assert employee.grades.as_of(date(2023, 4, 1)) is Grade.G2
    assert employee.positions.as_of(date(2023, 4, 1)) is Position.STAFF
```

- 1 つ目のテストは、有効期間の両端の日を確かめます。終わりの日（2025 年 4 月 1 日）は含みません
- `History[Position]` は、職位の履歴です。`History` は、値の型を型引数で受け取ります（第 12 章の `StateMachine` と同じ）

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter14.history'
```

### Green: 履歴を型引数つきのクラスにする

`practice/chapter14/history.py` を作ります。

<!-- replay: set practice/chapter14/history.py -->
```python
from dataclasses import dataclass, field, replace
from datetime import date
from enum import Enum


@dataclass(frozen=True)
class Period:
    """有効期間"""

    start: date
    end: date | None = None

    def __post_init__(self) -> None:
        if self.end is not None and self.end <= self.start:
            raise ValueError("終わりは始まりより後でなければならない")

    def contains(self, day: date) -> bool:
        """始まりの日を含み、終わりの日を含まない。終わりがなければ続いている。"""
        return self.start <= day and (self.end is None or day < self.end)


@dataclass(frozen=True)
class Entry[T]:
    """履歴の行"""

    value: T
    period: Period


class History[T]:
    """履歴"""

    def __init__(self) -> None:
        self._entries: list[Entry[T]] = []

    @property
    def entries(self) -> tuple[Entry[T], ...]:
        return tuple(self._entries)

    def change(self, value: T, day: date) -> None:
        """day から value に変わる。いまの行は day で閉じる。"""
        if self._entries:
            last = self._entries[-1]
            if day <= last.period.start:
                raise ValueError("履歴は日付の順に足さなければならない")
            self._entries[-1] = replace(last, period=Period(last.period.start, day))
        self._entries.append(Entry(value, Period(day)))

    def as_of(self, day: date) -> T | None:
        """ある日の値。その日に行がなければ None。"""
        for entry in self._entries:
            if entry.period.contains(day):
                return entry.value
        return None


class Position(Enum):
    """職位"""

    STAFF = "一般"
    CHIEF = "主任"
    MANAGER = "課長"
    GENERAL_MANAGER = "部長"
    PRESIDENT = "社長"


class Grade(Enum):
    """職能資格の等級"""

    G1 = "1 等級"
    G2 = "2 等級"
    G3 = "3 等級"
    G4 = "4 等級"


@dataclass
class Employee:
    """社員"""

    name: str
    positions: History[Position] = field(default_factory=History)
    grades: History[Grade] = field(default_factory=History)

    @classmethod
    def hire(cls, name: str, day: date, position: Position, grade: Grade) -> "Employee":
        """入社: 職位と職能資格の等級の、最初の行を作る。"""
        employee = cls(name)
        employee.positions.change(position, day)
        employee.grades.change(grade, day)
        return employee

    def promote(self, position: Position, day: date) -> None:
        """昇進: 職位が上がる。職能資格の等級は変えない。"""
        self.positions.change(position, day)

    def upgrade(self, grade: Grade, day: date) -> None:
        """昇格: 職能資格の等級が上がる。職位は変えない。"""
        self.grades.change(grade, day)
```

<!-- replay: run -->
```text
5 passed
```

- `Period` の `end: date | None = None` は、終わりのない（今も続いている）期間です。`contains` は、14.3 の「始まりを含み、終わりを含まない」をそのまま書いた式です
- `Entry[T]` は、値と有効期間の組です。`frozen=True` なので、行は作った後で変えられません
- `History.change` は、今の最後の行を、終わりの日を入れた **新しい行に置き換えて** から、新しい行を足します。`replace(last, period=…)` は、`last` の `period` だけを変えた、新しい `Entry` を作ります。行を書き換えずに、置き換えます
- `change` は、日付の順でない行を、足す前に止めます。履歴の行は、いつも日付の順に並び、つながっています
- `Employee` は、職位と等級の 2 つの履歴を持ちます。`field(default_factory=History)` は、社員を作るたびに **新しい** 空の履歴を作る書き方です（既定の値に `History()` と書くと、すべての社員が 1 つの履歴を共有してしまいます）
- `@classmethod` の `hire` は、クラスから呼ぶメソッドです。`Employee.hire(…)` で、2 つの履歴の最初の行を入れた社員を作ります。`promote`（昇進）と `upgrade`（昇格）は、それぞれ片方の履歴だけを変えます

## 14.5 ポイント制の退職金

### Red: 退職金のテストを書く

退職金は、今の等級ではなく、等級の履歴のすべての行から計算します。`practice/chapter14/test_pay.py` に次の内容を書きます。

<!-- replay: set practice/chapter14/test_pay.py -->
```python
from datetime import date

from practice.chapter14.history import Grade, History
from practice.chapter14.pay import point_retirement_allowance


def test_ポイント制の退職金は等級ごとのポイントの累計に単価を掛ける() -> None:
    grades: History[Grade] = History()
    grades.change(Grade.G1, date(2010, 4, 1))
    grades.change(Grade.G2, date(2015, 4, 1))
    # G1 を 5 年（10 × 5 = 50）、G2 を 3 年（20 × 3 = 60）で 110 ポイント
    assert point_retirement_allowance(grades, date(2018, 4, 1), 10_000) == 1_100_000


def test_1年に満たない期間は月割りでポイントを数える() -> None:
    grades: History[Grade] = History()
    grades.change(Grade.G3, date(2020, 4, 1))
    # G3 は 1 年に 30 ポイント。6 か月なら 15 ポイント
    assert point_retirement_allowance(grades, date(2020, 10, 1), 1_000) == 15_000
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter14.pay'
```

### Green: 履歴から退職金を計算する

`practice/chapter14/pay.py` を作ります。

<!-- replay: set practice/chapter14/pay.py -->
```python
import math
from datetime import date

from practice.chapter14.history import Grade, History


def months_between(start: date, end: date) -> int:
    """start から end までに満了した月の数。"""
    months = (end.year - start.year) * 12 + end.month - start.month
    return months - 1 if end.day < start.day else months


GRADE_POINTS = {Grade.G1: 10, Grade.G2: 20, Grade.G3: 30, Grade.G4: 40}


def point_retirement_allowance(
    grades: History[Grade], retired_on: date, point_value: int, reason_rate: float = 1
) -> int:
    """ポイント制の退職金 = ポイントの累計 × 1 ポイントの単価 × 退職事由の係数。

    ポイントは 1 年ごとに付き、1 年に満たない期間は月割りにする。
    """
    point_months = 0
    for entry in grades.entries:
        end = min(entry.period.end or retired_on, retired_on)
        months = max(0, months_between(entry.period.start, end))
        point_months += GRADE_POINTS[entry.value] * months
    points = point_months / 12
    return math.floor(round(points * point_value * reason_rate, 6))
```

<!-- replay: run -->
```text
7 passed
```

- `months_between` は、満了した月の数です。`math.floor` は、円未満を切り捨てます。その前の `round(…, 6)` は、小数の掛け算の誤差を丸めます。7.5 × 3,000 × 0.7 は、小数では 15,749.99… になり、そのまま切り捨てると 1 円少なくなります
- `GRADE_POINTS` は、**ポイント表** です。等級の列挙型に、ポイントを持たせていません。ポイント表は会社の制度で、改定されることがあるからです。等級（能力の段階）と、退職金の制度を分けておくと、ポイント表だけを差し替えられます
- `point_retirement_allowance` は、履歴の行ごとに「1 年のポイント × 満了した月の数」を足し、最後に 12 で割ります。行の終わりの日がない（今も続いている）ときと、退職日より後の行は、退職日で区切ります。`max(0, …)` は、退職日より後に始まる行を 0 か月にします

完成形 `lib/chapter14/pay.py` には、評価（`Rating`、値が係数）と賞与の関数 `bonus`（基本給 × 支給月数 × 係数）、基本給の種類（`BasePay`）と退職給付の制度（`RetirementPlan`）の列挙型もあります。`BasePay` と `RetirementPlan` は、値を **組** で持ち、`__init__` で 2 つの属性（`label` と `basis`、`label` と `risk_bearer`）に分けています。

## 14.6 履歴のデータモデル

### Red: 履歴の表のテストを書く

表では、履歴の 1 行を、有効期間の 2 つの列（`valid_from`・`valid_to`）を持つ行にします。`valid_to` が `NULL` の行は、今も続いている行です。

`practice/chapter14/test_history_table.py` に次の内容を書きます。共通データの、15 人の職位と職能資格の履歴（`data/position_history.csv`・`data/grade_history.csv`）を使います。

<!-- replay: set practice/chapter14/test_history_table.py -->
```python
import sqlite3
from datetime import date

import pytest

from practice.chapter14.history import Position
from practice.chapter14.history_table import (
    connect_history,
    headcount_by_position,
    load_history_sample,
    position_as_of,
)


@pytest.fixture
def connection() -> sqlite3.Connection:
    connection = connect_history()
    load_history_sample(connection)
    return connection


def test_ある日の職位を問い合わせる(connection: sqlite3.Connection) -> None:
    assert position_as_of(connection, 3, date(2020, 3, 31)) is Position.MANAGER
    assert position_as_of(connection, 3, date(2020, 4, 1)) is Position.GENERAL_MANAGER
    assert position_as_of(connection, 3, date(2005, 3, 31)) is None


def test_ある日の職位ごとの人数(connection: sqlite3.Connection) -> None:
    counts = headcount_by_position(connection, date(2025, 4, 1))
    assert counts == {
        Position.STAFF: 6,
        Position.CHIEF: 3,
        Position.MANAGER: 3,
        Position.GENERAL_MANAGER: 2,
        Position.PRESIDENT: 1,
    }
    assert sum(headcount_by_position(connection, date(2010, 4, 1)).values()) == 7
```

- `@pytest.fixture` の付いた `connection` は、**フィクスチャ** です。テスト関数の引数に `connection` と書くと、pytest がこの関数を呼び、共通データを入れた接続を渡します。2 つのテストで、同じ準備をくり返し書かずに済みます

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter14.history_table'
```

### Green: ある日を含む行を選ぶ

`practice/chapter14/history_table.py` を作ります。

<!-- replay: set practice/chapter14/history_table.py -->
```python
import sqlite3
from datetime import date

from lib.chapter07.industry import DATA_DIR, load_csv
from lib.chapter11.org_table import connect_organization, load_organization_sample
from practice.chapter14.history import Grade, History, Position


HISTORY_SCHEMA = """
CREATE TABLE position_history (  -- 職位の履歴
    employee_id INTEGER NOT NULL REFERENCES employee (id),
    position TEXT NOT NULL
        CHECK (position IN ('一般', '主任', '課長', '部長', '社長')),
    valid_from TEXT NOT NULL,
    valid_to TEXT CHECK (valid_from < valid_to),
    PRIMARY KEY (employee_id, valid_from)
);
CREATE TABLE grade_history (  -- 職能資格の履歴
    employee_id INTEGER NOT NULL REFERENCES employee (id),
    grade TEXT NOT NULL CHECK (grade IN ('1 等級', '2 等級', '3 等級', '4 等級')),
    valid_from TEXT NOT NULL,
    valid_to TEXT CHECK (valid_from < valid_to),
    PRIMARY KEY (employee_id, valid_from)
);
"""


def connect_history() -> sqlite3.Connection:
    """組織単位と社員の表に、2 つの履歴の表を足す。"""
    connection = connect_organization()
    connection.executescript(HISTORY_SCHEMA)
    return connection


def load_history_sample(connection: sqlite3.Connection) -> None:
    """共通データ（組織単位・社員）と、職位・職能資格の履歴を入れる。"""
    load_organization_sample(connection)
    for table in ["position_history", "grade_history"]:
        load_csv(connection, table, DATA_DIR / f"{table}.csv")


AS_OF = "valid_from <= :day AND (valid_to IS NULL OR :day < valid_to)"


def position_as_of(
    connection: sqlite3.Connection, employee_id: int, day: date
) -> Position | None:
    """ある日の社員の職位。その日に行がなければ None。"""
    row = connection.execute(
        f"SELECT position FROM position_history WHERE employee_id = :id AND {AS_OF}",
        {"id": employee_id, "day": day.isoformat()},
    ).fetchone()
    return None if row is None else Position(row[0])


def headcount_by_position(
    connection: sqlite3.Connection, day: date
) -> dict[Position, int]:
    """ある日の、職位ごとの人数。"""
    rows = connection.execute(
        f"SELECT position, COUNT(*) FROM position_history WHERE {AS_OF}"
        " GROUP BY position",
        {"day": day.isoformat()},
    ).fetchall()
    return {Position(position): count for position, count in rows}


def load_grades(connection: sqlite3.Connection, employee_id: int) -> History[Grade]:
    """表の行を日付の順に読み、職能資格の履歴（ドメインモデル）を組み立てる。"""
    history: History[Grade] = History()
    rows = connection.execute(
        "SELECT grade, valid_from FROM grade_history"
        " WHERE employee_id = ? ORDER BY valid_from",
        (employee_id,),
    ).fetchall()
    for grade, valid_from in rows:
        history.change(Grade(grade), date.fromisoformat(valid_from))
    return history
```

<!-- replay: run -->
```text
9 passed
```

スキーマを読みます。

- 主キーは（`employee_id`, `valid_from`）です。同じ社員の、同じ日に始まる行は、1 つだけです
- `valid_to TEXT CHECK (valid_from < valid_to)` は、終わりが始まりより後であることの制約です。`valid_to` が `NULL` のとき、比べた結果も `NULL` になり、`CHECK` は通ります。今も続いている行は入れられます
- 日付は、`2024-04-01` の形の文字列（ISO 8601）で入れます。この形の文字列は、文字の順に比べると、日付の順になります。`date.isoformat()` で、この形にします
- `position` と `grade` の `CHECK` は、列挙型の値と同じ一覧です

`AS_OF` は、ある日を含む行を選ぶ条件です。`Period.contains` と同じ「始まりを含み、終わりを含まない」を、SQL で書いたものです。

- `:day` は、名前の付いた **パラメータ** です。値を `{"day": …}` の `dict` で渡します。同じ値を 2 か所で使えます
- `headcount_by_position` は、`AS_OF` で選んだ行を、職位ごとに `GROUP BY` で数えます
- `load_grades` は、表の行を日付の順に読み、`History.change` で履歴を組み立てます。`valid_to` は読みません。次の行の `valid_from` で閉じるからです。組み立てた履歴は、そのまま `point_retirement_allowance` に渡せます（完成形のテストで確かめています）

### Refactor: 完成した実装

完成形 `lib/chapter14/` と見比べてください。完成形のテストは、ここで書いたものに、行や制度の値の検査（作った後で変えられない、支給月数が負ならエラー、ない職位の行は入らない、など）を足して、次のとおりです。

```bash
uv run pytest test/chapter14
```

```text
32 passed
```

共通データの、履歴の行がすき間なく重ならずにつながっていることは、`test/data/test_sample_data.py` が確かめています。

### 予想の答え合わせ

次の内容を `practice/chapter14/answer.py` に保存して、`uv run python -m practice.chapter14.answer` で実行します。

```python
from datetime import date

from lib.chapter14.history import Employee, Grade, History, Position
from lib.chapter14.pay import Rating, bonus, point_retirement_allowance

sato = Employee.hire("佐藤", date(2020, 4, 1), Position.STAFF, Grade.G1)
sato.upgrade(Grade.G2, date(2023, 4, 1))
sato.promote(Position.CHIEF, date(2024, 4, 1))
day = date(2023, 10, 1)
print(sato.positions.as_of(day).value, sato.grades.as_of(day).value)
print(bonus(300_000, 2.5, Rating.A))
grades: History[Grade] = History()
grades.change(Grade.G1, date(2010, 4, 1))
grades.change(Grade.G2, date(2015, 4, 1))
print(point_retirement_allowance(grades, date(2018, 10, 1), 10_000))
```

```text
一般 2 等級
825000
1200000
```

- 1 つ目の問い: 2 等級に昇格した後で、主任に昇進する前なので、一般・2 等級です
- 2 つ目の問い: 300,000 × 2.5 × 1.1 = 825,000 円です
- 3 つ目の問い: 1 等級 5 年で 50、2 等級 3 年 6 か月で 20 × 3.5 = 70、合わせて 120 ポイントです。120 × 10,000 = 1,200,000 円です

クラス図は、実装から **生成した** ものです。

<!-- diagram: ch14-history -->
```plantuml
@startuml
title 昇進と昇格の履歴（第 14 章）
hide empty members
class "Employee「社員」" as Employee {
  + name: str
  + {static} hire(name: str, day: date, position: Position, grade: Grade): Employee
  + promote(position: Position, day: date): None
  + upgrade(grade: Grade, day: date): None
}
class "History[T]「履歴」" as History {
  + change(value: T, day: date): None
  + as_of(day: date): T | None
}
class "Entry[T]「履歴の行」" as Entry {
  + value: T
}
class "Period「有効期間」" as Period {
  + start: date
  + end: date | None
  + contains(day: date): bool
}
Employee --> "1" History : positions: History[Position]
Employee --> "1" History : grades: History[Grade]
History --> "*" Entry : / entries
Entry --> "1" Period : period
@enduml
```

- **型引数**: `Employee` から `History[T]` への 2 本の線に、型引数を与えた `History[Position]` と `History[Grade]` が添えてあります。同じクラスを、2 つの履歴に使っています
- `History` から `Entry` への線は、導出属性 `entries` です（`/` の印）。`hire` の下線は、クラスから呼ぶ操作の印です

表の ER 図です。予想で描いた図と見比べてください。

<!-- diagram: ch14-history-er -->
```plantuml
@startuml
title 職位の履歴の表（第 14 章）
hide circle
entity "employee「社員」" as employee {
  * id : INTEGER <<PK>>
  --
  * org_unit_id : INTEGER <<FK>>
}
entity "position_history「職位の履歴」" as position_history {
  * employee_id : INTEGER <<PK>> <<FK>>
  * valid_from : TEXT <<PK>>
  --
  * position : TEXT
  valid_to : TEXT
}
employee ||--o{ position_history : employee_id
@enduml
```

- 職能資格の履歴の表（`grade_history`）も、同じ形です。主キーに `valid_from` が入り、1 人の社員に何行もあります。`valid_to` は `NULL` を許します（`*` の印がありません）

## 14.7 規則で言うと

1. **過去の値を問われるなら、今の値ではなく、有効期間つきの履歴を持つ。** 期間は「始まりを含み、終わりを含まない」にそろえ、行をすき間なく重ならずにつなぐ
2. **別々の時期に変わるものは、別の履歴にする。** 昇進と昇格を 1 つの履歴にまとめない
3. **制度の数（ポイント表・係数）は、分類（等級・評価）と分けて持つ。** 制度が改定されても、分類を変えなくてよい

| 混同しやすい点 | モデルの違い |
| :--- | :--- |
| 昇進と昇格 | 職位の履歴が変わるか、職能資格の履歴が変わるか。`promote` と `upgrade` |
| 定期昇給とベースアップ | 賃金表の中で上がるか、賃金表そのものが上がるか |
| 職能給と職務給 | 人の能力に払うか、仕事の価値に払うか |
| 確定給付と確定拠出 | 先に決まるのが、もらう額か、払い込む額か。運用の結果を負うのは、会社か社員か |

**このモデルが成り立たない場面**: この章の履歴は、変更をその日のうちに記録する前提です。実際には、「4 月 1 日付けの昇格を、4 月 10 日に記録した」ように、**いつ有効か** と **いつ記録したか** が違う日になります。両方を持つ履歴を **二重の時間軸**（バイテンポラル）といいます。また、ポイント制の退職金は、実際には職位のポイントと等級のポイントを足すなど、会社ごとに多くの形があります。

## 14.8 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、`AS_OF` の条件と、`Period.contains` を書いてください |
| 生成 | 評価の一覧（`list[Rating]`）で、B の割合が 0.6 以上なら中心化傾向とみる関数 `central_tendency(ratings) -> bool` を、テストから書いてください（0.6 は、この記事の例の基準です） |
| 交互 | 第 11 章の組織単位の表は、上の組織単位を `parent_id` で指しました。社員の所属の **異動** を履歴で持つなら、`employee.org_unit_id` をどう変えますか |
| 図 | 練習の「交互」の、所属の履歴の表を、ER 図に描いてください |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 始まりは `<=`（含む）、終わりは `<`（含まない）、終わりが `NULL` の行を含めるか、を確かめてください。

    **生成**: `collections.Counter` で数えます。評価のない一覧は、中心化傾向とみません。

    ```python
    from collections import Counter


    def central_tendency(ratings: list[Rating]) -> bool:
        if not ratings:
            return False
        return Counter(ratings)[Rating.B] / len(ratings) >= 0.6


    def test_Bに集まる評価は中心化傾向() -> None:
        assert central_tendency([Rating.B, Rating.B, Rating.B, Rating.A, Rating.C])
        assert not central_tendency([Rating.S, Rating.A, Rating.B, Rating.C, Rating.D])
        assert not central_tendency([])
    ```

    **交互**: `org_unit_id` の列をやめ、所属の履歴の表（`employee_id`・`org_unit_id`・`valid_from`・`valid_to`）を作ります。ある日の所属は `AS_OF` で選び、第 11 章の `headcount` も、ある日を受け取るように変わります。

    **図**: 所属の履歴の表は、社員と組織単位の **両方** を指し、`employee` と `org_unit` の両方から 1 対多の線が来ます。時間とともに変わる多対一は、履歴の表にすると、多対多の中間の表（第 10 章）と同じ形の図になります。

## 14.9 振り返り

- 予想の ER 図で、社員の表に「今の職位」の列を足すだけにしませんでしたか。過去の職位と、退職金に要る等級の履歴が失われます

## 14.10 到達チェック（第 3 部）

第 11〜14 章の内容を、**本文を見ずに、白紙に** 書き出してください。書けなかった項目の章に戻ります。

| 書き出す項目 | 戻る章 |
| :--- | :--- |
| 組織単位のクラス図（自己参照）と、組織図のオブジェクト図を **描く** | 第 11 章 |
| 統制範囲と命令一元化の意味。マトリクス組織が命令一元化に反する理由 | 第 11 章 |
| 下の組織単位をすべてたどる `WITH RECURSIVE` の問い合わせ | 第 11 章 |
| 組織のライフサイクルの 4 段階と 3 つの危機、組織変革の 3 段階を、状態機械図で **描く** | 第 12 章 |
| SECI モデルの 4 つの様式と、元の知識と先の知識 | 第 12 章 |
| 期待理論の式と、3 つの値の意味 | 第 13 章 |
| リーダーと方針（ストラテジー）のクラス図を **描く**。フィードラーと SL 理論の違い | 第 13 章 |
| 職位と職能資格の 2 つの履歴のクラス図と ER 図を **描く**。昇進と昇格の違い | 第 14 章 |
| ある日を含む行を選ぶ条件と、ポイント制の退職金の計算 | 第 14 章 |

## 14.11 まとめ

- 値と有効期間の組を、型引数つきの `History` のクラスにし、ある日の値を `as_of` で答えた
- 昇進と昇格を、職位と職能資格の別の履歴にし、等級の履歴からポイント制の退職金を計算した
- 表では、有効期間の 2 つの列と、ある日を含む行を選ぶ条件で、履歴を問い合わせた

第 4 部では、労働関連法規に進みます。第 15 章では、労働時間と割増賃金の規則を、判定の **仕様** と境界値のテストで表します。

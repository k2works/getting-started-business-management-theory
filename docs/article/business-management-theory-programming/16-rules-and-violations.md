---
type: Article
title: "第 16 章: 規則の組み合わせと違反の報告（36 協定と労働関係の法規）"
description: "36 協定の時間外労働の上限のように、いくつもの規則を組み合わせて判定し、反したものを違反の一覧で返す。年次有給休暇の付与日数を表で引き、法令・労働協約・就業規則・労働契約の効力の順を判定する。勤務の記録を表に入れ、1 か月の時間外を集計する。第 4 部の到達チェックつき。"
tags: [article,business-management-theory-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-05T00:00:00Z }
---

# 第 16 章: 規則の組み合わせと違反の報告（36 協定と労働関係の法規）

## 16.1 この章の地図

第 15 章の規則は、1 つの判定で答えが決まりました。時間外労働の上限は違います。「月 45 時間」「年 360 時間」「月 100 時間未満」「2〜6 か月の平均 80 時間」と、**いくつもの規則** を同時に守ります。どれか 1 つに反したところで止めると、ほかの違反を見落とします。この章では、規則を組み合わせて判定し、反したものを **違反の一覧**（`list[Violation]`）で返します。違反がなければ空の一覧です。**例外** は、判定そのものができない入力だけに使います。

題材は、36 協定と時間外労働の上限、年次有給休暇、解雇の予告、就業規則と効力の順です。最後に、共通データの勤務の記録（社員 3 人の 1 か月分）を表に入れ、1 か月の時間外を集計して、上限と照らします。第 4 部の最後の章です。

| 項目 | 内容 |
| :--- | :--- |
| 企業経営理論の題材 | 36 協定と時間外労働の上限（特別条項）、年次有給休暇（付与日数、比例付与、年 5 日の時季指定）、解雇の制限と予告、就業規則（作成・届出・意見聴取）、効力の順（法令・労働協約・就業規則・労働契約）、労働組合法・労働安全衛生法・労働保険・社会保険 |
| 新しく使う Python | 結果の型（違反の一覧を返す）と例外の使い分け、`collections.defaultdict`、`date.isocalendar()` |
| 新しく使うモデリング | 規則の組み合わせと違反の報告、表で引く規則、勤務の記録の表と月の集計 |
| 完成形 | `Violation`・`MonthlyHours`・`OvertimeLimit`・`check_overtime`、`paid_leave_days`・`must_designate_five_days`、`Norm`・`requires_work_rules`・`notice_allowance_days`・`effective_condition`、`WORK_SCHEMA`・`connect_work`・`load_work_sample`・`night_minutes`・`load_work_records`・`monthly_hours`。そのテスト |
| ファイル | 実装: `lib/chapter16/overtime_limit.py`・`leave.py`・`norms.py`・`work_log.py`／テスト: `test/chapter16/`（自分で書くときは `practice/chapter16/`）／データ: `data/work_record.csv` |
| 前提 | 第 11 章（社員の表）、第 15 章（勤務の記録と時間外の判定） |

第 15 章と同じく、法令の数値は 2026 年 12 月 5 日に厚生労働省の資料で確かめたものです。実際の労務の判断には、最新の法令と専門家の確認が要ります。

### 用語とコードの対応

| 企業経営理論の言葉 | 意味 | コードの名前 |
| :--- | :--- | :--- |
| 36 協定 | 時間外・休日に働かせるための、労使の書面の協定（第 36 条） | `OvertimeLimit`、`check_overtime` |
| 特別条項 | 臨時的な特別の事情があるときに、月 45 時間・年 360 時間を超えられる取り決め | `special_clause` |
| 年次有給休暇 | 勤続と出勤率に応じて与える、賃金の出る休暇 | `paid_leave_days` |
| 効力の順 | 法令 ＞ 労働協約 ＞ 就業規則 ＞ 労働契約 | `Norm`、`effective_condition` |

## 16.2 予想する

1. 特別条項つきの 36 協定で、ある社員の時間外労働が、3 か月続けて 90 時間・75 時間・78 時間でした（休日労働はなし）。上限に反していますか。反しているなら、どの規則に、いくつ反していますか
2. 週 3 日・週 18 時間で働く人が、入社から 6 か月、8 割以上出勤しました。年次有給休暇は何日ですか。3 年 6 か月のときは何日ですか
3. 就業規則で基本給を 210,000 円と決めた会社が、ある人と 200,000 円の労働契約を結びました。この人に効く基本給はいくらですか
4. **図を描く**: 社員と、勤務の記録（1 日の始業・終業・休憩・法定休日かどうか）の表を、ER 図に描いてください。勤務の記録の表の主キーは何にしますか

## 16.3 労働関係の法規の考え方

### 36 協定と時間外労働の上限

法定労働時間（第 15 章）を超えて、または法定休日に働かせるには、労働者の過半数で組織する労働組合（なければ過半数の代表者）と書面の協定を結び、労働基準監督署に届け出ます。第 36 条によるので **36 協定** といいます。延ばせる時間には上限があります。

| 規則 | 上限 | 特別条項がないとき | 特別条項があるとき |
| :--- | :--- | :--- | :--- |
| 月の時間外 | 45 時間 | 守る | 超えられるのは年 6 回まで |
| 年の時間外 | 360 時間 | 守る | 720 時間まで |
| 月の時間外 ＋ 休日労働 | 100 時間 **未満** | 守る | 守る |
| 2〜6 か月の時間外 ＋ 休日労働の平均 | 80 時間以下 | 守る | 守る |

最後の 2 つは、特別条項の有無にかかわらず守ります。平均は、連続した 2 か月・3 か月・…・6 か月の **どの** 区切りでも 80 時間以下です。対象期間が 3 か月を超える 1 年単位の変形労働時間制では、月 42 時間・年 320 時間です（この章のモデルは扱いません）。

### 年次有給休暇

6 か月続けて勤め、全労働日の 8 割以上出勤した人に、10 日を与えます。その後は 1 年ごとに増え、6 年 6 か月で 20 日になります（第 39 条）。

| 勤続 | 6 か月 | 1 年 6 か月 | 2 年 6 か月 | 3 年 6 か月 | 4 年 6 か月 | 5 年 6 か月 | 6 年 6 か月以上 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 日数 | 10 | 11 | 12 | 14 | 16 | 18 | 20 |

週の所定労働時間が 30 時間未満で、週の所定労働日数が 4 日以下の人には、日数に比例した日数（**比例付与**）を与えます。10 日以上を与える人には、そのうち年 5 日を、使用者が時季を指定して取らせます。

### 解雇・就業規則・効力の順

- **解雇の予告**: 解雇するには、30 日以上前に予告するか、30 日分以上の平均賃金（**解雇予告手当**）を払います。予告の日数が足りなければ、足りない日数分を払います（第 20 条）。また、業務上のけがや病気で療養のために休む期間とその後 30 日間、産前産後の休業の期間とその後 30 日間は、解雇できません（**解雇の制限**、第 19 条）
- **就業規則**: 常時 10 人以上の労働者（パートなどを含む）を使う事業場は、就業規則を作り、過半数の労働組合か過半数の代表者の意見書を添えて、労働基準監督署に届け出ます（第 89・90 条）。作った就業規則は、労働者に周知します

労働条件を決めるものには、強さの順があります。

| 順 | 決まり | 下の決まりとの関係 |
| :--- | :--- | :--- |
| 1 | 法令 | 法令の基準に達しない労働条件は、その部分が無効になり、法令の基準による |
| 2 | 労働協約（労働組合と使用者の協定） | 就業規則は、労働協約に反してはならない（第 92 条） |
| 3 | 就業規則 | 就業規則の基準に達しない労働契約は、その部分が無効になり、就業規則の基準による（労働契約法 第 12 条） |
| 4 | 労働契約 | |

ほかにも、労働組合をつくる権利と団体交渉を守る **労働組合法**、職場の安全と健康を守る **労働安全衛生法**、労働者災害補償保険と雇用保険からなる **労働保険**、健康保険と厚生年金保険などの **社会保険** があります。この章では、これらはモデルにしません。

出典（2026 年 12 月 5 日に確認）: 厚生労働省の時間外労働の上限規制の資料、年次有給休暇の付与日数の資料、各都道府県労働局の解説（解雇制限・解雇予告・就業規則）。数値と出典は、執筆計画の判断の記録に残しています。

## 16.4 違反を一覧で返す

### Red: 上限の規則のテストを書く

`practice/chapter16/` を作り、`practice/chapter16/test_overtime_limit.py` に次の内容を書きます。時間は分で持ち、テストでは `H`（60 分）を掛けて書きます。

<!-- replay: set practice/chapter16/test_overtime_limit.py -->
```python
import pytest

from practice.chapter16.overtime_limit import (
    MonthlyHours,
    OvertimeLimit,
    Violation,
    check_overtime,
)

H = 60  # 1 時間の分


def months(overtime_hours: list[int], holiday_hours: int = 0) -> list[MonthlyHours]:
    return [MonthlyHours(h * H, holiday_hours * H) for h in overtime_hours]


def test_上限の中なら違反はない() -> None:
    assert check_overtime(months([45] * 8), special_clause=False) == []


def test_特別条項がなければ月45時間を超えると違反() -> None:
    violations = check_overtime(months([30, 46]), special_clause=False)
    assert violations == [Violation("月 45 時間", "2 か月目: 46 時間")]


def test_時間外と休日労働の合計は月100時間未満() -> None:
    assert check_overtime(months([80], holiday_hours=19), special_clause=True) == []
    violations = check_overtime(months([80], holiday_hours=20), special_clause=True)
    assert Violation("月 100 時間未満", "1 か月目: 100 時間") in violations


def test_平均はどの連続した2から6か月でも調べる() -> None:
    violations = check_overtime(months([0, 90, 71]), special_clause=True)
    assert violations == [Violation("平均 80 時間", "2〜3 か月目の平均: 80.5 時間")]


def test_特別条項があっても月45時間を超えるのは年6回まで() -> None:
    assert check_overtime(months([46] * 6 + [45] * 6), special_clause=True) == []
    violations = check_overtime(months([46] * 7), special_clause=True)
    assert Violation("月 45 時間を超える回数", "7 回") in violations


def test_1年は12か月まで() -> None:
    with pytest.raises(ValueError, match="1 年は 12 か月まで"):
        check_overtime(months([0] * 13), special_clause=False)
```

- 違反のテストは、返った一覧を `==` で比べるか、`in` で含まれることを確かめます。違反がなければ空の一覧（`[]`）です
- 100 時間のテストは、99 時間（違反なし）と 100 時間（違反）を並べます。「未満」なので、ちょうど 100 時間が違反です
- 13 か月分は、上限を判定する以前に、入力が間違っています。違反ではなく、例外（`ValueError`）にします

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter16.overtime_limit'
```

### Green: 規則ごとの関数の結果をつなげる

`practice/chapter16/overtime_limit.py` を作ります。

<!-- replay: set practice/chapter16/overtime_limit.py -->
```python
from collections.abc import Sequence
from dataclasses import dataclass

HOUR = 60  # 時間は、すべて分で持つ


@dataclass(frozen=True)
class Violation:
    """違反"""

    rule: str
    detail: str


@dataclass(frozen=True)
class MonthlyHours:
    """月の時間外と休日労働"""

    overtime_minutes: int
    holiday_minutes: int = 0

    @property
    def total_minutes(self) -> int:
        return self.overtime_minutes + self.holiday_minutes


@dataclass(frozen=True)
class OvertimeLimit:
    """36 協定の上限"""

    monthly: int = 45 * HOUR
    annual: int = 360 * HOUR
    special_annual: int = 720 * HOUR
    monthly_total_below: int = 100 * HOUR
    average: int = 80 * HOUR
    times_over_monthly: int = 6


def _hours(minutes: float) -> str:
    return f"{round(minutes / HOUR, 1):g} 時間"


def _monthly(months: Sequence[MonthlyHours], limit: OvertimeLimit) -> list[Violation]:
    return [
        Violation(
            f"月 {_hours(limit.monthly)}", f"{n} か月目: {_hours(m.overtime_minutes)}"
        )
        for n, m in enumerate(months, start=1)
        if m.overtime_minutes > limit.monthly
    ]


def _annual(months: Sequence[MonthlyHours], cap: int) -> list[Violation]:
    total = sum(m.overtime_minutes for m in months)
    return [Violation(f"年 {_hours(cap)}", _hours(total))] if total > cap else []


def _total_below(
    months: Sequence[MonthlyHours], limit: OvertimeLimit
) -> list[Violation]:
    return [
        Violation(
            f"月 {_hours(limit.monthly_total_below)}未満",
            f"{n} か月目: {_hours(m.total_minutes)}",
        )
        for n, m in enumerate(months, start=1)
        if m.total_minutes >= limit.monthly_total_below
    ]


def _averages(months: Sequence[MonthlyHours], limit: OvertimeLimit) -> list[Violation]:
    """連続した 2〜6 か月のどの平均も上限以下か調べる。"""
    violations = []
    for end in range(2, len(months) + 1):
        for start in range(max(0, end - 6), end - 1):
            window = months[start:end]
            average = sum(m.total_minutes for m in window) / len(window)
            if average > limit.average:
                violations.append(
                    Violation(
                        f"平均 {_hours(limit.average)}",
                        f"{start + 1}〜{end} か月目の平均: {_hours(average)}",
                    )
                )
    return violations


def _times_over(
    months: Sequence[MonthlyHours], limit: OvertimeLimit
) -> list[Violation]:
    times = sum(1 for m in months if m.overtime_minutes > limit.monthly)
    if times <= limit.times_over_monthly:
        return []
    return [Violation(f"月 {_hours(limit.monthly)}を超える回数", f"{times} 回")]


def check_overtime(
    months: Sequence[MonthlyHours],
    special_clause: bool,
    limit: OvertimeLimit = OvertimeLimit(),
) -> list[Violation]:
    """1 年分の時間外・休日労働が 36 協定の上限に収まるか調べる。"""
    if len(months) > 12:
        raise ValueError("1 年は 12 か月まで")
    always = _total_below(months, limit) + _averages(months, limit)
    if special_clause:
        return (
            _annual(months, limit.special_annual) + always + _times_over(months, limit)
        )
    return _monthly(months, limit) + _annual(months, limit.annual) + always
```

<!-- replay: run -->
```text
6 passed
```

- `Violation` は、どの規則に（`rule`）、どう反したか（`detail`）の組です
- 規則ごとに、違反の一覧を返す小さな関数（`_monthly`・`_annual`・`_total_below`・`_averages`・`_times_over`）を書き、`check_overtime` で `+` でつなげます。どの関数も、反していなければ空の一覧を返すので、つなげても空のままです。規則を足すときは、関数を 1 つ書いて、つなげる式に足します
- `check_overtime` は、特別条項の有無で、つなげる関数を選びます。月 100 時間未満と平均 80 時間（`always`）は、どちらでも使います
- `_averages` は、連続した 2〜6 か月のすべての区切りを調べます。`end` は区切りの終わり、`start` は始まりで、`max(0, end - 6)` が 6 か月より長い区切りを除きます。平均は割り切れないことがあるので、`/` で割り、表示のときだけ小数第 1 位に丸めます
- `OvertimeLimit` は、第 15 章の `PremiumRates` と同じ、既定値つきの値です。上限を引数で差し替えられます（完成形のテスト `test_上限は引数で差し替えられる`）

違反は判定の **結果** なので一覧で返し、呼ぶ側がすべてを見て直し方を決めます。例外は `raise` したところで止まり、最初の 1 つしか伝わりません。だから例外は、判定できない入力（13 か月分）だけにしています。

## 16.5 表で引く規則と効力の順

年次有給休暇の日数と、効力の順は、完成形を読みます。`lib/chapter16/leave.py` です。

```python
NORMAL_DAYS = (10, 11, 12, 14, 16, 18, 20)  # 勤続 6 か月、1 年 6 か月、…
PROPORTIONAL_DAYS = {  # 週の所定労働日数ごとの比例付与
    4: (7, 8, 9, 10, 12, 13, 15),
    3: (5, 6, 6, 8, 9, 10, 11),
    2: (3, 4, 4, 5, 6, 6, 7),
    1: (1, 2, 2, 2, 3, 3, 3),
}


def _table(weekly_days: int, weekly_hours: float) -> tuple[int, ...]:
    if not 1 <= weekly_days <= 7:
        raise ValueError("週の所定労働日数は 1〜7 日")
    if weekly_hours < 30 and weekly_days in PROPORTIONAL_DAYS:
        return PROPORTIONAL_DAYS[weekly_days]
    return NORMAL_DAYS


def paid_leave_days(
    service_months: int,
    attendance_rate: float,
    weekly_days: int = 5,
    weekly_hours: float = 40,
) -> int:
    """年次有給休暇の日数。8 割以上出勤した人に、勤続に応じて与える。"""
    table = _table(weekly_days, weekly_hours)
    if service_months < 6 or attendance_rate < REQUIRED_ATTENDANCE:
        return 0
    step = min((service_months - 6) // 12, len(table) - 1)
    return table[step]
```

- 日数は **表で引く** 規則です。勤続の段階（`step`）を `(service_months - 6) // 12` で求め、6 年 6 か月より先は最後の段階にとどめます（`min`）。表（`NORMAL_DAYS`・`PROPORTIONAL_DAYS`）は定数で、法律の表をそのまま写しています
- 比例付与かどうかは、週 30 時間 **未満** **かつ** 週 4 日以下で決まります。週 4 日でも 30 時間以上なら、通常の表です（完成形のテストで確かめています）
- 年 5 日の時季指定（`must_designate_five_days`）、就業規則の作成義務（`requires_work_rules`）、解雇予告手当の日数（`notice_allowance_days`）は、1 行の判定なので、完成形で読んでください

`lib/chapter16/norms.py` です。

```python
class Norm(Enum):
    """労働条件の決まり"""

    LAW = "法令"
    COLLECTIVE = "労働協約"
    WORK_RULES = "就業規則"
    CONTRACT = "労働契約"


def effective_condition(conditions: Mapping[Norm, int]) -> tuple[int, list[Violation]]:
    """上の決まりを下回る下の決まりは無効にして、効く条件を求める。"""
    present = [norm for norm in Norm if norm in conditions]
    if not present:
        raise ValueError("決まりがない")
    floor_norm = present[0]
    violations = []
    for norm in present[1:]:
        value, floor = conditions[norm], conditions[floor_norm]
        if value < floor:
            violations.append(
                Violation(
                    norm.value, f"{value} は {floor_norm.value} の {floor} を下回る"
                )
            )
        else:
            floor_norm = norm
    return conditions[floor_norm], violations
```

- `Norm` は、効力の順に並べた列挙型です。`for norm in Norm` は、定義の順（法令 → 労働協約 → 就業規則 → 労働契約）にたどります。並びそのものが規則です
- `effective_condition` は、決まりを上から順に見て、「ここまでの最も強い基準」（`floor_norm`）を下回る決まりを違反にし、下回らない決まりで基準を更新します。返す値は、効く労働条件と、無効になった決まりの一覧です
- この関数は、条件を 1 つの数（賃金など、高いほど労働者に有利な値）で表します。実際の比較は、労働時間・休日など、労働条件ごとに行います

## 16.6 勤務の記録のデータモデル

### Red: 勤務の記録の表のテストを書く

勤務の記録を表に入れ、1 か月の時間外を集計します。共通データの `data/work_record.csv` は、社員 3 人（社員 2・3・4）の 2026 年 11 月の記録です。`practice/chapter16/test_work_log.py` に次の内容を書きます。

<!-- replay: set practice/chapter16/test_work_log.py -->
```python
import sqlite3
from datetime import date

import pytest

from practice.chapter16.overtime_limit import MonthlyHours, Violation, check_overtime
from practice.chapter16.work_log import (
    connect_work,
    load_work_records,
    load_work_sample,
    monthly_hours,
)

H = 60


@pytest.fixture
def connection() -> sqlite3.Connection:
    connection = connect_work()
    load_work_sample(connection)
    return connection


def test_表の行から勤務の記録を組み立てる(connection: sqlite3.Connection) -> None:
    records = load_work_records(connection, employee_id=4, month="2026-11")
    assert len(records) == 21
    last_friday = next(r for r in records if r.day == date(2026, 11, 27))
    assert last_friday.worked_minutes == 13 * H
    assert last_friday.night_minutes == H
    sunday = next(r for r in records if r.day == date(2026, 11, 15))
    assert sunday.legal_holiday


def test_月の時間外は1日と1週の超過を足し休日労働は分けて数える(
    connection: sqlite3.Connection,
) -> None:
    def hours(employee_id: int) -> MonthlyHours:
        return monthly_hours(load_work_records(connection, employee_id, "2026-11"))

    assert hours(2) == MonthlyHours(0, 0)
    assert hours(3) == MonthlyHours(36 * H, 0)
    assert hours(4) == MonthlyHours(76 * H, 5 * H)


def test_特別条項がなければ月76時間の社員は上限を超える(
    connection: sqlite3.Connection,
) -> None:
    month = monthly_hours(load_work_records(connection, 4, "2026-11"))
    assert check_overtime([month], special_clause=False) == [
        Violation("月 45 時間", "1 か月目: 76 時間")
    ]
    assert check_overtime([month], special_clause=True) == []
```

- 社員 4 は、平日に毎日 3 時間 30 分の時間外があり（27 日は 23 時まで）、14 日（土曜、所定休日）と 15 日（日曜、法定休日）にも働きました。月の時間外 76 時間は、1 日の時間外 68 時間と、14 日の土曜の分で週 40 時間を超えた 8 時間の合計です。15 日の 5 時間は、休日労働として別に数えます

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter16.work_log'
```

### Green: 表の行からドメインモデルを組み立てて集計する

`practice/chapter16/work_log.py` を作ります。

<!-- replay: set practice/chapter16/work_log.py -->
```python
import sqlite3
from collections import defaultdict
from collections.abc import Sequence
from datetime import date

from lib.chapter07.industry import DATA_DIR, load_csv
from lib.chapter11.org_table import connect_organization, load_organization_sample
from lib.chapter15.working_time import (
    WorkRecord,
    daily_overtime_minutes,
    weekly_overtime_minutes,
)
from practice.chapter16.overtime_limit import MonthlyHours

WORK_SCHEMA = """
CREATE TABLE work_record (  -- 勤務の記録
    employee_id INTEGER NOT NULL REFERENCES employee (id),
    day TEXT NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL CHECK (start_time < end_time),
    break_minutes INTEGER NOT NULL CHECK (break_minutes >= 0),
    legal_holiday INTEGER NOT NULL CHECK (legal_holiday IN (0, 1)),
    PRIMARY KEY (employee_id, day)
);
"""
NIGHTS = [(0, 5 * 60), (22 * 60, 24 * 60)]  # 深夜（22 時〜翌 5 時）


def connect_work() -> sqlite3.Connection:
    """組織単位と社員の表に、勤務の記録の表を足す。"""
    connection = connect_organization()
    connection.executescript(WORK_SCHEMA)
    return connection


def load_work_sample(connection: sqlite3.Connection) -> None:
    """共通データ（組織単位・社員・勤務の記録）を入れる。"""
    load_organization_sample(connection)
    load_csv(connection, "work_record", DATA_DIR / "work_record.csv")


def _minutes(clock: str) -> int:
    hours, minutes = clock.split(":")
    return int(hours) * 60 + int(minutes)


def night_minutes(start: int, end: int) -> int:
    """始業から終業まで（0 時からの分）のうち、深夜に当たる分。"""
    return sum(max(0, min(end, to) - max(start, since)) for since, to in NIGHTS)


def load_work_records(
    connection: sqlite3.Connection, employee_id: int, month: str
) -> list[WorkRecord]:
    """表の行を読み、ある社員のある月（YYYY-MM）の勤務の記録を組み立てる。"""
    rows = connection.execute(
        "SELECT day, start_time, end_time, break_minutes, legal_holiday"
        " FROM work_record WHERE employee_id = ? AND day LIKE ? ORDER BY day",
        (employee_id, f"{month}-%"),
    ).fetchall()
    records = []
    for day, start_time, end_time, break_minutes, legal_holiday in rows:
        start, end = _minutes(start_time), _minutes(end_time)
        worked = end - start - break_minutes
        # 休憩は深夜の外に取ったものとみなす。深夜は労働時間を超えない
        night = min(night_minutes(start, end), worked)
        record = WorkRecord(
            date.fromisoformat(day), worked, break_minutes, night, bool(legal_holiday)
        )
        records.append(record)
    return records


def monthly_hours(records: Sequence[WorkRecord]) -> MonthlyHours:
    """1 か月の時間外（1 日の超過 ＋ 週ごとの超過）と休日労働を数える。"""
    weeks: defaultdict[tuple[int, int], list[WorkRecord]] = defaultdict(list)
    for record in records:
        weeks[record.day.isocalendar()[:2]].append(record)
    overtime = sum(daily_overtime_minutes(r) for r in records) + sum(
        weekly_overtime_minutes(week) for week in weeks.values()
    )
    return MonthlyHours(overtime, sum(r.holiday_minutes for r in records))
```

<!-- replay: run -->
```text
9 passed
```

- 表には、始業と終業の **時刻** を持ちます。労働時間と深夜の時間は持たず、`load_work_records` で時刻から求めます（深夜は第 15 章の練習問題の `night_minutes`）。休憩は深夜の外に取ったものとみなし、深夜の時間は労働時間で頭打ちにします。求められる値を列に持つと、時刻を直したときに食い違います（第 9 章の導出属性と同じ考え方）
- `CHECK (start_time < end_time)` は、`09:00` の形の文字列を文字の順に比べます。日をまたぐ勤務は、この表では入れられません
- `monthly_hours` は、記録を週（月曜始まりの `isocalendar()` の年と週の番号。この会社の就業規則の決まりとする）ごとに `defaultdict(list)`（ない鍵に空の `list` を作る `dict`）で分け、第 15 章の `daily_overtime_minutes` と `weekly_overtime_minutes` を使って時間外を足します。規則は第 15 章の関数のまま、集計だけをここに書いています

### Refactor: 完成した実装

完成形 `lib/chapter16/` と見比べてください。完成形のテストは、ここで書いたものに、年 360 時間・年 720 時間、年次有給休暇の表、効力の順、休憩が足りない日を表から見つけるテストなどを足して、次のとおりです。

```bash
uv run pytest test/chapter16
```

```text
42 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter16/answer.py` に保存して、`uv run python -m practice.chapter16.answer` で実行します。

```python
from lib.chapter16.leave import paid_leave_days
from lib.chapter16.norms import Norm, effective_condition
from lib.chapter16.overtime_limit import MonthlyHours, check_overtime

months = [MonthlyHours(hours * 60) for hours in [90, 75, 78]]
for violation in check_overtime(months, special_clause=True):
    print(violation.rule, violation.detail)
print(paid_leave_days(6, 1.0, weekly_days=3, weekly_hours=18))
print(paid_leave_days(42, 1.0, weekly_days=3, weekly_hours=18))
print(effective_condition({Norm.WORK_RULES: 210_000, Norm.CONTRACT: 200_000}))
```

```text
平均 80 時間 1〜2 か月目の平均: 82.5 時間
平均 80 時間 1〜3 か月目の平均: 81 時間
5
8
(210000, [Violation(rule='労働契約', detail='200000 は 就業規則 の 210000 を下回る')])
```

- 1 つ目の問い: 月 100 時間未満も、年 6 回も守っていますが、平均 80 時間に 2 つ反しています。1〜2 か月目は 82.5 時間、1〜3 か月目は 81 時間です。2〜3 か月目（76.5 時間）だけを見ると、見落とします。違反を 1 つ見つけて止めると、2 つ目も見落とします
- 2 つ目の問い: 週 30 時間未満で週 3 日なので、比例付与の表で 5 日、3 年 6 か月で 8 日です
- 3 つ目の問い: 労働契約の 200,000 円は、就業規則の基準に達しないので無効になり、就業規則の 210,000 円が効きます

上限と違反のクラス図は、実装から **生成した** ものです。

<!-- diagram: ch16-overtime-limit -->
```plantuml
@startuml
title 時間外労働の上限と違反（第 16 章）
hide empty members
class "OvertimeLimit「36 協定の上限」" as OvertimeLimit {
  + monthly: int
  + annual: int
  + special_annual: int
  + monthly_total_below: int
  + average: int
  + times_over_monthly: int
}
class "MonthlyHours「月の時間外と休日労働」" as MonthlyHours {
  + overtime_minutes: int
  + holiday_minutes: int
  + / total_minutes: int
}
class "Violation「違反」" as Violation {
  + rule: str
  + detail: str
}
@enduml
```

- クラスの間に、関連の線がありません。規則の判定は関数（`check_overtime`）が受け持ち、クラスは判定に渡す値（`MonthlyHours`・`OvertimeLimit`）と、判定の結果（`Violation`）だけです

勤務の記録の表の ER 図です。予想で描いた図と見比べてください。

<!-- diagram: ch16-work-er -->
```plantuml
@startuml
title 勤務の記録の表（第 16 章）
hide circle
entity "employee「社員」" as employee {
  * id : INTEGER <<PK>>
  --
  * org_unit_id : INTEGER <<FK>>
}
entity "work_record「勤務の記録」" as work_record {
  * employee_id : INTEGER <<PK>> <<FK>>
  * day : TEXT <<PK>>
  --
  * start_time : TEXT
  * end_time : TEXT
  * break_minutes : INTEGER
  * legal_holiday : INTEGER
}
employee ||--o{ work_record : employee_id
@enduml
```

- 主キーは（`employee_id`, `day`）で、1 人の社員の 1 日に記録は 1 つです。労働時間・深夜の時間・時間外は、列にありません。どれも時刻と規則から求める値です
- `legal_holiday` は、記録の側に持っています。どの日が法定休日かは、会社が決めます

## 16.7 規則で言うと

1. **いくつもの規則を同時に守るなら、規則ごとに違反の一覧を返す関数を書き、つなげる。** 最初の違反で止めない
2. **規則に反したことは結果（一覧）で返し、判定できない入力だけを例外にする。** 呼ぶ側が、すべての違反を見て直し方を決められる
3. **表で決まる規則は、表を定数にして引く。** 式に直さない。法律の表と 1 対 1 で見比べられる
4. **表には事実（時刻）を持ち、規則で決まる値（時間外）は持たない。** 規則が変わっても、表を直さずに済む

| 混同しやすい点 | モデルの違い |
| :--- | :--- |
| 月 45 時間と月 100 時間未満 | 45 時間は時間外だけ、100 時間は時間外 ＋ 休日労働。100 時間は「未満」でちょうどが違反 |
| 年 360 時間と年 720 時間 | 特別条項がないか、あるか |
| 平均 80 時間 | 2〜6 か月の **どの** 連続した区切りでも。直近の 2 か月だけではない |
| 就業規則と労働協約 | 使用者が作るものと、労働組合と使用者が結ぶもの。就業規則は労働協約に反してはならない |

**このモデルが成り立たない場面**: `check_overtime` は、渡した月を 1 年の 1 か月目から順に並べたものとして扱います。実際の平均 80 時間は、協定の対象期間をまたいで前の月とも合わせて判定します。年次有給休暇の出勤率の計算（休業や育児休業の期間の扱い）や、付与の基準日をそろえる仕組みも、モデルにしていません。効力の順の判定は、1 つの数で表せる労働条件だけを扱います。

## 16.8 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、36 協定の 4 つの上限の規則と、特別条項の有無でどれを使うかを書いてください |
| 生成 | 年次有給休暇の日数と、その年に取った日数を受け取り、時季指定の義務に反しているかを `Violation` の一覧で返す関数 `check_designation(days, taken) -> list[Violation]` を、テストから書いてください |
| 交互 | 第 15 章の `has_enough_break` は真偽値を返しました。勤務の記録の一覧から、休憩が足りない日を `Violation` の一覧で返すなら、どう書きますか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 月 45 時間と年 360 時間は特別条項がないとき、年 720 時間と「月 45 時間を超えるのは年 6 回まで」は特別条項があるとき、月 100 時間未満と 2〜6 か月の平均 80 時間はどちらでもです。

    **生成**: 10 日以上を与えた人だけが対象です。`must_designate_five_days` を使います。

    ```python
    def check_designation(days: int, taken: int) -> list[Violation]:
        if must_designate_five_days(days) and taken < 5:
            return [Violation("年 5 日の時季指定", f"{taken} 日")]
        return []


    def test_10日以上与えた人が5日取っていなければ違反() -> None:
        assert check_designation(10, 4) == [Violation("年 5 日の時季指定", "4 日")]
        assert check_designation(10, 5) == []
        assert check_designation(9, 0) == []
    ```

    **交互**: 判定は `has_enough_break` のまま使い、足りない記録ごとに `Violation("休憩", f"{record.day}: {record.break_minutes} 分")` を作る内包表記にします。判定（仕様）と報告（違反の一覧）を分けておくと、判定を変えずに報告の形を選べます。


## 16.9 振り返り

- 予想の 1 つ目で、平均を直近の 2 か月だけで判定しませんでしたか。区切りのすべてを調べると、二重の繰り返しになります
- 予想の ER 図で、労働時間や時間外を列にしませんでしたか。規則で決まる値は、時刻から求めます

## 16.10 到達チェック（第 4 部）

第 15・16 章の内容を、**本文を見ずに、白紙に** 書き出してください。書けなかった項目の章に戻ります。

| 書き出す項目 | 戻る章 |
| :--- | :--- |
| 休憩の規則と、境界値のテストの 4 つの値 | 第 15 章 |
| 1 日の勤務の判定（休憩・法定休日・時間外）の流れを、アクティビティ図で **描く** | 第 15 章 |
| 割増賃金の 4 つの率と、深夜の重ね方。月 60 時間を超えた分の計算 | 第 15 章 |
| 法律の数値を、既定値つきの引数にする理由。`Decimal` を使う理由 | 第 15 章 |
| 36 協定の 4 つの上限と、特別条項の有無での違い | 第 16 章 |
| 違反を一覧で返す理由と、例外にする入力 | 第 16 章 |
| 年次有給休暇の通常の表と、比例付与の条件 | 第 16 章 |
| 効力の順と、下の決まりが上の基準を下回るときの扱い | 第 16 章 |
| 社員と勤務の記録の表を、ER 図で **描く**。列に持たない値 | 第 16 章 |

## 16.11 まとめ

- 36 協定の上限を、規則ごとに違反の一覧を返す関数にし、つなげて判定した
- 年次有給休暇の日数を表で引き、効力の順を列挙型の並びで判定した
- 勤務の記録を時刻のまま表に持ち、第 15 章の規則で 1 か月の時間外を集計して、上限と照らした

第 5 部では、マーケティングに進みます。第 17 章では、顧客と購買の表を、`GROUP BY` と `CASE` で分析します。

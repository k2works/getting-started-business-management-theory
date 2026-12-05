---
type: Article
title: "第 15 章: 仕様と境界値（労働時間と割増賃金）"
description: "労働時間・休憩・割増賃金の規則を、判定の関数（仕様）として書き、規則の数値のちょうど境目を境界値のテストで確かめる。法律の数値は、既定値つきの引数にして差し替えられるようにする。お金の計算には Decimal を使う。"
tags: [article,business-management-theory-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-05T00:00:00Z }
---

# 第 15 章: 仕様と境界値（労働時間と割増賃金）

## 15.1 この章の地図

第 4 部では、労働関連法規を扱います。法律の規則は、「6 時間を **超える** と 45 分」「8 時間を超えた分」のように、数値の **境目** で結果が変わります。境目の 1 分の違いで、休憩が足りるかどうか、時間外になるかどうかが変わります。

この章では、規則を、条件を満たすかを答える関数（**仕様**）として書き、規則の数値のちょうど上と下を **境界値** のテストで確かめます。法律の数値は、関数の **既定値つきの引数** にします。法律が改正されたり、会社がより有利な率を決めたりしても、呼ぶ側が値を差し替えられます。

題材は、労働時間・休憩・休日と、割増賃金です。1 日の勤務の記録から、休憩が足りるか、時間外がどれだけかを判定し、1 か月の時間外・休日・深夜の時間から割増の額を計算します。

| 項目 | 内容 |
| :--- | :--- |
| 企業経営理論の題材 | 労働基準法の労働時間（法定労働時間、変形労働時間制）、休憩、休日、賃金の支払の 5 原則、休業手当、割増賃金（時間外・休日・深夜、月 60 時間超） |
| 新しく使う Python | 既定値つきの引数、`decimal.Decimal` と丸め（`ROUND_HALF_UP`） |
| 新しく使うモデリング | 仕様（判定の関数）と境界値、規則の数値を引数にする、アクティビティ図（判定の流れ） |
| 完成形 | `DAILY_LIMIT_MINUTES`・`WEEKLY_LIMIT_MINUTES`・`required_break_minutes`・`WorkRecord`・`has_enough_break`・`daily_overtime_minutes`・`weekly_overtime_minutes`、`MONTHLY_THRESHOLD_MINUTES`・`PremiumRates`・`round_yen`・`premium_pay`。そのテスト |
| ファイル | 実装: `lib/chapter15/working_time.py`・`lib/chapter15/premium.py`／テスト: `test/chapter15/`（自分で書くときは `practice/chapter15/`） |
| 前提 | 第 2 章（値オブジェクトと `__post_init__` の検査）、第 14 章（`datetime.date`） |

この連載は学習用の教材です。法令の数値は、2026 年 12 月 5 日に厚生労働省の資料で確かめたものです。実際の労務の判断には、最新の法令と専門家の確認が要ります。

### 用語とコードの対応

| 企業経営理論の言葉 | 意味 | コードの名前 |
| :--- | :--- | :--- |
| 法定労働時間 | 法律が決める労働時間の上限（1 日 8 時間・1 週 40 時間） | `DAILY_LIMIT_MINUTES`、`WEEKLY_LIMIT_MINUTES` |
| 休憩 | 労働時間の途中に与える、労働から離れる時間 | `required_break_minutes`、`has_enough_break` |
| 時間外労働 | 法定労働時間を超えた労働 | `daily_overtime_minutes`、`weekly_overtime_minutes` |
| 法定休日・休日労働 | 法律が求める休日と、その日の労働 | `WorkRecord.legal_holiday`、`WorkRecord.holiday_minutes` |
| 深夜労働 | 22 時から翌 5 時までの労働 | `WorkRecord.night_minutes` |
| 割増賃金 | 時間外・休日・深夜の労働に、通常の賃金に上乗せして払う賃金 | `PremiumRates`、`premium_pay` |

## 15.2 予想する

1. 9 時に始業し、19 時 30 分に終業しました。途中の休憩は 45 分です。労働時間は何分ですか。休憩は足りていますか
2. 月曜から土曜まで、毎日 7 時間ずつ働きました（日曜が法定休日）。この週の時間外は何時間ですか
3. 時給 2,000 円の人が、ある月に時間外を 61 時間働きました。そのうち 2 時間は深夜でした。通常の賃金に上乗せする割増の分は、いくらですか（率は 15.3 の表の、法律の最低の率とします）
4. **図を描く**: 1 日の勤務の記録から、「休憩が足りるか」と「時間外・休日労働の時間」を判定する流れを、アクティビティ図に描いてください。どの判定を先にしますか

## 15.3 労働時間と賃金の考え方

### 労働時間・休憩・休日

労働基準法は、労働時間の上限（**法定労働時間**）を、休憩を除いて **1 日 8 時間・1 週 40 時間** と決めています（第 32 条）。これを超えて働かせるには、労使の協定（36 協定、第 16 章）が要り、超えた分には割増賃金を払います。

| 規則 | 内容 | 条文 |
| :--- | :--- | :--- |
| 法定労働時間 | 1 日 8 時間、1 週 40 時間 | 第 32 条 |
| 休憩 | 労働時間が 6 時間を **超える** と 45 分以上、8 時間を **超える** と 1 時間以上。労働時間の途中に、一斉に与え、自由に利用させる | 第 34 条 |
| 休日 | 毎週少なくとも 1 日、または 4 週間を通じて 4 日以上 | 第 35 条 |

「超える」は、その数値ちょうどを含みません。労働時間がちょうど 6 時間なら休憩は要らず、6 時間 1 分なら 45 分が要ります。この **境目** を、テストでそのまま確かめます。

法定労働時間を、ある期間の平均で守る仕組みが **変形労働時間制** です。1 か月単位・1 年単位・1 週間単位の非定型的な変形労働時間制と、始業と終業の時刻を労働者が決める **フレックスタイム制** があります。繁忙期に長く、閑散期に短く働けます。この章では、変形労働時間制はモデルにしません。

### 賃金

賃金は、**通貨** で、**直接** 労働者に、その **全額** を、**毎月 1 回以上**、**一定の期日** を定めて払います（**賃金の支払の 5 原則**、第 24 条）。会社の都合で労働者を休ませたときは、平均賃金の 6 割以上の **休業手当** を払います（第 26 条）。

時間外・休日・深夜の労働には、通常の賃金に **割増** を上乗せして払います（第 37 条）。率は、次が最低です。

| 労働 | 割増の率（最低） |
| :--- | :--- |
| 時間外（法定労働時間を超えた分） | 2 割 5 分 |
| 時間外のうち、1 か月 60 時間を超えた分 | 5 割 |
| 休日（法定休日の労働） | 3 割 5 分 |
| 深夜（22 時から翌 5 時まで） | 2 割 5 分 |

深夜の割増は、時間外や休日の割増に **重ねて** 払います。時間外で深夜なら、2 割 5 分 ＋ 2 割 5 分で 5 割です。月 60 時間を超える時間外の 5 割は、中小企業にも 2023 年 4 月 1 日から適用されています。

1 か月の割増の合計に生じた円未満の端数は、50 銭未満を切り捨て、50 銭以上を 1 円に切り上げてよい、とされています。この記事は、この丸め方で 1 か月分を計算します。

出典（2026 年 12 月 5 日に確認）: 厚生労働省の労働基準法の解説と、各都道府県労働局の資料（法定労働時間・休憩・休日・割増賃金・休業手当）。数値と出典は、執筆計画の判断の記録に残しています。

## 15.4 労働時間の仕様

### Red: 休憩と時間外のテストを書く

`practice/chapter15/` を作り、`practice/chapter15/test_working_time.py` に次の内容を書きます。時間は、すべて **分** で持ちます。

<!-- replay: set practice/chapter15/test_working_time.py -->
```python
from datetime import date

from practice.chapter15.working_time import (
    WorkRecord,
    daily_overtime_minutes,
    required_break_minutes,
    weekly_overtime_minutes,
)


def test_6時間までは休憩がいらない() -> None:
    assert required_break_minutes(0) == 0
    assert required_break_minutes(360) == 0


def test_6時間を超えると45分() -> None:
    assert required_break_minutes(361) == 45
    assert required_break_minutes(480) == 45


def test_8時間を超えると1時間() -> None:
    assert required_break_minutes(481) == 60


def test_1日8時間を超えた分が時間外() -> None:
    assert daily_overtime_minutes(WorkRecord(date(2026, 4, 1), 480, 60)) == 0
    assert daily_overtime_minutes(WorkRecord(date(2026, 4, 1), 540, 60)) == 60


def test_法定休日の労働は時間外ではなく休日労働() -> None:
    record = WorkRecord(date(2026, 4, 5), 540, 60, legal_holiday=True)
    assert daily_overtime_minutes(record) == 0
    assert record.holiday_minutes == 540
    assert WorkRecord(date(2026, 4, 1), 540, 60).holiday_minutes == 0


def test_1週40時間を超えた分は1日の時間外と重ねずに数える() -> None:
    # 月〜土に 7 時間ずつ 6 日で 42 時間。1 日の時間外はなく、週の時間外が 2 時間
    week = [WorkRecord(date(2026, 4, d), 420, 60) for d in range(6, 12)]
    assert weekly_overtime_minutes(week) == 120


def test_1日の時間外を除いて週40時間を数える() -> None:
    # 9 時間 × 5 日 = 45 時間。1 日の時間外が 5 時間で、残りは 8 時間 × 5 日 = 40 時間
    week = [WorkRecord(date(2026, 4, d), 540, 60) for d in range(6, 11)]
    assert sum(daily_overtime_minutes(r) for r in week) == 300
    assert weekly_overtime_minutes(week) == 0
```

- 休憩のテストは、規則の数値の **ちょうど** と **1 分上** を並べます（360 と 361、480 と 481）。「超える」を「以上」と書き間違えると、ちょうどの値のテストが落ちます
- 週のテストは 2 つあります。1 日 7 時間 × 6 日は、1 日の時間外がなく、週の時間外が 2 時間です。1 日 9 時間 × 5 日は、1 日の時間外が 5 時間で、それを除くと週 40 時間ちょうどなので、週の時間外はありません。同じ時間を、1 日と 1 週で 2 回数えません

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter15.working_time'
```

### Green: 規則を判定の関数にする

`practice/chapter15/working_time.py` を作ります。

<!-- replay: set practice/chapter15/working_time.py -->
```python
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date

DAILY_LIMIT_MINUTES = 8 * 60
WEEKLY_LIMIT_MINUTES = 40 * 60


def required_break_minutes(worked_minutes: int) -> int:
    """休憩の最低の長さ。6 時間を超えると 45 分、8 時間を超えると 1 時間。"""
    if worked_minutes < 0:
        raise ValueError("労働時間は 0 分以上でなければならない")
    if worked_minutes > 8 * 60:
        return 60
    if worked_minutes > 6 * 60:
        return 45
    return 0


@dataclass(frozen=True)
class WorkRecord:
    """勤務の記録"""

    day: date
    worked_minutes: int
    break_minutes: int
    night_minutes: int = 0
    legal_holiday: bool = False

    def __post_init__(self) -> None:
        if self.night_minutes > self.worked_minutes:
            raise ValueError("深夜の時間は労働時間を超えない")

    @property
    def holiday_minutes(self) -> int:
        """法定休日の労働の時間。法定休日でなければ 0。"""
        return self.worked_minutes if self.legal_holiday else 0


def has_enough_break(record: WorkRecord) -> bool:
    return record.break_minutes >= required_break_minutes(record.worked_minutes)


def daily_overtime_minutes(record: WorkRecord) -> int:
    """1 日 8 時間を超えた時間。法定休日の労働は、時間外ではなく休日労働。"""
    if record.legal_holiday:
        return 0
    return max(0, record.worked_minutes - DAILY_LIMIT_MINUTES)


def weekly_overtime_minutes(week: Sequence[WorkRecord]) -> int:
    """1 週 40 時間を超えた時間。1 日の時間外と法定休日の労働は除いて数える。"""
    within_daily = sum(
        min(r.worked_minutes, DAILY_LIMIT_MINUTES) for r in week if not r.legal_holiday
    )
    return max(0, within_daily - WEEKLY_LIMIT_MINUTES)
```

<!-- replay: run -->
```text
7 passed
```

- `required_break_minutes` は、15.3 の表をそのまま `if` にした関数です。**大きい境目から** 調べます。6 時間の判定を先に書くと、9 時間の労働にも 45 分と答えてしまいます
- `WorkRecord` は、1 日の勤務の記録です。労働時間・休憩・深夜の時間を分で持ちます。`__post_init__` は、深夜の時間が労働時間を超える記録を止めます（第 2 章と同じ、作るときの検査）
- `holiday_minutes` は、法定休日なら労働時間のすべて、そうでなければ 0 です。休日労働は、時間外とは別の率で払うので、別に数えます
- `daily_overtime_minutes` は、法定休日の労働を時間外に数えません。`weekly_overtime_minutes` は、1 日の時間外を除いた分（`min(…, DAILY_LIMIT_MINUTES)`）を週で足し、40 時間を超えた分を返します
- 判定の関数は、どれも `True`・`False` か分を返すだけで、記録を書き換えません。同じ記録に、何度でも、どの順でも使えます

## 15.5 割増賃金の仕様

### Red: 割増賃金のテストを書く

割増賃金は、お金の計算です。`practice/chapter15/test_premium.py` に次の内容を書きます。

<!-- replay: set practice/chapter15/test_premium.py -->
```python
from decimal import Decimal

import pytest

from practice.chapter15.premium import PremiumRates, premium_pay


def test_時間外は2割5分() -> None:
    assert premium_pay(Decimal(2000), overtime_minutes=60) == 500


def test_休日は3割5分で深夜は2割5分を重ねる() -> None:
    assert premium_pay(Decimal(2000), holiday_minutes=60) == 700
    assert premium_pay(Decimal(2000), night_minutes=60) == 500
    assert premium_pay(Decimal(2000), overtime_minutes=60, night_minutes=60) == 1000


def test_月60時間を超えた時間外は5割() -> None:
    assert premium_pay(Decimal(2000), overtime_minutes=3600) == 30000
    assert premium_pay(Decimal(2000), overtime_minutes=3601) == 30017
    assert premium_pay(Decimal(2000), overtime_minutes=3660) == 31000


def test_率は引数で差し替えられる() -> None:
    rates = PremiumRates(overtime=Decimal("0.3"))
    assert premium_pay(Decimal(2000), overtime_minutes=60, rates=rates) == 600


def test_1分単位で計算する() -> None:
    # 2,000 円 × 25% × 1/60 時間 = 8.33… 円
    assert premium_pay(Decimal(2000), overtime_minutes=1) == 8
    # 2 分は 16.66… 円で、50 銭以上なので切り上げる
    assert premium_pay(Decimal(2000), overtime_minutes=2) == 17


def test_法律の最低の率を下回る率は作れない() -> None:
    with pytest.raises(ValueError, match="時間外の率は 0.25 以上"):
        PremiumRates(overtime=Decimal("0.2"))
    with pytest.raises(ValueError, match="休日の率は 0.35 以上"):
        PremiumRates(holiday=Decimal("0.3"))
    with pytest.raises(ValueError, match="深夜の率は 0.25 以上"):
        PremiumRates(night=Decimal("0.2"))
    with pytest.raises(ValueError, match="月 60 時間超の率は 0.5 以上"):
        PremiumRates(over_60_hours=Decimal("0.4"))
    PremiumRates(Decimal("0.25"), Decimal("0.35"), Decimal("0.25"), Decimal("0.5"))
```

- 月 60 時間のテストは、ちょうど 60 時間（3,600 分）と、1 時間上（3,660 分）を並べます。60 時間を超えた 1 時間だけが 5 割です
- `test_率は引数で差し替えられる` は、会社が法律より高い率（3 割）を決めた場合です。`test_法律の最低の率を下回る率は作れない` は、最低を下回る率を止めます
- 2,000 円の 2 割 5 分の 1 分は 8.33… 円です。割り切れない値のテストを、最初から入れます

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter15.premium'
```

### Green: 率を既定値つきの引数にする

`practice/chapter15/premium.py` を作ります。

<!-- replay: set practice/chapter15/premium.py -->
```python
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

MONTHLY_THRESHOLD_MINUTES = 60 * 60


@dataclass(frozen=True)
class PremiumRates:
    """割増賃金の率"""

    overtime: Decimal = Decimal("0.25")
    holiday: Decimal = Decimal("0.35")
    night: Decimal = Decimal("0.25")
    over_60_hours: Decimal = Decimal("0.5")

    def __post_init__(self) -> None:
        minimums = [
            ("時間外", self.overtime, "0.25"),
            ("休日", self.holiday, "0.35"),
            ("深夜", self.night, "0.25"),
            ("月 60 時間超", self.over_60_hours, "0.5"),
        ]
        for name, rate, minimum in minimums:
            if rate < Decimal(minimum):
                raise ValueError(f"{name}の率は {minimum} 以上でなければならない")


def round_yen(amount: Decimal) -> int:
    """円未満は、50 銭未満を切り捨て、50 銭以上を切り上げる。"""
    return int(amount.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def premium_pay(
    hourly_wage: Decimal,
    overtime_minutes: int = 0,
    holiday_minutes: int = 0,
    night_minutes: int = 0,
    rates: PremiumRates = PremiumRates(),
) -> int:
    """1 か月の割増の分（通常の賃金に上乗せする額）。深夜の割増は重ねる。"""
    if min(overtime_minutes, holiday_minutes, night_minutes) < 0:
        raise ValueError("時間は 0 分以上でなければならない")
    normal = min(overtime_minutes, MONTHLY_THRESHOLD_MINUTES)
    over = overtime_minutes - normal
    weighted = (
        normal * rates.overtime
        + over * rates.over_60_hours
        + holiday_minutes * rates.holiday
        + night_minutes * rates.night
    )
    return round_yen(hourly_wage * weighted / 60)
```

<!-- replay: run -->
```text
13 passed
```

- `Decimal` は、10 進数の小数を、誤差なく扱う型です。`float` の `0.1 + 0.2` は `0.30000000000000004` になりますが、`Decimal("0.1") + Decimal("0.2")` は `0.3` です。お金の計算には `Decimal` を使います。文字列から作ると、書いたとおりの値になります
- `round_yen` の `ROUND_HALF_UP` は、0.5 を切り上げる丸めです（Python の組み込みの `round` は、0.5 を偶数の側に丸めるので、`round(100.5)` は 100 です）。`quantize(Decimal(1))` は、1 円の桁にそろえます
- `PremiumRates` の 4 つの率は、既定値が法律の最低の率です。`PremiumRates()` と書けば法律の率、`PremiumRates(overtime=Decimal("0.3"))` と書けば時間外だけ 3 割にできます。`__post_init__` で、最低を下回る率を止めます
- `premium_pay` の `rates: PremiumRates = PremiumRates()` が、**既定値つきの引数** です。呼ぶ側が渡さなければ、法律の率を使います。`frozen=True` で変えられない値なので、既定値に 1 つのインスタンスを共有しても安全です（第 14 章の `History()` は変えられる値なので、`default_factory` にしました）
- 時間外は、60 時間までと、それを超えた分に分けて、それぞれの率を掛けます。深夜は、時間外かどうかに関係なく、深夜の率を足します（重ねる）。最後に 60 で割って時間にし、時給を掛けて、1 回だけ丸めます。丸めを途中でくり返すと、端数が積み重なります

### Refactor: 完成した実装

完成形 `lib/chapter15/` と見比べてください。完成形のテストは、ここで書いたものに、勤務の記録の検査（作った後で変えられない、深夜の時間が労働時間を超えない、法定休日は週の時間外に数えない、など）と、丸めの境目のテストを足して、次のとおりです。

```bash
uv run pytest test/chapter15
```

```text
21 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter15/answer.py` に保存して、`uv run python -m practice.chapter15.answer` で実行します。

```python
from datetime import date
from decimal import Decimal

from lib.chapter15.premium import premium_pay
from lib.chapter15.working_time import (
    WorkRecord,
    has_enough_break,
    weekly_overtime_minutes,
)

worked = (19 * 60 + 30) - 9 * 60 - 45
print(worked, has_enough_break(WorkRecord(date(2026, 4, 1), worked, 45)))
week = [WorkRecord(date(2026, 4, d), 7 * 60, 60) for d in range(6, 12)]
print(weekly_overtime_minutes(week) / 60)
print(premium_pay(Decimal(2000), overtime_minutes=61 * 60, night_minutes=2 * 60))
```

```text
585 False
2.0
32000
```

- 1 つ目の問い: 10 時間 30 分から休憩 45 分を引いて、585 分（9 時間 45 分）です。8 時間を超えるので 1 時間の休憩が要り、45 分では足りません。「6 時間を超えたら 45 分」だけを思い浮かべると、足りると答えてしまいます
- 2 つ目の問い: 1 日 8 時間を超えた日はありませんが、週 42 時間で、40 時間を超えた 2 時間が時間外です
- 3 つ目の問い: 60 時間 × 2 割 5 分 ＝ 15 時間分、60 時間を超えた 1 時間 × 5 割 ＝ 0.5 時間分、深夜 2 時間 × 2 割 5 分 ＝ 0.5 時間分で、合わせて 16 時間分です。16 × 2,000 ＝ 32,000 円です

判定の流れのアクティビティ図です。予想で描いた図と見比べてください。

<!-- diagram: manual -->
```plantuml
@startuml
title 1 日の勤務の判定（第 15 章）
start
:労働時間 = 終業 − 始業 − 休憩;
if (労働時間 > 8 時間？) then (はい)
  :要る休憩 = 1 時間;
elseif (労働時間 > 6 時間？) then (はい)
  :要る休憩 = 45 分;
else (いいえ)
  :要る休憩 = 0;
endif
if (休憩 ≥ 要る休憩？) then (いいえ)
  :休憩が足りない;
endif
if (法定休日？) then (はい)
  :労働時間のすべてが休日労働;
else (いいえ)
  :8 時間を超えた分が 1 日の時間外;
  :8 時間までの分を、週の合計に足す;
endif
stop
@enduml
```

- 休憩の判定は、大きい境目（8 時間）から調べます。`required_break_minutes` の `if` の順と同じです
- 法定休日の判定は、時間外の判定より先です。法定休日の労働は、何時間働いても、時間外ではなく休日労働です
- 週 40 時間の判定は、1 日の記録だけではできません。週の記録がそろってから `weekly_overtime_minutes` で判定します

勤務の記録と率のクラス図は、実装から **生成した** ものです。

<!-- diagram: ch15-working-time -->
```plantuml
@startuml
title 勤務の記録と割増賃金の率（第 15 章）
hide empty members
class "WorkRecord「勤務の記録」" as WorkRecord {
  + day: date
  + worked_minutes: int
  + break_minutes: int
  + night_minutes: int
  + legal_holiday: bool
  + / holiday_minutes: int
}
class "PremiumRates「割増賃金の率」" as PremiumRates {
  + overtime: Decimal
  + holiday: Decimal
  + night: Decimal
  + over_60_hours: Decimal
}
@enduml
```

- `holiday_minutes` の `/` は、ほかの属性から求める導出属性の印です。表に列として持たず、`legal_holiday` と `worked_minutes` から求めます
- 判定の関数（`required_break_minutes` など）は、クラスの外の関数なので、図に出ません。仕様は、データ（`WorkRecord`）と判定（関数）を分けて書いています

## 15.6 規則で言うと

1. **法律の規則は、判定の関数（仕様）として書き、境目のちょうどと 1 つ上をテストする。** 「超える」「以上」「未満」の違いが、境目のテストで分かれる
2. **法律の数値は、既定値つきの引数にする。** 呼ぶ側が渡さなければ法律の値、会社の決まりがあれば差し替える。最低を下回る値は、作るときに止める
3. **お金は `Decimal` で計算し、丸めは最後に 1 回だけする。** 丸め方（四捨五入・切り捨て）も規則の一部として、関数の名前とテストに書く

| 混同しやすい点 | モデルの違い |
| :--- | :--- |
| 「6 時間を超える」と「6 時間以上」 | `> 360` と `>= 360`。ちょうど 360 分の結果が違う |
| 時間外労働と休日労働 | 法定休日の労働は時間外に数えず、`holiday_minutes` として別の率を掛ける |
| 法定休日と所定休日 | 法律が求める休日（`legal_holiday`）と、会社が決めた休日。所定休日（例: 土曜）の労働は、週 40 時間を超えた分が時間外 |
| 深夜の割増と時間外の割増 | 深夜は時間帯、時間外は長さ。重なれば両方を足す |

**このモデルが成り立たない場面**: この章の 1 週は、記録の並びをそのまま 1 週として数えます。実際には、就業規則で決めた週の始まり（決めなければ日曜）で区切ります。変形労働時間制やフレックスタイム制では、1 日 8 時間・1 週 40 時間の代わりに、期間の平均で判定します。管理監督者には、労働時間・休憩・休日の規則が適用されません（深夜の割増は適用されます）。

## 15.7 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、`required_break_minutes` と、そのテストの 4 つの値（境目のちょうどと 1 分上）を書いてください |
| 生成 | 始業と終業の時刻（0 時からの分）から、深夜（22 時〜翌 5 時）に当たる分を求める関数 `night_minutes(start, end) -> int` を、テストから書いてください。日をまたがない勤務だけを考えます |
| 交互 | 第 13 章では、リーダーシップの選び方を、関数を値として渡して差し替えました。この章では、率を値（`PremiumRates`）として渡して差し替えました。関数を渡すほうがよいのは、どんなときですか |
| 図 | 15.4 の 2 つの週のテスト（7 時間 × 6 日、9 時間 × 5 日）を、1 日の時間外と週の時間外に分ける流れとして、アクティビティ図に描いてください |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 360 → 0、361 → 45、480 → 45、481 → 60 です。`if` は 8 時間から先に書きます。

    **生成**: 深夜の 2 つの区間（0 時〜5 時、22 時〜24 時）と、勤務の区間の重なりを足します。第 16 章の `lib/chapter16/work_log.py` に同じ関数があります。

    ```python
    NIGHTS = [(0, 5 * 60), (22 * 60, 24 * 60)]


    def night_minutes(start: int, end: int) -> int:
        return sum(max(0, min(end, to) - max(start, since)) for since, to in NIGHTS)


    def test_深夜は22時から5時まで() -> None:
        assert night_minutes(9 * 60, 18 * 60) == 0
        assert night_minutes(9 * 60, 23 * 60) == 60
        assert night_minutes(4 * 60, 9 * 60) == 60
    ```

    **交互**: 率は数だけが変わり、計算の形は変わりません。値を渡せば足ります。計算の **形** そのものが変わる（例: 会社ごとに、月 60 時間超の数え方や、深夜の重ね方が違う）なら、関数（方針）を渡します。変わる部分が値か手順かで選びます。

    **図**: 1 日ごとに「8 時間を超えた分を時間外に、8 時間までの分を週の合計に」と分け、週の終わりに「合計 − 40 時間」を時間外に足す、2 段の流れになります。7 時間 × 6 日は 2 段目だけ、9 時間 × 5 日は 1 段目だけが時間外を生みます。

## 15.8 振り返り

- 予想の 1 つ目で、「6 時間を超えたら 45 分」だけを使いませんでしたか。複数の境目がある規則は、大きい境目から調べます
- 予想の図で、法定休日の判定を、時間外の判定の後に置きませんでしたか。法定休日の 9 時間を、1 時間の時間外と 8 時間の休日労働に分けてしまいます

## 15.9 まとめ

- 休憩・時間外・休日労働の規則を、判定の関数として書き、境目のちょうどと 1 分上をテストした
- 割増の率を、法律の最低の率を既定値にした `PremiumRates` にし、引数で差し替えられるようにした
- お金を `Decimal` で計算し、50 銭以上を切り上げる丸めを、最後に 1 回だけした

第 16 章では、36 協定の上限のように、いくつもの規則を組み合わせて判定し、違反を一覧で報告します。勤務の記録を表に入れ、1 か月の時間外を集計します。

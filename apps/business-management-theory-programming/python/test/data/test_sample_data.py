from datetime import date
from itertools import pairwise

from lib.chapter07.industry import connect, load_sample
from lib.chapter11.org_table import (
    connect_organization,
    headcount,
    load_organization_sample,
    subtree,
)
from lib.chapter14.history_table import connect_history, load_history_sample
from lib.chapter16.work_log import connect_work, load_work_sample
from lib.chapter17.market_table import connect_market, load_market_sample


def test_業界ごとのシェアの合計は100を超えない() -> None:
    connection = connect()
    load_sample(connection)
    totals = connection.execute(
        "SELECT industry_id, SUM(share) FROM market_share GROUP BY industry_id"
    ).fetchall()
    assert totals
    assert all(total <= 100 for _, total in totals)


def test_組織単位の木に循環がなく社員はすべてどこかに属する() -> None:
    connection = connect_organization()
    load_organization_sample(connection)
    units = connection.execute("SELECT COUNT(*) FROM org_unit").fetchone()[0]
    assert len(subtree(connection, "社長")) == units
    assert headcount(connection, "社長") == 15


def test_履歴の行は社員ごとに途切れず重ならない() -> None:
    connection = connect_history()
    load_history_sample(connection)
    for table in ["position_history", "grade_history"]:
        rows = connection.execute(
            f"SELECT employee_id, valid_from, valid_to FROM {table}"
            " ORDER BY employee_id, valid_from"
        ).fetchall()
        for (employee, _, end), (following, start, _) in pairwise(rows):
            assert end == (start if employee == following else None)
        assert rows[-1][2] is None
        employees = {row[0] for row in rows}
        assert employees == set(range(1, 16))


def test_勤務の記録は社員3人の1か月分で法定休日は日曜() -> None:
    connection = connect_work()
    load_work_sample(connection)
    rows = connection.execute("SELECT employee_id, day, legal_holiday FROM work_record")
    days = {
        (employee, date.fromisoformat(day), bool(holiday))
        for employee, day, holiday in rows
    }
    assert {employee for employee, _, _ in days} == {2, 3, 4}
    assert all(day.strftime("%Y-%m") == "2026-11" for _, day, _ in days)
    assert all(holiday == (day.weekday() == 6) for _, day, holiday in days)


def test_顧客は12人で購買40件のどれかで必ず買っている() -> None:
    connection = connect_market()
    load_market_sample(connection)
    customers = connection.execute("SELECT COUNT(*) FROM customer").fetchone()[0]
    purchases = connection.execute("SELECT COUNT(*) FROM purchase").fetchone()[0]
    buyers = connection.execute(
        "SELECT COUNT(DISTINCT customer_id) FROM purchase"
    ).fetchone()[0]
    assert (customers, purchases, buyers) == (12, 40, 12)


def test_購買はRFM分析の基準日より前() -> None:
    # 第 20 章は 2026 年 12 月 1 日を基準日にする。それより後の購買があると日数が負になる
    connection = connect_market()
    load_market_sample(connection)
    last = connection.execute("SELECT MAX(purchased_on) FROM purchase").fetchone()[0]
    assert date.fromisoformat(last) <= date(2026, 12, 1)

from itertools import pairwise

from lib.chapter07.industry import connect, load_sample
from lib.chapter11.org_table import (
    connect_organization,
    headcount,
    load_organization_sample,
    subtree,
)
from lib.chapter14.history_table import connect_history, load_history_sample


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

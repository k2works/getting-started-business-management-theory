from lib.chapter07.industry import connect, load_sample


def test_業界ごとのシェアの合計は100を超えない() -> None:
    connection = connect()
    load_sample(connection)
    totals = connection.execute(
        "SELECT industry_id, SUM(share) FROM market_share GROUP BY industry_id"
    ).fetchall()
    assert totals
    assert all(total <= 100 for _, total in totals)

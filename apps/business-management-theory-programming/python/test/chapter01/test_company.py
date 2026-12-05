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

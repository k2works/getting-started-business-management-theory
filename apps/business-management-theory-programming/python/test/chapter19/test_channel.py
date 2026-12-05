import dataclasses

import pytest

from lib.chapter18.product import ProductClass
from lib.chapter19.channel import (
    ChannelWidth,
    Trader,
    VmsType,
    channel_width,
    direct_channel,
    transaction_count,
    transactions,
    wholesale_channel,
)


def traders(prefix: str, n: int) -> tuple[Trader, ...]:
    return tuple(Trader(f"{prefix}{i}") for i in range(1, n + 1))


def test_卸がなければ取引の数はメーカー数と小売数の積() -> None:
    assert transaction_count(makers=3, retailers=4) == 12
    assert transaction_count(makers=1, retailers=1) == 1


def test_卸が入ると取引の数は卸の数とメーカー数と小売数の和の積() -> None:
    assert transaction_count(makers=3, retailers=4, wholesalers=1) == 7
    assert transaction_count(makers=3, retailers=4, wholesalers=2) == 14


def test_取引の数を数える相手は1以上() -> None:
    with pytest.raises(ValueError, match="1 以上"):
        transaction_count(makers=0, retailers=4)
    with pytest.raises(ValueError, match="1 以上"):
        transaction_count(makers=3, retailers=0)
    with pytest.raises(ValueError, match="0 以上"):
        transaction_count(makers=3, retailers=4, wholesalers=-1)


def test_取引のモデルを数えると式と一致する() -> None:
    makers, retailers = traders("メーカー", 3), traders("小売", 4)
    direct = direct_channel(makers, retailers)
    assert transactions(direct) == transaction_count(3, 4)
    wholesaler = wholesale_channel(makers, retailers, "卸")
    assert transactions((wholesaler,)) == transaction_count(3, 4, 1)


def test_取引の相手は変えられない() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        Trader("卸").trades_with = ()  # type: ignore[misc]


def test_製品の分類に合うチャネルの幅() -> None:
    assert channel_width(ProductClass.CONVENIENCE) is ChannelWidth.INTENSIVE
    assert channel_width(ProductClass.SHOPPING) is ChannelWidth.SELECTIVE
    assert channel_width(ProductClass.SPECIALTY) is ChannelWidth.EXCLUSIVE


def test_VMSは管理型契約型企業型の順に統制が強い() -> None:
    assert sorted(VmsType, key=lambda vms: vms.control) == [
        VmsType.ADMINISTERED,
        VmsType.CONTRACTUAL,
        VmsType.CORPORATE,
    ]
    assert VmsType.CORPORATE.stronger_than(VmsType.CONTRACTUAL)
    assert VmsType.CONTRACTUAL.stronger_than(VmsType.ADMINISTERED)
    assert not VmsType.ADMINISTERED.stronger_than(VmsType.ADMINISTERED)

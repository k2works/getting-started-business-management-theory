"""第 19 章のノートブックの図（図の中の文字は英語）。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter19.channel import transaction_count
from lib.chapter19.price import revenue_ratio

CUTS = range(0, 51)


def plot_price_cut(price_cut_percent: int, elasticity: float) -> Figure:
    """値下げ幅（%）ごとの売上の倍率と、いまの値下げ幅の点。"""
    figure, ax = plt.subplots(figsize=(6, 4))
    ratios = [revenue_ratio(cut / 100, elasticity) for cut in CUTS]
    ax.plot(list(CUTS), ratios, label="revenue")
    now = revenue_ratio(price_cut_percent / 100, elasticity)
    ax.scatter([price_cut_percent], [now], zorder=3)
    ax.axhline(1.0, color="gray", linewidth=0.8)
    ax.set_xlabel("price cut (%)")
    ax.set_ylabel("revenue after / before")
    ax.set_title(
        f"E = {elasticity:.1f}: revenue x{now:.2f} at {price_cut_percent}% cut"
    )
    return figure


def plot_transactions(makers: int, retailers: int, wholesalers: int) -> Figure:
    """メーカーと小売が直接取引する数と、卸を通したときの数。"""
    figure, ax = plt.subplots(figsize=(6, 4))
    direct = transaction_count(makers, retailers)
    wholesale = transaction_count(makers, retailers, wholesalers)
    ax.bar(["direct", "via wholesalers"], [direct, wholesale])
    ax.set_ylabel("transactions")
    ax.set_title(
        f"{makers} makers, {retailers} retailers, {wholesalers} wholesalers: "
        f"{direct} -> {wholesale}"
    )
    return figure

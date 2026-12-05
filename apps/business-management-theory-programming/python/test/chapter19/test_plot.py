import matplotlib.pyplot as plt
import numpy as np
import pytest
from matplotlib.patches import Rectangle

from lib.chapter19.plot import plot_price_cut, plot_transactions


def test_値下げの図は売上の倍率を題名に出す() -> None:
    figure = plot_price_cut(10, 3.0)
    title = figure.axes[0].get_title()
    assert "E = 3.0" in title
    assert "x1.17" in title
    plt.close(figure)


def test_値下げの図は0から50パーセントまでの線を描く() -> None:
    figure = plot_price_cut(20, 1.0)
    line = figure.axes[0].lines[0]
    xs = np.asarray(line.get_xdata())
    assert (xs[0], xs[-1]) == (0, 50)
    ys = np.asarray(line.get_ydata())
    assert ys[0] == pytest.approx(1.0)
    assert ys[20] == pytest.approx(0.96)
    # いまの値下げ幅の点と、1 倍の基準の線
    point = np.asarray(figure.axes[0].collections[0].get_offsets())[0]
    assert list(point) == pytest.approx([20, 0.96])
    assert np.asarray(figure.axes[0].lines[1].get_ydata())[0] == 1.0
    plt.close(figure)


def test_取引の数の図は卸を通す前と後を並べる() -> None:
    figure = plot_transactions(3, 5, 1)
    heights = [
        patch.get_height()
        for patch in figure.axes[0].patches
        if isinstance(patch, Rectangle)
    ]
    assert heights == [15, 8]
    assert "15 -> 8" in figure.axes[0].get_title()
    plt.close(figure)

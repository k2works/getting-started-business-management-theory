"""図の中の文字の規則。

日本語フォントがない環境（CI の Linux など）では、日本語が四角の記号になる。
そこで、図の中の文字は英語（ASCII）にして、日本語の説明は記事とノートブックに書く。
スライダーの図は、test/sliders/test_interactions.py が、この規則で確かめる。
"""

import matplotlib.pyplot as plt
import pytest

from tools.figure_text import non_ascii_texts


@pytest.mark.filterwarnings("ignore:Glyph:UserWarning")
def test_規則は日本語の文字を見つける() -> None:
    figure, ax = plt.subplots()
    ax.set_title("価格弾力性")
    assert non_ascii_texts(figure) == ["価格弾力性"]
    plt.close(figure)


def test_規則はASCIIとマイナス記号を許す() -> None:
    figure, ax = plt.subplots()
    ax.set_title("Revenue −10%")
    assert non_ascii_texts(figure) == []
    plt.close(figure)

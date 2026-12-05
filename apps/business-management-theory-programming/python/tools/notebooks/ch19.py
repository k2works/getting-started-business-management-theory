"""第 19 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter19.plot import plot_price_cut, plot_transactions
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import FloatRange, Interaction, IntRange, NotebookSpec

NAME = "ch19_price_and_channel"

PRICE_CUT = Interaction(
    plot_price_cut,
    {
        "price_cut_percent": IntRange(0, 50, 5, "値下げ幅（%）"),
        "elasticity": FloatRange(0.0, 3.0, 0.1, "価格弾力性 E"),
    },
)

TRANSACTIONS = Interaction(
    plot_transactions,
    {
        "makers": IntRange(1, 10, 1, "メーカーの数"),
        "retailers": IntRange(1, 20, 1, "小売の数"),
        "wholesalers": IntRange(1, 3, 1, "卸の数"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(19, "関係の数とチャネル", "19-counting-relations-and-channels"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
price_cut_percent = 10  # 値下げ幅（%）。0 から 50 まで、5 刻み
elasticity = 1.5        # 需要の価格弾力性 E。0.0 から 3.0 まで、0.1 刻み
makers = 3              # メーカーの数。1 から 10 まで
retailers = 5           # 小売の数。1 から 20 まで
wholesalers = 1         # 卸の数。1 から 3 まで
""",
            parameters=True,
        ),
        markdown("## 値下げで売上はどう変わるか"),
        code(
            """
from lib.chapter19.price import revenue_ratio

ratio = revenue_ratio(price_cut_percent / 100, elasticity)
print(f"{price_cut_percent}% 値下げ、E = {elasticity}: 売上は {ratio:.3f} 倍")
"""
        ),
        markdown("## 卸を通すと取引の数はどう変わるか"),
        code(
            """
from lib.chapter19.channel import transaction_count

direct = transaction_count(makers, retailers)
via = transaction_count(makers, retailers, wholesalers)
print(f"直接: {direct} 本、卸を通す: {via} 本")
"""
        ),
        markdown(
            "## スライダーで動かす\n\n"
            "値下げ幅と弾力性のつまみを動かして、売上の倍率の線と点の動きを見ます。"
            "題名の `x` のあとの数が、値下げの後の売上 ÷ 値下げの前の売上です。"
        ),
        PRICE_CUT.cell(),
        markdown(
            "メーカー・小売・卸の数のつまみを動かして、直接の取引（左）と、"
            "卸を通した取引（右）の本数を比べます。"
        ),
        TRANSACTIONS.cell(),
        markdown(
            """
## 試してみよう

- 初期値（10% 値下げ、E 1.5）では、売上は 1.035 倍です
- E を 1.0 にすると、どの値下げ幅でも売上は 1 倍を下回ります（10% で 0.990 倍）
- E を 0.5 にすると、10% の値下げで売上は 0.945 倍に減ります
- E を 3.0 にすると、30% の値下げで 1.330 倍、50% では 1.250 倍で、下げすぎると増え方が戻ります
- 初期値（メーカー 3、小売 5、卸 1）では、取引は 15 本から 8 本に減ります
- メーカー 10、小売 20 では 200 本が 30 本になり、数が多いほど卸の効果が大きくなります
- 卸を 3 にすると 24 本で、直接の 15 本より多くなります
"""
        ),
    ]


SPEC = NotebookSpec(cells, (PRICE_CUT, TRANSACTIONS))

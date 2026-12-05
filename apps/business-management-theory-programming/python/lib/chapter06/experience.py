import math


def experience_curve_cost(
    first_unit_cost: float, learning_rate: float, cumulative_units: int
) -> float:
    """累積生産量が 2 倍になるたびに、1 個当たりのコストが習熟率の倍になる。"""
    if not 0 < learning_rate <= 1:
        raise ValueError("習熟率は 0 より大きく 1 以下でなければならない")
    if cumulative_units < 1:
        raise ValueError("累積生産量は 1 以上でなければならない")
    return first_unit_cost * math.pow(cumulative_units, math.log2(learning_rate))

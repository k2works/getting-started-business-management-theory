"""記事に載せる UML の図の登録。名前 -> 実装から生成した PlantUML の本文。

記事では、図の直前に `<!-- diagram: 名前 -->` を置く。図を作り直すときは、
`uv run python -m article_tools.render_diagrams` を実行する（記事の図が置き換わる）。
"""

from article_tools.render_diagrams import class_diagram, object_diagram, state_diagram

from lib.chapter01.company import Company
from lib.chapter02.plan import ManagementPlan, Money, PlanPeriod, Strategy
from lib.chapter03.swot import (
    CrossStrategy,
    SwotAnalysis,
    SwotItem,
    SwotKind,
    ThreeC,
)
from lib.chapter04.vrio import CompetitiveImplication, VrioAssessment
from lib.chapter05.ppm import PPM_TRANSITIONS, PpmCell
from lib.chapter06.portfolio import Business, Domain, Portfolio

# 第 2 章: 架空商事の経営計画（オブジェクト図の例）
PLAN = ManagementPlan(
    philosophy="食の時間を、もっと楽しく",
    vision="家庭の台所の定番になる",
    strategies=(
        Strategy("全社戦略", "調理家電に経営資源を集中する"),
        Strategy("事業戦略", "家庭用調理家電で首位になる"),
    ),
    period=PlanPeriod(start_year=2027, years=3),
    sales_target=Money(9000),
)

# 第 3 章: 架空商事の SWOT 分析（オブジェクト図の例）
SWOT = SwotAnalysis(
    [
        SwotItem(SwotKind.STRENGTH, ThreeC.COMPANY, "調理の技術"),
        SwotItem(SwotKind.WEAKNESS, ThreeC.COMPANY, "家庭での知名度が低い"),
        SwotItem(SwotKind.OPPORTUNITY, ThreeC.CUSTOMER, "家で料理する人が増えた"),
        SwotItem(SwotKind.THREAT, ThreeC.COMPETITOR, "海外の安い製品"),
    ]
)

DIAGRAMS: dict[str, str] = {
    "ch01-company": class_diagram([Company], title="企業（第 1 章）"),
    "ch02-plan": class_diagram(
        [ManagementPlan, Strategy, PlanPeriod, Money], title="経営計画（第 2 章）"
    ),
    "ch02-plan-objects": object_diagram(PLAN, title="架空商事の経営計画（第 2 章）"),
    "ch03-swot": class_diagram(
        [SwotAnalysis, SwotItem, SwotKind, ThreeC, CrossStrategy],
        title="SWOT 分析（第 3 章）",
    ),
    "ch03-swot-objects": object_diagram(SWOT, title="架空商事の SWOT 分析（第 3 章）"),
    "ch04-vrio": class_diagram(
        [VrioAssessment, CompetitiveImplication], title="VRIO 分析（第 4 章）"
    ),
    "ch05-ppm-transitions": state_diagram(
        PPM_TRANSITIONS,
        title="PPM のセルの移り変わり（第 5 章）",
        initial=PpmCell.QUESTION_MARK,
    ),
    "ch06-portfolio": class_diagram(
        [Portfolio, Business, Domain],
        title="事業ポートフォリオ（第 6 章）",
        boundary=("事業ポートフォリオの集約", [Portfolio, Business, Domain]),
    ),
}

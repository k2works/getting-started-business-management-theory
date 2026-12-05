"""記事に載せる UML の図の登録。名前 -> 実装から生成した PlantUML の本文。

記事では、図の直前に `<!-- diagram: 名前 -->` を置く。図を作り直すときは、
`uv run python -m article_tools.render_diagrams` を実行する（記事の図が置き換わる）。
"""

import sqlite3

from article_tools.render_diagrams import (
    class_diagram,
    er_diagram,
    object_diagram,
    state_diagram,
)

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
from lib.chapter07.industry import SCHEMA
from lib.chapter08.repository import (
    Industry,
    IndustryRepository,
    InMemoryIndustryRepository,
    MarketShare,
    SqliteIndustryRepository,
)
from lib.chapter09.value_chain import SHEET_SCHEMA, VALUE_CHAIN_SCHEMA
from lib.chapter10.architecture import (
    ARCHITECTURE_SCHEMA,
    ArchitectureType,
    Component,
    Connection,
    Interface,
    Product,
)
from lib.chapter10.innovation import AU_TRANSITIONS, AuPhase


def _schema(sql: str) -> sqlite3.Connection:
    """スキーマだけを入れた、メモリ上のデータベース。"""
    connection = sqlite3.connect(":memory:")
    connection.executescript(sql)
    return connection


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
    "ch07-industry": er_diagram(
        _schema(SCHEMA),
        ["industry", "company", "market_share"],
        title="業界と企業と市場シェア（第 7 章）",
    ),
    "ch08-repository": class_diagram(
        [
            Industry,
            MarketShare,
            IndustryRepository,
            InMemoryIndustryRepository,
            SqliteIndustryRepository,
        ],
        title="業界とリポジトリ（第 8 章）",
    ),
    "ch09-sheet": er_diagram(
        _schema(SHEET_SCHEMA),
        ["activity_cost_sheet"],
        title="正規化の前（第 9 章）",
    ),
    "ch09-value-chain": er_diagram(
        _schema(VALUE_CHAIN_SCHEMA),
        ["business", "activity", "activity_cost"],
        title="正規化の後（第 9 章）",
    ),
    "ch10-architecture": class_diagram(
        [Product, Connection, Component, Interface, ArchitectureType],
        title="製品アーキテクチャ（第 10 章）",
    ),
    "ch10-architecture-er": er_diagram(
        _schema(ARCHITECTURE_SCHEMA),
        ["component", "interface", "connection"],
        title="部品のつながりの表（第 10 章）",
    ),
    "ch10-au-model": state_diagram(
        AU_TRANSITIONS, title="A-U モデルの段階（第 10 章）", initial=AuPhase.FLUID
    ),
}

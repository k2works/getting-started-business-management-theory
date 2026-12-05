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
from lib.chapter11.org_table import (
    ORG_SCHEMA,
    connect_organization,
    load_organization_sample,
    load_tree,
)
from lib.chapter11.organization import OrgUnit, UnitKind
from lib.chapter12.change import (
    CHANGE_TRANSITIONS,
    LIFECYCLE_TRANSITIONS,
    ChangePhase,
    LifecycleStage,
)
from lib.chapter13.leadership import (
    Favorableness,
    Leader,
    LeadershipStyle,
    Maturity,
    Situation,
)
from lib.chapter14.history import Employee, Entry, History, Period
from lib.chapter14.history_table import HISTORY_SCHEMA
from lib.chapter15.premium import PremiumRates
from lib.chapter15.working_time import WorkRecord
from lib.chapter16.overtime_limit import MonthlyHours, OvertimeLimit, Violation
from lib.chapter16.work_log import WORK_SCHEMA
from lib.chapter17.consumer import DECISION_TRANSITIONS, DecisionStage
from lib.chapter17.market_table import MARKET_SCHEMA
from lib.chapter18.product import (
    PLC_TRANSITIONS,
    PlcStage,
    ProductClass,
    ProductItem,
    ProductMix,
    StagePolicy,
)
from lib.chapter19.channel import Trader, VmsType, wholesale_channel
from lib.chapter20.rfm import RfmScore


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


# 第 19 章: メーカー 3 社と小売 3 店が、卸 1 社を通して取引する（オブジェクト図の例）
WHOLESALE = wholesale_channel(
    tuple(Trader(f"メーカー{n}") for n in "ABC"),
    tuple(Trader(f"小売{n}") for n in "XYZ"),
    "卸",
)

# 第 20 章: 連載で作ったテーブル（章ごとのスキーマを 1 つのデータベースに入れる）
SERIES_SCHEMA = (
    SCHEMA + VALUE_CHAIN_SCHEMA + ORG_SCHEMA + HISTORY_SCHEMA + WORK_SCHEMA
) + MARKET_SCHEMA


def _organization_tree() -> OrgUnit:
    """共通データ（組織単位）から組み立てた、事業部の木（第 11 章）。"""
    connection = connect_organization()
    load_organization_sample(connection)
    return load_tree(connection, "調理家電事業部")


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
    "ch11-org-unit": class_diagram([OrgUnit, UnitKind], title="組織単位（第 11 章）"),
    "ch11-org-objects": object_diagram(
        _organization_tree(), title="調理家電事業部の組織図（第 11 章）"
    ),
    "ch11-org-er": er_diagram(
        _schema(ORG_SCHEMA),
        ["org_unit", "employee"],
        title="組織単位と社員の表（第 11 章）",
    ),
    "ch12-lifecycle": state_diagram(
        LIFECYCLE_TRANSITIONS,
        title="組織のライフサイクル（第 12 章）",
        initial=LifecycleStage.ENTREPRENEURIAL,
    ),
    "ch12-change": state_diagram(
        CHANGE_TRANSITIONS,
        title="組織変革の 3 段階（第 12 章）",
        initial=ChangePhase.UNFREEZING,
    ),
    "ch13-leadership": class_diagram(
        [Leader, Situation, LeadershipStyle, Favorableness, Maturity],
        title="リーダーシップの状況モデル（第 13 章）",
    ),
    "ch14-history": class_diagram(
        [Employee, History, Entry, Period],
        title="昇進と昇格の履歴（第 14 章）",
    ),
    "ch14-history-er": er_diagram(
        _schema(ORG_SCHEMA + HISTORY_SCHEMA),
        ["employee", "position_history"],
        title="職位の履歴の表（第 14 章）",
    ),
    "ch15-working-time": class_diagram(
        [WorkRecord, PremiumRates],
        title="勤務の記録と割増賃金の率（第 15 章）",
    ),
    "ch16-overtime-limit": class_diagram(
        [OvertimeLimit, MonthlyHours, Violation],
        title="時間外労働の上限と違反（第 16 章）",
    ),
    "ch16-work-er": er_diagram(
        _schema(ORG_SCHEMA + WORK_SCHEMA),
        ["employee", "work_record"],
        title="勤務の記録の表（第 16 章）",
    ),
    "ch17-decision": state_diagram(
        DECISION_TRANSITIONS,
        title="購買意思決定プロセス（第 17 章）",
        initial=DecisionStage.NEED_RECOGNITION,
    ),
    "ch17-market-er": er_diagram(
        _schema(MARKET_SCHEMA),
        ["customer", "product", "purchase"],
        title="顧客と製品と購買の表（第 17 章）",
    ),
    "ch18-product": class_diagram(
        [ProductMix, ProductItem, ProductClass, StagePolicy],
        title="プロダクト・ミックスと段階別の方針（第 18 章）",
    ),
    "ch18-plc": state_diagram(
        PLC_TRANSITIONS,
        title="製品ライフサイクル（第 18 章）",
        initial=PlcStage.INTRODUCTION,
    ),
    "ch19-channel": class_diagram(
        [Trader, VmsType], title="取引の相手と VMS（第 19 章）"
    ),
    "ch19-wholesale-objects": object_diagram(
        WHOLESALE, title="卸を通した取引（第 19 章）"
    ),
    "ch20-rfm": class_diagram([RfmScore], title="RFM の点数（第 20 章）"),
    "ch20-series-er": er_diagram(
        _schema(SERIES_SCHEMA),
        [
            "industry",
            "company",
            "market_share",
            "business",
            "org_unit",
            "employee",
            "position_history",
            "work_record",
            "customer",
            "product",
            "purchase",
        ],
        title="連載で作ったテーブル（第 20 章）",
    ),
}

from dataclasses import dataclass
from enum import Enum
from pathlib import Path

from article_tools.render_diagrams import (
    article_files,
    check_markdown,
    class_diagram,
    find_blocks,
    replace_blocks,
    term_of,
    type_name,
)


class Kind(Enum):
    """区分"""

    STRENGTH = "強み"
    WEAKNESS = "弱み"


@dataclass(frozen=True)
class Item:
    """項目

    説明の 2 行目は、図に出さない。
    """

    text: str
    kind: Kind


@dataclass
class Board:
    """一覧"""

    name: str
    items: list[Item]
    leader: Item | None
    owner: Item
    score: int | None = None

    def total(self, weight: float) -> int:
        """合計"""
        return len(self.items)

    @property
    def size(self) -> int:
        return len(self.items)

    def _hidden(self) -> None:
        pass


class NoDoc:
    pass


@dataclass
class Odd:
    """多重度を付けない型"""

    backups: list[Item] | None
    either: Item | Kind | None
    empty: tuple[()]
    pair: tuple[Item, ...]
    bare = property()


def test_型の名前は書いたとおりに表す() -> None:
    assert type_name(int) == "int"
    assert type_name(list[Item]) == "list[Item]"
    assert type_name(Item | None) == "Item | None"
    assert type_name(dict[str, int]) == "dict[str, int]"
    assert type_name(type(None)) == "None"
    assert type_name(tuple[Item, ...]) == "tuple[Item, ...]"


def test_理論の用語はdocstringの1行目() -> None:
    assert term_of(Item) == "項目"
    assert term_of(NoDoc) == ""


def test_dataclassは属性と公開の操作と導出属性をクラスにする() -> None:
    text = class_diagram([Board], title="一覧の図")
    assert text.startswith("@startuml\ntitle 一覧の図\n")
    assert text.endswith("@enduml\n")
    assert 'class "Board「一覧」" as Board {' in text
    assert "  + name: str\n" in text
    assert "  + score: int | None\n" in text
    assert "  + total(weight: float): int\n" in text
    assert "  + / size: int\n" in text
    assert "_hidden" not in text


def test_図にあるクラスを指す属性は関連にし多重度を付ける() -> None:
    text = class_diagram([Board, Item, Kind], title="t")
    assert 'Board --> "*" Item : items\n' in text
    assert 'Board --> "0..1" Item : leader\n' in text
    assert 'Board --> "1" Item : owner\n' in text
    assert 'Item --> "1" Kind : kind\n' in text
    assert "  + items:" not in text
    assert "  + kind:" not in text


def test_図にないクラスを指す属性は属性のまま() -> None:
    text = class_diagram([Board], title="t")
    assert "  + items: list[Item]\n" in text
    assert "  + owner: Item\n" in text


def test_関連にできない型は属性のままにする() -> None:
    text = class_diagram([Odd, Item, Kind], title="t")
    assert "  + backups: list[Item] | None\n" in text
    assert "  + either: Item | Kind | None\n" in text
    assert "  + empty: tuple[]\n" in text
    assert 'Odd --> "*" Item : pair\n' in text
    assert "bare" not in text


def test_列挙型は名前と値を並べる() -> None:
    text = class_diagram([Kind], title="t")
    assert (
        'enum "Kind「区分」" as Kind {\n  STRENGTH「強み」\n  WEAKNESS「弱み」\n}\n'
        in text
    )


def test_用語がないクラスは名前だけを表示する() -> None:
    assert 'class "NoDoc" as NoDoc {\n}\n' in class_diagram([NoDoc], title="t")


ARTICLE = """# 章

## 1.3 予想する

紙に描く。

<!-- diagram: manual -->
```plantuml
@startuml
class 白紙
@enduml
```

## 1.5 プログラミング

<!-- diagram: ch01-company -->
```plantuml
old
```
"""


def test_目印の直後の図を名前と本文で取り出す() -> None:
    blocks = find_blocks(ARTICLE)
    assert [(b.name, b.body) for b in blocks] == [
        ("manual", "@startuml\nclass 白紙\n@enduml\n"),
        ("ch01-company", "old\n"),
    ]


def test_生成した図で記事の図を置き換える() -> None:
    replaced = replace_blocks(ARTICLE, {"ch01-company": "new\n"})
    assert "```plantuml\nnew\n```" in replaced
    assert "class 白紙" in replaced
    assert replace_blocks(replaced, {"ch01-company": "new\n"}) == replaced


def test_記事の図が生成した図と同じなら問題はない() -> None:
    article = replace_blocks(ARTICLE, {"ch01-company": "new\n"})
    assert check_markdown(article, {"ch01-company": "new\n"}) == []


def test_古い図と登録にない名前を報告する() -> None:
    assert check_markdown(ARTICLE, {"ch01-company": "new\n"}) == [
        "図 ch01-company が生成した図と違う（render_diagrams で作り直す）"
    ]
    assert check_markdown(ARTICLE, {}) == ["図 ch01-company は登録にない"]


def test_目印のない図を報告する() -> None:
    article = "```plantuml\n@startuml\n@enduml\n```\n"
    assert check_markdown(article, {}) == [
        "目印のない図: @startuml（<!-- diagram: 名前 --> か manual を付ける）"
    ]


def test_予想する節に生成した図を置くと報告する() -> None:
    article = (
        "## 1.3 予想する\n\n<!-- diagram: ch01-company -->\n"
        "```plantuml\nnew\n```\n\n## 1.4 考え方\n"
    )
    assert check_markdown(article, {"ch01-company": "new\n"}) == [
        "図 ch01-company が予想する節にある（答えを先に見せない）"
    ]


def test_執筆計画は検査の対象にしない(tmp_path: Path) -> None:
    for name in ["01-a.md", "index.md", "outline.md", "how-to-read.md"]:
        (tmp_path / name).write_text("", encoding="utf-8")
    assert [p.name for p in article_files(tmp_path)] == [
        "01-a.md",
        "how-to-read.md",
        "index.md",
    ]

# creating-article — このプロジェクトの実構成

`SKILL.md` の汎用手順を、このリポジトリに当てはめた具体値。食い違うときは、こちらを正とする。

## 連載の一覧

| 連載 | 記事 | 実装 | 計画 |
| :--- | :--- | :--- | :--- |
| 企業経営理論のためのプログラミング入門 | `docs/article/business-management-theory-programming/` | `apps/business-management-theory-programming/python/` | `docs/article/business-management-theory-programming/outline.md` |

## 配置

- 記事: `docs/article/{連載}/` — `outline.md`（計画。サイトに載せない）、`index.md`、`how-to-read.md`、`NN-*.md`
- 実装: `apps/{連載}/python/` — `lib/chapterNN/`、`test/chapterNN/`、`test/tools/`、`tools/`（図の登録 `diagram_registry.py`、抜粋 `article_code_excerpts.json`、記事の手順の再現 `replay_article.py`、解答の前に置く定義 `answer_preludes.json`、ノートブックの定義 `notebooks/chNN.py` と書き出し `build_notebooks.py`）、`notebooks/`（第 19 章のノートブック）、`test/notebooks/`・`test/sliders/`、`practice/`
- 共通の検査ツール: `apps/article-tools/`（手本の `k2works/getting-started-operation-managment` から複製。matplotlib の図の検査を外し、UML の図の生成 `render_diagrams` を足した）
- 計画・報告の置き場: `docs/review/{連載}_review_{日付}.md`（索引 `docs/review/index.md`）、`docs/log.md`
- サイト: `mkdocs.yml` の nav、`docs/article/index.md` の行

## コマンド（連載の `apps/{連載}/python/` で実行）

| 目的 | コマンド |
| :--- | :--- |
| 環境 | `uv sync --locked` |
| 全部 | `uv run tox`（引数なし。`test`・`lint`・`type`・`articles` を順に実行する） |
| テスト + カバレッジ | `uv run tox -e test` |
| lint・型 | `uv run tox -e lint`、`uv run tox -e type` |
| 記事の検査 | `uv run tox -e articles`（`check_articles`・`check_predictions`・`render_diagrams --check`） |
| 図の生成 | `uv run python -m article_tools.render_diagrams`（記事の `<!-- diagram: 名前 -->` の図を、実装から作り直す） |
| ノートブックの書き出し | `uv run python -m tools.build_notebooks`（`tools/notebooks/chNN.py` から `notebooks/` を作り直す。手で編集しない） |
| 変異確認 | `uv run python -m article_tools.mutate lib/chapterNN/xxx.py`（生き残りがあっても終了コードは 0。出力を読む） |
| 記事の手順の再現 | `uv run python -m tools.replay_article ../../../docs/article/{連載}/[0-9][0-9]-*.md` |
| サイトのビルド | リポジトリ直下で `npm run docs:build`。Docker が停止していても成功で終わるので、`site/` の出力で確かめる |

## 章を足すときに触るファイル

1. `lib/chapterNN/`、`test/chapterNN/`（実装とテスト）
2. `tools/diagram_registry.py`（章の図の登録。名前は `chNN-...`）
3. 記事、`tools/article_code_excerpts.json`（途中段階のコード）、必要なら `tools/answer_preludes.json`
4. `index.md` の章の表と公開済みの章の範囲、`how-to-read.md`、`mkdocs.yml` の nav、`docs/article/index.md`

## 規約

- UML の図は PlantUML で書く。図の直前に目印を置く。`<!-- diagram: 名前 -->` は実装から生成する図（手で書き換えない。`render_diagrams` で作り直す）、`<!-- diagram: manual -->` は手で書く図（アクティビティ図、予想の白紙の枠、練習問題の解答の図など）
- 「予想する」で読者にモデルの図を手で描かせ、「予想の答え合わせ」で生成した図を見せて、見比べる観点を書く。**生成した図を「予想する」の節やそれより前に置かない**（`render_diagrams --check` が検査する）
- 登録できる図は 4 種類（`article_tools.render_diagrams`）。`er_diagram(接続, [表…])`（スキーマを読み込んだ SQLite から。表の用語は `CREATE TABLE 名前 (  -- 用語` のコメントに書く）、`class_diagram`（`Protocol` を明示して継承したクラスは実現の矢印になる。`boundary=("名前", [クラス…])` で集約の境界を描き、境界の中どうしの関連を `*--` にする。型引数を持つクラスは `History[T]` と書き、型引数を与えた型への関連には `History[Position]` を添える。図にあるクラスを返す導出属性は `/ 名前` の関連、クラスメソッドは `{static}`、呼び出せるものの型は `Callable[[A], B]` になる）、`object_diagram`（値の組み合わせ。同じインスタンスは 1 つの箱）、`state_diagram`（`{状態: {出来事: 次の状態}}` の遷移表から描く）
- スキーマは章ごとの Python の定数（`SCHEMA` など）に書き、記事の照合の対象にする。共通データは `data/` の CSV に置き、`test/data/` で整合を確かめる
- 履歴（有効期間）は「始まりを含み、終わりを含まない」にそろえる。表では `valid_from`・`valid_to`（`NULL` は続いている行）と、`valid_from <= :day AND (valid_to IS NULL OR :day < valid_to)` の条件にする（第 14 章）
- 章は 700 行以内にする。2 回目以降の同じ形（2 軸の分類・遷移の表）は、`practice/` の手順にせず、完成形を読む形にする。超えたら、途中の段階のコードと図を「学びが変わるところ」だけに絞る
- クラスの docstring の 1 行目は、理論の用語だけを書く（図の `Company「企業」` になる）
- 記事の手順は、記事のコードブロックだけを `practice/` に書いて、各段階の出力を再現して確かめる。記事に `<!-- replay: ... -->` の目印を書く（`tools/replay_article.py`）
- 割り算がある関数は、割り切れない値と 0・1 の境界のテストを最初から入れる。比の比は `Fraction` で計算する（第 19 章）
- 分析のクエリは数・割合までを求め、名前の付いた区分にするのはドメインモデルの関数にする。ほかで使わない区切り（RFM など）は、クエリの名前つき引数にする（第 17・20 章）
- 値が組の列挙型は `__init__(self, label, …)` で属性に分ける。図には `label` が出る
- ノートブックは手本の連載の仕組み（`Interaction` の仕様、スライダーの検査、実行の検査）に従う。図の中の文字は ASCII だけ。記事の「予想の答え合わせ」の後に「ノートブックで試す」を置き、ノートブックのファイル名と起動のコマンドを書く（第 19 章）
- 「予想する」に答えを書かない。図でも答えを見せない
- モデルの実装（`lib/`）は標準ライブラリだけを使う。Jupyter Notebook は、値を動かすと理解が進む章だけで使う（いまは第 19 章だけ。章を足すときは、その Bolt で承認を得る）
- 手元の参照資料（`docs/article/企業経営理論*.md`。市販講座を要約したマインドマップ）は、Git にもサイトにも載せず、記事からリンクしない。計算例の数値と重要度の印も持ち込まない
- 特定の資格試験を前提にした表現を、記事に入れない
- 制度（法令）の記述は一次情報で確認し、確認日を記事に書き、出典を outline の「判断の記録」に残す。法令は e-Gov の API で条文を取得できる。確認できない用語の定義は「この記事の定義」と書く。クラウドの作業環境から e-Gov に接続できないときは、厚生労働省・都道府県労働局の資料で確かめる（第 15・16 章）
- 規則の組み合わせ（法令の上限など）は、規則ごとに違反の一覧（`list[Violation]`）を返す関数をつなげ、例外は判定できない入力だけにする。規則の数値は既定値つきの引数・定数にし、境目のちょうどと 1 つ上をテストする（第 15・16 章）
- 作業ブランチでコミットし、プルリクエストで `main` に反映する。`main` への反映はサイトのデプロイが動き、デプロイは検査（`python-ci.yml`・`article-docs.yml`）の成功を待つ
- コミット: Conventional Commits（日本語）。`feat(business-management-theory-programming)`・`docs(article)`・`ci(python)` を分ける
- CI: `.github/workflows/python-ci.yml`（連載の matrix と `article-tools`）、`article-docs.yml`。連載を足すときは `paths` と matrix に足す
- `article-tools` の変異確認は `mutate` が連載のディレクトリ向けなので、ツールの変更は、深さ 3 以上の一時ディレクトリに複製して、演算子・条件を手で変えて確かめる

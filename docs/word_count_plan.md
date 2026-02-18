# 単語カウントCSV出力スクリプト実装計画（uv前提・TDD版）

## Summary
- 対象ファイル: `data/単語カウント用_APP修正作業英語置き換え作業_ “Quest for ASEANs Autonomy by the Member States”.docx`
- 目的: 本文 + 脚注 + 文末注の単語使用回数を集計し、`word,count` 形式のCSVを出力する。
- 開発方針: テスト駆動開発（Red -> Green -> Refactor）で、まず仕様を失敗テストとして固定してから最小実装を積み上げる。

## 使用ライブラリ
- 外部:
1. `lxml`: WordprocessingML(XML)の安定パース用
2. `pytest`: 単体・結合・CLIテスト実行
- 標準ライブラリ:
1. `zipfile`: `.docx` 展開
2. `collections.Counter`: 頻度集計
3. `csv`: CSV書き出し
4. `re`: トークン正規化・分割
5. `argparse` / `pathlib`: CLIとパス処理
6. `subprocess`: CLI振る舞いテスト

## uv環境構築・実行設計
1. `uv init --python 3.12`
2. `uv add lxml`
3. `uv add --dev pytest`
4. テスト実行: `uv run pytest -q`
5. 本実行: `uv run python scripts/count_words_docx.py --input "<docx_path>" --output "<csv_path>"`

## 実装仕様（決定事項）
1. 入力範囲:
- `word/document.xml`（本文）
- `word/footnotes.xml`（脚注）
- `word/endnotes.xml`（文末注）
2. 抽出方法:
- 各XMLの `w:t` テキストノードを順序通り連結
3. 正規化:
- 小文字化
- 句読点などの記号は除去
- アポストロフィは保持（`don't` を1語として扱う）
- ハイフンは分割（`member-states` -> `member`, `states`）
4. トークン化:
- 正規化後、英数字 + アポストロフィを語として抽出
- 空トークンは除外
5. 集計・並び順:
- `count` 降順、同数時は `word` 昇順
6. CSV出力:
- 列: `word,count`
- 1行目ヘッダあり
- UTF-8（BOMなし）
- 既定出力名: 入力ファイル名ベースで `*_word_counts.csv`

## 公開インターフェース（CLI）
- `--input` (必須): 対象 `.docx`
- `--output` (任意): 出力CSVパス（未指定時は既定名）
- `--include-sections` (任意): `document,footnotes,endnotes` から選択
- 初期実装で実際に有効化し、テスト対象に含める（将来拡張扱いにしない）

## TDD実装ステップ（決定版）
1. Red: トークン化仕様の失敗テストを作成
- `Hello, hello.` -> `hello:2`
- `don't Don’t` -> `don't:2`（スマートクォート正規化）
- `member-states` -> `member:1`, `states:1`
- `state-of-the-art` -> `state:1`, `of:1`, `the:1`, `art:1`
- `ASEAN’s` -> `asean's:1`
- `U.S.` -> `u:1`, `s:1`（記号除去ルール優先）
2. Green: 正規化・トークン化関数を最小実装して通す
3. Refactor: 正規化処理を純関数化し、テストデータをパラメータ化

4. Red: 集計・ソートの失敗テストを作成
- 同頻度語の語順安定 (`apple:2`, `banana:2` なら `apple` が先)
5. Green: `Counter` + ソート処理を実装
6. Refactor: 集計関数とソート関数を分離

7. Red: XML抽出の失敗テストを最小OOXML fixtureで作成
- `document.xml` のみ
- `footnotes.xml` / `endnotes.xml` あり
- 片方欠落時に警告して継続
8. Green: `.docx` から対象パート読み出しを実装
9. Refactor: パート選択ロジックを関数化

10. Red: CSV出力の失敗テストを作成
- ヘッダ `word,count`
- 上位N行の厳密一致
- UTF-8(BOMなし)
11. Green: CSV writerを実装
12. Refactor: 出力パス決定ロジックを分離

13. Red: CLI契約テスト（正常系/異常系）を作成
- `--input` 未指定でエラー終了
- 存在しない入力でエラー
- `.docx` 以外入力でエラー
- `--include-sections` 不正値でエラー
- 正常系でCSV生成
14. Green: `argparse` と終了コード制御を実装
15. Refactor: `main()` を薄くし、アプリ本体ロジックをモジュール化

## 作業手順（実装工程全体）
1. 環境準備を行う: `uv init --python 3.12`、`uv add lxml`、`uv add --dev pytest`
2. テスト土台を作る: `tests/` 配下に `test_tokenizer.py`, `test_counter_sort.py`, `test_docx_extractor.py`, `test_csv_writer.py`, `test_cli.py` を作成する
3. fixtureを用意する: `tests/fixtures/` に最小 `.docx` ケース（本文のみ、本文+脚注、本文+文末注、欠落パート）とCSVゴールデンを配置する
4. トークン化機能をTDDで実装する: 失敗テスト作成 -> 最小実装 -> リファクタリング
5. 集計・ソート機能をTDDで実装する: 失敗テスト作成 -> 最小実装 -> リファクタリング
6. XML抽出機能をTDDで実装する: 失敗テスト作成 -> 最小実装 -> リファクタリング
7. CSV出力機能をTDDで実装する: 失敗テスト作成 -> 最小実装 -> リファクタリング
8. CLI機能をTDDで実装する: 正常系/異常系の失敗テスト作成 -> 最小実装 -> リファクタリング
9. 統合確認を行う: `uv run pytest -q` を実行して全件成功を確認する
10. 実データで検証する: `uv run python scripts/count_words_docx.py --input data/...docx` を実行し、CSVのヘッダ・並び順・内容を確認する

## テストファイル構成
1. `tests/test_tokenizer.py`
2. `tests/test_counter_sort.py`
3. `tests/test_docx_extractor.py`
4. `tests/test_csv_writer.py`
5. `tests/test_cli.py`
6. `tests/fixtures/`:
- 最小 `.docx` fixture（本文のみ、本文+脚注、本文+文末注、欠落パート）
- CSVゴールデンファイル

## 受け入れ基準
1. `uv run pytest -q` が全件成功
2. `uv run python scripts/count_words_docx.py --input data/...docx` でCSV生成成功
3. 指定ルール（小文字化、記号除去、ハイフン分割、アポストロフィ保持）がテストで固定されている
4. CLIの正常系・異常系がテストで固定されている
5. 出力CSVのヘッダ、順序、内容がゴールデン比較で一致する

## Assumptions / Defaults
- Wordのコメント、ヘッダー、フッターは対象外
- ストップワード除去は行わない（生頻度をそのまま出力）
- 見出し・本文の区別はしない（対象範囲内はすべて同等に集計）
- `.docx`パート欠落は、対象外パートとして警告ログを出し処理継続

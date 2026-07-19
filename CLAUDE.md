# reaper-ai-music

AI駆動音楽開発パイプライン。Reaper を人間のアレンジ環境とし、双方向 (bidirectional) の変換を成立させることを目標とする。

## アーキテクチャ原則

- **ソースが正**: 音楽の構造(コード進行・メロディ・リズムのロジック)は `composition/` の生成スクリプトが唯一の真実。MIDI と .rpp はビルド成果物であり、原則として手で直さず再ビルドする
- **一方通行ビルド + オーバーライド層**: `ソース → MIDI → Reaper(.rpp)` の順に流す。人間の編集は Reaper 側で行い、putback で `overrides/` に還元する
- **編集の3分類** (putback 時の扱いが異なる):
  1. パラメータ変更(ベロシティ、タイミング) → `overrides/` にオーバーライドとして書き戻す(CSSカスケード方式)
  2. 構造変更(セクション入替・複製) → トレーサビリティIDで規則の参照順の変更としてソースに還元
  3. 新規追加(手弾きフレーズ) → 逆変換せず、リテラル(生MIDIデータ)として `composition/literals/` に取り込む
- **トレーサビリティID**: 生成する全 MIDI トラック/アイテムに、由来する生成規則のIDをメタデータとして埋め込む(ソースマップ方式)。ReaScript で .rpp 側にも注入する
- **観測点は .rpp**: Reaper のプロジェクトファイルはプレーンテキスト。人間の編集は git diff として観測する。将来的に ReaScript のイベント捕捉に移行可

## ディレクトリ

- `composition/` — 生成スクリプト(Python, mido)。git 管理の主対象
- `composition/literals/` — 人間由来の生 MIDI 断片。第一級市民として扱い、再生成で消さない
- `overrides/` — 人間のパラメータ編集の退避先(JSON)。ビルド時に最後に適用
- `scripts/` — ビルド・putback ツール
- `out/` — ビルド成果物(MIDI)。gitignore 対象
- `docs/design.md` — 設計の背景と理屈。構造を変更する前に必読

## ルール

- MIDI ファイルを直接編集しない。直したくなったらソースを直すか overrides に書く
- `composition/literals/` と `overrides/` の中身を再生成・削除しない
- ビルドは `python scripts/build.py`。全 composition を out/ に書き出す
- 表情付け(タイミングの揺れ、ベロシティの微調整)は人間の領分。生成側で過剰に作り込まない
- 依存: `pip install mido`

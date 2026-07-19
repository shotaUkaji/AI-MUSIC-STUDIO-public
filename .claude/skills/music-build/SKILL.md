---
name: music-build
description: reaper-ai-music プロジェクトで音楽を生成・変更・ビルドするときに必ず使うスキル。ユーザーが「曲を作って」「メロディを変えて」「コード進行を追加」「ビルドして」「MIDIを出して」「テンポを変えて」など、音楽の内容に関わる依頼をしたら、composition ファイルを直接いじる前にこのスキルを参照すること。overrides や literals の扱いに迷ったときも参照する。
---

# music-build

## 手順

1. 変更対象を特定する
   - 構造(進行・メロディ・リズムのロジック) → `composition/<song>.py` の Rule を編集
   - 人間のパラメータ調整の反映 → `overrides/<song>.json`(velocity_scale / velocity_delta / time_shift)
   - 人間の手弾きフレーズ → `composition/literals/` に MIDI を置き、Rule から参照(削除・再生成禁止)
2. 新しい Rule には安定した `rule_id` を付ける(例: `melody.b`, `drums.verse`)。既存 rule_id は人間の編集がひもづいている可能性があるため、意味が変わらない限り変更しない
3. `python scripts/build.py <song名>` でビルドし、エラーがないこと・`out/<song>.mid` が更新されたことを確認する
4. ユーザーに「out/ の MIDI を Reaper にドラッグして確認」と案内する

## 禁止事項

- `out/` の MIDI を手で編集しない(ビルド成果物)
- `overrides/` と `composition/literals/` の中身を勝手に削除・上書きしない(人間の編集の退避先)
- ランダム性を使う場合は必ず seed を固定する(再現性がないと putback が壊れる)

## 背景

設計の理屈(レンズ、編集の3分類、トレーサビリティID)は `docs/design.md` を参照。構造的な変更を加える前に一読すること。

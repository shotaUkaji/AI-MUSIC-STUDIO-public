# reaper-ai-music

AI(Claude Code)が音楽の構造を生成し、人間が Reaper でアレンジする双方向パイプライン。

## セットアップ
```
pip install mido
python scripts/build.py
```
out/ の MIDI を Reaper にドラッグして音源を割り当てる。

## 使い方
- 曲の構造を変えたい → Claude に依頼(music-build スキルが発動)
- ベロシティ等を一括調整したい → overrides/<song>.json
- 手弾きフレーズを足したい → composition/literals/ に MIDI を置く

設計の理屈は docs/design.md 参照。

"""demo_song: パイプライン検証用の最小コンポジション。

各生成規則に安定したトレーサビリティID (rule_id) を付与し、
MIDI のトラック名とマーカーに埋め込む。
"""

from lib.song import Song, Rule

song = Song(name="demo_song", bpm=100, key="C")

# 規則1: コード進行 (C - Am - F - G を全音符で2周)
song.add_rule(Rule(
    rule_id="chords.main",
    track="Chords",
    channel=0,
    generate=lambda s: s.block_chords(
        progression=["C", "Am", "F", "G"] * 2,
        beats_per_chord=4,
        octave=4,
        velocity=70,
    ),
))

# 規則2: ベース (ルート弾き8分)
song.add_rule(Rule(
    rule_id="bass.roots",
    track="Bass",
    channel=1,
    generate=lambda s: s.root_bass(
        progression=["C", "Am", "F", "G"] * 2,
        beats_per_chord=4,
        octave=2,
        note_length=0.5,
        velocity=80,
    ),
))

# 規則3: 簡単なメロディ (Cメジャーペンタから)
song.add_rule(Rule(
    rule_id="melody.a",
    track="Melody",
    channel=2,
    generate=lambda s: s.simple_melody(
        scale="C_major_pentatonic",
        bars=8,
        octave=5,
        velocity=90,
        seed=42,  # 再現性のため固定
    ),
))

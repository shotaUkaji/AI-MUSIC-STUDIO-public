"""Song / Rule: composition の中核モデル。

設計上の要点:
- Rule ごとに安定した rule_id を持ち、MIDI トラック名に "TrackName [rule_id]" 形式で埋め込む
- ノートは (start_beat, length_beats, pitch, velocity) の抽象表現で持ち、
  最後に overrides を適用してから MIDI 化する
"""

from __future__ import annotations

import json
import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import mido

TICKS_PER_BEAT = 480

CHORD_TABLE = {
    "C": [60, 64, 67], "Dm": [62, 65, 69], "Em": [64, 67, 71],
    "F": [65, 69, 72], "G": [67, 71, 74], "Am": [69, 72, 76],
    "Bdim": [71, 74, 77],
}

SCALE_TABLE = {
    "C_major_pentatonic": [60, 62, 64, 67, 69],
    "C_major": [60, 62, 64, 65, 67, 69, 71],
}


@dataclass
class Note:
    start: float      # beat
    length: float     # beats
    pitch: int        # MIDI note number
    velocity: int


@dataclass
class Rule:
    rule_id: str
    track: str
    channel: int
    generate: Callable[["Song"], list[Note]]


@dataclass
class Song:
    name: str
    bpm: int
    key: str
    rules: list[Rule] = field(default_factory=list)

    def add_rule(self, rule: Rule) -> None:
        self.rules.append(rule)

    # --- 生成ヘルパ(規則の generate から呼ぶ) ---

    def block_chords(self, progression, beats_per_chord, octave, velocity):
        notes = []
        shift = (octave - 4) * 12
        for i, name in enumerate(progression):
            for pitch in CHORD_TABLE[name]:
                notes.append(Note(i * beats_per_chord, beats_per_chord, pitch + shift, velocity))
        return notes

    def root_bass(self, progression, beats_per_chord, octave, note_length, velocity):
        notes = []
        shift = (octave - 4) * 12
        for i, name in enumerate(progression):
            root = CHORD_TABLE[name][0] + shift
            t = i * beats_per_chord
            while t < (i + 1) * beats_per_chord:
                notes.append(Note(t, note_length, root, velocity))
                t += note_length
        return notes

    def simple_melody(self, scale, bars, octave, velocity, seed):
        rng = random.Random(seed)
        pitches = SCALE_TABLE[scale]
        shift = (octave - 5) * 12
        notes = []
        t = 0.0
        total = bars * 4
        while t < total:
            length = rng.choice([0.5, 1.0, 1.0, 2.0])
            if t + length > total:
                length = total - t
            notes.append(Note(t, length, rng.choice(pitches) + 12 + shift, velocity))
            t += length
        return notes

    # --- ビルド ---

    def build(self, out_dir: Path, overrides_dir: Path | None = None) -> Path:
        overrides = self._load_overrides(overrides_dir)
        mid = mido.MidiFile(ticks_per_beat=TICKS_PER_BEAT)

        meta = mido.MidiTrack()
        meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(self.bpm), time=0))
        meta.append(mido.MetaMessage("marker", text=f"song:{self.name}", time=0))
        mid.tracks.append(meta)

        for rule in self.rules:
            notes = rule.generate(self)
            notes = self._apply_overrides(rule.rule_id, notes, overrides)
            mid.tracks.append(self._to_track(rule, notes))

        out_dir.mkdir(parents=True, exist_ok=True)
        path = out_dir / f"{self.name}.mid"
        mid.save(path)
        return path

    def _load_overrides(self, overrides_dir: Path | None) -> dict:
        if not overrides_dir:
            return {}
        f = overrides_dir / f"{self.name}.json"
        if not f.exists():
            return {}
        return json.loads(f.read_text())

    def _apply_overrides(self, rule_id: str, notes: list[Note], overrides: dict) -> list[Note]:
        """パラメータ変更のオーバーライド層(カスケード)。

        overrides/<song>.json の形式:
        { "<rule_id>": { "velocity_scale": 0.9, "velocity_delta": 0, "time_shift": 0.0 } }
        """
        ov = overrides.get(rule_id)
        if not ov:
            return notes
        scale = ov.get("velocity_scale", 1.0)
        delta = ov.get("velocity_delta", 0)
        shift = ov.get("time_shift", 0.0)
        return [
            Note(
                start=max(0.0, n.start + shift),
                length=n.length,
                pitch=n.pitch,
                velocity=max(1, min(127, round(n.velocity * scale) + delta)),
            )
            for n in notes
        ]

    def _to_track(self, rule: Rule, notes: list[Note]) -> mido.MidiTrack:
        track = mido.MidiTrack()
        # トレーサビリティID をトラック名とマーカーに埋め込む
        track.append(mido.MetaMessage("track_name", name=f"{rule.track} [{rule.rule_id}]", time=0))
        track.append(mido.MetaMessage("marker", text=f"rule:{rule.rule_id}", time=0))

        events = []  # (tick, order, message)
        for n in notes:
            on = int(n.start * TICKS_PER_BEAT)
            off = int((n.start + n.length) * TICKS_PER_BEAT)
            events.append((on, 1, mido.Message("note_on", note=n.pitch, velocity=n.velocity, channel=rule.channel)))
            events.append((off, 0, mido.Message("note_off", note=n.pitch, velocity=0, channel=rule.channel)))
        events.sort(key=lambda e: (e[0], e[1]))

        prev = 0
        for tick, _, msg in events:
            msg.time = tick - prev
            track.append(msg)
            prev = tick
        return track

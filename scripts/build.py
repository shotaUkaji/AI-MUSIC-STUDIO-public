"""全 composition をビルドして out/ に MIDI を書き出す。

usage: python scripts/build.py [composition名 ...]
"""

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "composition"))

COMPOSITION_DIR = ROOT / "composition"
OUT_DIR = ROOT / "out"
OVERRIDES_DIR = ROOT / "overrides"


def load_song(py_file: Path):
    spec = importlib.util.spec_from_file_location(py_file.stem, py_file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.song


def main():
    targets = sys.argv[1:]
    files = sorted(
        f for f in COMPOSITION_DIR.glob("*.py")
        if not targets or f.stem in targets
    )
    if not files:
        print("no compositions found", file=sys.stderr)
        sys.exit(1)

    for f in files:
        song = load_song(f)
        path = song.build(OUT_DIR, overrides_dir=OVERRIDES_DIR)
        print(f"built: {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

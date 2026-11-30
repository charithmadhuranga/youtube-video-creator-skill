#!/usr/bin/env python3
"""Smoke test for demo clips inside narrated tutorials.

Builds a throwaway tutorial project: a 3-paragraph narration whose middle
paragraph carries a demo cue (``<!-- demo: overview 1.0-7.0 -->``), a silent
mp3, and a test-pattern "recording". Then schedule → render → mux, and checks
that the footage shows in the clip box only during its beat.

    python templates/clip_smoke_test.py --venv /path/to/.venv [--keep]
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TPL = Path(__file__).resolve().parent

NARRATION = """# ch1

First we look at the idea behind the feature and why it matters.

<!-- demo: overview 1.0-7.0 label="Overview screen" -->
Here it is running on the real device: watch the lights respond as I drag the slider.

That is all it takes, and nothing here depends on the cloud.
"""

SEGMENTS = '''from pathlib import Path
from timing import cue_beats, merge_beats
ROOT = Path(__file__).resolve().parent.parent
ORDER = ["ch1"]
SEGMENTS = {"ch1": {"id": "ch1", "number": 1, "title": "Clip test",
    "script": "narration/ch1.md", "audio": "narration/ch1.mp3",
    "beats": merge_beats(
        [{"type": "statement", "paras": (0, 1), "text": "Why it matters"},
         {"type": "statement", "paras": (2, 3), "text": "No cloud needed"}],
        cue_beats(ROOT / "narration/ch1.md"))}}
'''

SCENES = '''from beats import SegmentScene
class Ch01(SegmentScene):
    segment_id = "ch1"
'''


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], check=True)


def box_luma(video: Path, t: float, box) -> float:
    x, y, w, h = box
    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1",
         "-vf", f"crop={w}:{h}:{x}:{y},signalstats,metadata=print:key=lavfi.signalstats.YAVG"
                ":file=/dev/stdout", "-f", "null", "-"], capture_output=True, text=True)
    vals = [float(l.split("=")[1]) for l in r.stdout.splitlines() if "YAVG" in l]
    return vals[0] if vals else -1


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--venv", required=True)
    p.add_argument("--keep", action="store_true")
    a = p.parse_args()
    root = Path(tempfile.mkdtemp(prefix="clip-smoke-"))
    shutil.copytree(TPL / "video", root / "video")
    (root / "video" / "segments.py").write_text(SEGMENTS)
    (root / "video" / "scenes.py").write_text(SCENES)
    (root / "narration").mkdir()
    (root / "narration" / "ch1.md").write_text(NARRATION)
    (root / "demo" / "recordings").mkdir(parents=True)
    (root / ".venv").symlink_to(Path(a.venv).resolve())
    ff("-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "12", "-c:a", "libmp3lame",
       root / "narration" / "ch1.mp3")
    ff("-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=30", "-t", "9", "-c:v", "libx264",
       "-pix_fmt", "yuv420p", root / "demo" / "recordings" / "overview.mp4")

    py = str(root / ".venv" / "bin" / "python")
    ok = True
    for step in (["schedule"], ["render"], ["mux"]):
        if subprocess.run([py, "video/build.py", *step], cwd=root,
                          capture_output=True).returncode:
            print(f"FAIL: build.py {step[0]}")
            ok = False
            break
    if ok:
        sys.path.insert(0, str(root / "video"))
        import theme as T  # noqa: E402
        sched = json.loads((root / "schedule.json").read_text())["segments"][0]["beats"]
        clip = next(b for b in sched if b["type"] == "clip")
        out = root / "final" / "01-ch1.mp4"
        before = box_luma(out, clip["start"] - 0.8, T.CLIP_BOX_PX)
        during = box_luma(out, clip["start"] + clip["duration"] / 2, T.CLIP_BOX_PX)
        after = box_luma(out, clip["start"] + clip["duration"] + 0.9, T.CLIP_BOX_PX)
        checks = {
            "cue became a clip beat on paragraph 1": tuple(clip["paras"]) == (1, 2),
            "narration text has no cue markup": "<!--" not in clip["narration"],
            "clip box dark before the beat": 0 <= before < 60,
            "footage visible during the beat": during > 60,
            "clip box dark after the beat": 0 <= after < 60,
        }
        for k, v in checks.items():
            print(f"{'PASS' if v else 'FAIL'}  {k}")
        print(f"   (box luma before/during/after: {before:.0f} / {during:.0f} / {after:.0f})")
        ok = all(checks.values())
    if a.keep or not ok:
        print(f"project kept at {root}")
    else:
        shutil.rmtree(root, ignore_errors=True)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

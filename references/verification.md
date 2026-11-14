# Verification — probes, frame grids, and the failure table

Cheap checks first; never discover a layout bug in the finished video.

## 1. Schedule gate

```bash
PY video/build.py schedule
```

Every segment `OK`, total = sum of mp3 durations. A tiling error prints the
exact beat index and paragraph number. (Run `verify_narration.py` first if
the script/audio pair is new or edited.)

## 2. Beats probe — every beat builds and fits, without rendering

Builds all beats headlessly and applies bounds checks. Run it after any
change to `segments.py`, `beats.py`, `theme.py` or a diagram receipt:

```bash
cd <project-root> && PY - <<'PY'
import sys, traceback
from pathlib import Path
sys.path.insert(0, "video")
from beats import SegmentScene
from segments import SEGMENTS, ORDER

has_arch = bool(list(Path(".drawcms").glob("*.built.json")))
bad, counts = [], {}
for sid in ORDER:
    seg = SEGMENTS[sid]

    class Dummy(SegmentScene):
        def __init__(self): pass

    d = Dummy.__new__(Dummy)
    d.seg_id = sid
    d._arch_cache, d._arch_maps = {}, {}
    d._arch_nodes, d._arch_edges, d._arch_labels = {}, {}, {}
    d._arch_wrap, d._arch_wrap_key = None, None
    d.mobjects = []
    n = 0
    for i, beat in enumerate(seg["beats"]):
        if beat["type"] == "architecture" and not has_arch:
            continue
        try:
            mob = SegmentScene._build_beat(d, beat, seg)
        except Exception as e:
            bad.append((sid, i, beat["type"], f"BUILD ERROR: {e}"))
            traceback.print_exc(); continue
        n += 1
        try:
            if beat["type"] != "architecture":
                if mob.width > 14.4 or mob.height > 7.6:
                    bad.append((sid, i, beat["type"],
                                f"TOO BIG {mob.width:.2f}x{mob.height:.2f}"))
                c = mob.get_center()
                if abs(c[0]) > 7.3 or abs(c[1]) > 4.1:
                    bad.append((sid, i, beat["type"], f"OFF CENTER {c}"))
                if mob.get_top()[1] > 3.3 and beat["type"] != "title":
                    bad.append((sid, i, beat["type"],
                                f"HITS HEADER top={mob.get_top()[1]:.2f}"))
            else:
                if mob.width > 14.0 or mob.height > 6.8:
                    bad.append((sid, i, beat["type"],
                                f"ARCH TOO BIG {mob.width:.2f}x{mob.height:.2f}"))
        except Exception as e:
            bad.append((sid, i, beat["type"], f"BOUNDS ERROR: {e}"))
    counts[sid] = n

print("beats:", counts, "total:", sum(counts.values()))
print("PROBLEMS:", bad) if bad else print("NO PROBLEMS")
PY
```

Expected: `total` = beat count from `schedule`, `NO PROBLEMS`.

## 3. Render one scene, then grid-scan frames

```bash
PY video/build.py render intro --force
```

Extract frames at beat boundaries (mid-hold of each beat is best — get the
times from `schedule.json`), tile them into one composite, and read that:

```bash
V=manim_build/videos/scenes/1080p30/Intro.mp4
mkdir -p /tmp/frames && rm -f /tmp/frames/*.png
for t in 3.0 12.0 25.5; do
  ffmpeg -y -ss $t -i "$V" -frames:v 1 -vf scale=640:360 /tmp/frames/t$t.png
done
PY - <<'PY'
from PIL import Image, ImageDraw
import glob, os
files = sorted(glob.glob("/tmp/frames/*.png"),
               key=lambda f: float(os.path.basename(f)[1:-4]))
w, h, cols = 640, 360, 3
rows = (len(files) + cols - 1) // cols
grid = Image.new("RGB", (w*cols, h*rows), (20, 20, 20))
d = ImageDraw.Draw(grid)
for i, f in enumerate(files):
    grid.paste(Image.open(f), ((i % cols)*w, (i // cols)*h))
    d.text(((i % cols)*w + 8, (i // cols)*h + 6),
           os.path.basename(f)[:-4] + "s", fill=(255, 255, 0))
grid.save("/tmp/frames/grid.png")
PY
```

Read `/tmp/frames/grid.png` **as one image** (separate reads can go stale).
What to look for:

- titles/statements centered; bullet blocks consistently placed
- no progress bar anywhere; header identical across segments
- staggered entrances visible (partially-faded mid-entrance frames are good;
  a frame where nothing has appeared yet, or everything at once, is bad)
- diagram beats: heading below the header rule, labels inside boxes, no
  clipped edges, highlight subset correct for that beat

**Consecutive diagram beats:** sample a frame in each beat of the pair and
confirm the highlight moved *without* the diagram re-entering (same
positions, different nodes lit).

## 4. Full-res crops when a grid looks off

```bash
ffmpeg -y -ss <t> -i "$V" -frames:v 1 /tmp/frames/full.png
PY - <<'PY'
from PIL import Image
im = Image.open("/tmp/frames/full.png")
im.crop((0, 90, 1920, 1010)).save("/tmp/frames/band.png")  # content band
PY
```

Content-band crop at 1:1 shows label/box fit and heading clearance that a
640×360 tile hides.

## 5. Bounds scan of a rendered frame (clipping check)

```bash
PY - <<'PY'
from PIL import Image
im = Image.open("/tmp/frames/full.png").convert("RGB")
w, h = im.size
bg = im.getpixel((5, 5))
nonbg = lambda p: sum(abs(a-b) for a, b in zip(p, bg)) > 30
l, r, t, b = w, 0, h, 0
for y in range(120, h, 4):           # skip header band
    for x in range(0, w, 4):
        if nonbg(im.getpixel((x, y))):
            l, r = min(l, x), max(r, x); t, b = min(t, y), max(b, y)
print(f"content bbox x {l}..{r}  y {t}..{b}  (frame {w}x{h})")
PY
```

Anything at `x≤20`, `x≥1900`, `y≥1060` is touching an edge — investigate.

## 6. Mux + concat gates

```bash
PY video/build.py mux --force      # FORCE after any re-render
PY video/build.py concat           # always rebuilds full.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 final/full.mp4
```

- Full duration within ~1s of `schedule.json` → `total_audio`.
- `ffprobe -show_entries stream=codec_type` on the full file → one `h264`
  video + one `aac` audio.
- Stale-file check: `final/` must contain exactly `01-…` through
  `N-…` for current `ORDER` — old numbering leftovers are harmless but
  delete them so nobody ships one by mistake.

## Failure table

| Symptom | Cause | Fix |
|---|---|---|
| `schedule`: "expected paragraph X, got Y" | `paras` ranges don't tile | fix the range before it; ranges are half-open and contiguous |
| `schedule`: "range exceeds N paragraphs" | beat claims past the script end | count paragraphs in the md (headings don't count) |
| `render`: receipt not found | spec never built / renamed | `build.py diagram`; beat's `diagram` must equal spec stem |
| probe: `AttributeError: _arch…` | scene used without init | use the Dummy pattern above (sets the caches) |
| probe: `TOO BIG` / `HITS HEADER` | content grown past the band | shorten text, fewer items, or scale in the renderer |
| diagram: warning `OVERLAPPING_ELEMENTS` | auto-sized node touches neighbour | nudge `position.x` until clean |
| diagram: `CONNECTOR_LABEL_COLLISION` | gap too small for the label | widen/equalize gaps or drop the edge label |
| labels wrap mid-word | token longer than box | shorten label; `_node_label` uses `break_words=False` + scale |
| final video has old visuals, new audio | mux skipped after re-render | `mux --force` (always) |
| `grep` says "invalid option" | pattern starts with `--`/`->` | `grep -E -- '<pattern>'` |
| parallel image reads look wrong | stale image serving | build one composite grid and read that once |

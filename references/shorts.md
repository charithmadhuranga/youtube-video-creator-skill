# Shorts mode: vertical clips for TikTok, YouTube Shorts and Reels

A **short** is a 1080×1920, under-60-second cut of the best moments of a screen
demo, built to stop the scroll: a hook in the first second, big kinetic text,
fast cuts, and an end card with a call to action. It reuses the demo's
recordings (`demo/recordings/*.mp4` + marker JSON), so record the demo first
(`references/screen-demo.md`).

```
demo/short.json ──► plan      (beats → timeline, resolves caption/spotlight markers)
                    segments  (per beat: trim, speed, square focus crop, slow push-in,
                               blurred full-frame background) → 1080x1920 clips
                    text      (Manim ShortTrack: ONE transparent kinetic-text track)
                    compose   (concat + text overlay + music/silent) → final/<slug>.mp4
                                                                  + final/<slug>-cover.jpg
```

```bash
.venv/bin/python demo/video/short_build.py all [--music bed.mp3]
.venv/bin/python demo/video/short_build.py plan        # check timing first (fails > 59 s)
.venv/bin/python demo/video/short_build.py text        # after changing only text
.venv/bin/python demo/video/short_build.py compose
```

## Mobile takes (recommended for shorts)

A short of a responsive web app looks native when the footage is the app's
**own phone layout**, not a crop of the desktop page. Record a second take
with a phone viewport and point the short at it:

```bash
# demo/demo.mobile.json: same sections you need, plus
#   "recording": {"mobile": true, "width": 1080, "height": 2160, "deviceScaleFactor": 2.7692, …}
#   → 390x780 CSS viewport, touch events, mobile layout, finger-dot touches
node demo/recorder/record.mjs demo --spec demo.mobile.json --shots shots_mobile.mjs --out recordings-mobile
.venv/bin/python demo/video/short_build.py all --spec short.mobile.json
```

`short.mobile.json` sets `"recordings": "recordings-mobile"` and a full-width
window from the text band to the bottom, `"window": [0, 600, 1080, 1320]`.
A 1080-wide phone take then needs no scaling: crops are 1080×1320 slices of
the app, pixel-sharp. Focus boxes are `[x, y, w, h]` in the take's pixels
and are fitted to the window's aspect automatically. Use `zoom` 0.05–0.06
(a phone screen is already close-up). Mobile shots usually differ from the
desktop shots (bottom navigation, hamburger menu, one column, scrolling):
write a separate `shots_mobile.mjs` (it can re-export `setup` from
`shots.mjs`) and survey the phone layout with screenshots first.

The bottom 240 px of the window sit under the platform's caption area: keep
the action higher in the crop.

## Frame layout (1080×1920)

| px (from top) | content |
|---|---|
| 0–190 | platform top bar: nothing important |
| 190–590 | **text band**: kinetic headline + sub line (auto-shrinks to fit) |
| 600–1680 | **footage window**: square crop of the UI, slow push-in, thin border |
| 1680–1920 | platform caption/description area: blurred footage only |
| right 150 | platform action buttons: text stays left of this (`RIGHT_MARGIN`) |

Behind everything: the same footage scaled to fill, blurred and darkened.

## short.json

```json
{
  "slug": "acme-short",
  "music": "assets/bed.mp3", "music_volume": 0.6,
  "beats": [
    {"section": "floorplans", "from": 5.4, "to": 9.8, "focus": [600, 40, 1080, 1080],
     "text": "My whole house runs on *one ESP32*", "sub": "No cloud. No subscription."},
    {"section": "rooms", "from": 7.6, "to": 15.2, "speed": 1.7, "focus": [860, 520, 600, 600],
     "text": "Any *colour* you want"},
    {"section": "overview", "caption": 1, "lead": 0.3, "len": 3.4, "focus": "spotlight",
     "text": "Tap. *It glows.*"}
  ],
  "end": {"dur": 3.8, "title": "Acme", "text": "Open source lighting",
          "sub": "Link in bio", "link": "github.com/acme/lights"}
}
```

- **Window**: `from`/`to` seconds in the section's recording, or `caption: i`
  (starts `lead` s before recorded caption *i*, lasts `len` s or the caption's
  duration): captions mark exactly when each action happens.
- `speed`: >1 compresses slow UI actions (1.3–1.8 reads as snappy, not rushed).
- `recordings` (top level): which take to cut from (default `recordings`).
- `window` (top level): footage window `[x, y, w, h]` in the short's pixels
  (default `[0, 600, 1080, 1080]`; mobile takes: `[0, 600, 1080, 1320]`).
- `focus`: `[x, y, w, h]` in recording pixels (fitted to the window's aspect, clamped), or
  `"spotlight"` (around the first recorded spotlight in the window). Default:
  the 1080×1080 area right of a typical sidebar. Smaller squares = bigger UI;
  600–800 px makes UI text readable on a phone.
- `zoom` (default 0.10): push-in amount over the beat.
- `text`: headline; `*word*` or `*several words*` = emphasis (solid accent
  block, dark text; the hook's emphasis pulses). `sub`: one quiet line.
- `end`: end card over the last frame, blurred: title slams in, then the CTA.

## Rules for shorts that work

1. **Hook in the first second.** Beat 1 is the most visual moment of the
   product (something lighting up, moving, changing), with a bold claim.
   No logo intro, no title card, no "hi, in this video".
2. **One idea per beat, 3–5 s each, 7–10 beats, 30–45 s total.** The plan
   step refuses anything over 59 s.
3. **Headlines ≤ 6 words, one emphasis run per headline.** Emphasis goes on the
   payoff word ("*offline*", "*No router.*"), not on the product name.
4. **Every beat shows a change happening**, not a static screen; pick windows
   from the recorded caption times, and crop to where the change is.
5. **Text only in the text band.** Never over the bottom 240 px or the right
   150 px: platform UI covers them.
6. **End with a call to action** ("Link in bio", repo URL). Keep it ≤ 4 s.
7. **Real footage only.** Same rule as the demo: no state faked for the camera.
8. **Music**: only tracks you are licensed to use. With none, a silent track is
   written: add a sound in the platform app if you like.

## Verifying

- `plan` prints the timeline: check every beat is 3–5 s and the total.
- Contact sheet at each beat's settled frame (1.5 s in), not evenly spaced
  frames, which land on cuts:
  `ffmpeg -ss <at+1.5> -i final/<slug>.mp4 -frames:v 1 beat.jpg` per beat.
- Pop check: frames at 0.2 / 0.35 / 0.55 / 0.8 s should show words arriving
  one by one with overshoot, then the emphasis block.

## Failure table

| symptom | cause | fix |
|---|---|---|
| letters missing / emphasis block on the wrong letters | glyph→word split off by ligatures or space glyphs | already handled (`disable_ligatures=True`, zero-width glyphs dropped); keep both if you edit `shorts.py` |
| text change not visible after re-render | Manim cache keyed on the starting state | builds pass `--disable_caching`; never remove it |
| headline shrinks very small | too many words for the band | shorten the headline (≤ 6 words) |
| UI unreadable in the window | focus square too large | use a 600–800 px focus on the element |
| short > 59 s | too many/long beats | drop a beat or raise `speed` |
| white flash / frozen frame at a page change | old recordings made before navigation cuts | re-record that section: `goto()` now cuts load time out of the take |
| several shorts overwrite each other | same spec | use `--spec short.<name>.json`; work files go to `demo/short/<name>/` |

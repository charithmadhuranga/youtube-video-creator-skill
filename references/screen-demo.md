# Screen demo mode: narration-free product demos

A **screen demo** is a silent (or music-only) walkthrough of a real app: every
section of the product is driven by Playwright, recorded at 1080p30, and
explained with animated on-screen text instead of a voice. Use it when there
is no narration yet, when the video must work muted (social feeds, README,
landing page, trade-show loop), or as the visual backbone that a narrated
tutorial is later built on.

```
demo/
├── demo.json             # product, intro/outro text, sections (id, title, subtitle, start)
├── shots.mjs             # one async function per section: the actions + captions
├── recorder/record.mjs   # Playwright + CDP screencast recorder (from templates/demo/)
├── video/
│   ├── demo_theme.py     # palette/fonts/timing (rebrand to the product)
│   ├── overlays.py       # Manim: TitleCard, SectionCard, CaptionTrack, OutroCard
│   └── demo_build.py     # record | overlays | compose | concat | chapters | grid | all
├── recordings/           # <id>.mp4 clean recording + <id>.json markers (generated)
├── manim_build/out/      # cards (.mp4) + transparent caption tracks (.mov) (generated)
├── parts/                # 00-title, 01-<id> … 99-outro (generated)
├── review/               # contact sheets (generated)
└── final/                # <slug>.mp4 + chapters.txt (generated)
```

## Pipeline

```
shots.mjs ──► record (Chromium, CDP screencast JPEG q95 → x264 CRF16, 30 fps CFR)
                │  recordings/<id>.mp4    recordings/<id>.json (captions, spotlights at real times)
                ▼
            overlays (Manim)  title / section bumpers / outro (opaque mp4)
                │             caption track per section (TRANSPARENT mov, exact clip length)
                ▼
            compose (ffmpeg)  clip ⊕ caption track → crossfade bumper → clip  → parts/NN-<id>.mp4
                ▼
            concat            title + parts + outro (stream copy) [+ music bed] → final/<slug>.mp4
                              + chapters.txt (YouTube chapter timestamps)
```

## Commands

Run from the folder that holds `demo/` and `.venv/` (Manim inside).

```bash
PY=.venv/bin/python
$PY demo/video/demo_build.py record                # all sections (or: record overview settings)
$PY demo/video/demo_build.py record hass --headed  # watch it run while authoring a shot
$PY demo/video/demo_build.py grid overview         # contact sheet of the raw recording
$PY demo/video/demo_build.py overlays              # cards + caption tracks (skips current ones)
$PY demo/video/demo_build.py compose
$PY demo/video/demo_build.py concat [--music bed.mp3]
$PY demo/video/demo_build.py grid final            # review the finished video
```

Everything is mtime-driven: re-recording a section makes its caption track,
part and the final video stale, and the next `overlays → compose → concat`
rebuilds exactly those. `--force` rebuilds regardless.

Playwright is resolved from `DEMO_NODE_MODULES`, the demo folder, the CWD or
the recorder folder (`playwright`, `@playwright/test` or `playwright-core`).
In a repo that already has Playwright for e2e tests, point
`DEMO_NODE_MODULES` at that package's folder instead of installing another
copy. `DEMO_BASE_URL` overrides `recording.baseURL` (e.g. the device IP of
the day).

## demo.json

```json
{
  "product": "Acme Lights", "slug": "acme-lights-demo",
  "tagline": "…",
  "recording": { "baseURL": "http://127.0.0.1:8765/", "width": 1920, "height": 1080,
                 "deviceScaleFactor": 1.25, "colorScheme": "dark", "pace": 1.0 },
  "intro":  { "eyebrow": "Project demo", "title": "…", "subtitle": "…", "duration": 5 },
  "sections": [ { "id": "overview", "title": "Overview", "subtitle": "…", "start": "/",
                  "tail": 0.8, "card_seconds": 3.2 } ],
  "outro":  { "title": "…", "subtitle": "…", "lines": ["github.com/…"], "duration": 5.5 },
  "music": "assets/bed.mp3", "music_volume": 0.35
}
```

- `deviceScaleFactor` 1.25 → a 1536×864 CSS viewport captured as 1920×1080
  device pixels: UI text is ~25% larger and razor sharp on YouTube. Use 1.5
  for dense desktop UIs, 1.0 only for UIs designed for large screens.
- `start` is loaded *before* recording starts, so clips never open on a
  blank page or a loading spinner.
- `baseURL`, `start` and `goto()` URLs expand `${VAR}` from the environment
  (device IPs, a second host); an unset variable fails the section loudly.
- `redact` (per section): `[{"selector": "#ssid"}, {"text": "<regex>"}]` is
  applied after `start` loads and **before the first frame**. Use it for
  anything sensitive that is visible when the section opens; a `redact()`
  call inside the shot leaves the opening frames unblurred.
- `mobile: true` emulates a phone (`isMobile` + `hasTouch`): the app renders
  its mobile layout, and the cursor becomes a finger dot that shows only
  while pressing. Typical: `width 1080, height 2160, deviceScaleFactor
  2.7692` (390×780 CSS). Keep it in a second spec (`demo.mobile.json`) and
  record with `--spec demo.mobile.json --shots shots_mobile.mjs --out
  recordings-mobile`.
- `pace` multiplies every hold/move duration; 1.15–1.3 for complex screens.

## shots.mjs: the recorder API

```js
export async function setup({ page, context, config }) { /* log in once; not recorded */ }

export async function lights(demo) {
  demo.caption("Every light, every type", { sub: "Switch, dimmer, RGB, RGBW and CCT" });
  await demo.wait(1.5);
  await demo.spotlight("[data-testid=light-card]", { label: "Live state" });
  await demo.click("text=Ceiling");
  await demo.drag("[role=slider]", { dx: 160 });
  await demo.type("#name", "Kitchen counter");
  await demo.scroll(600);
  await demo.wait(2);
}
```

| call | effect |
|---|---|
| `goto(url)` | navigate (relative to baseURL), wait for network idle. **Navigation is a cut**: the load time is removed from the take (frames and markers shift), so a slow server never shows as a white flash or a frozen frame |
| `move(target)` / `hover(target)` | animated cursor along a slight arc (eased), real mouse follows |
| `click(target, {hold})` | move → press scale + ripple → click → hold |
| `type(target, text, {secret})` | click, clear, type at human speed; `secret` types fast |
| `press(key)` | keyboard key with a hold |
| `drag(from, to \| {dx,dy})` | eased drag for sliders/canvas editors |
| `scroll(dy, {target})` | smooth wheel scroll |
| `wait(s)` | hold (scaled by `pace`) |
| `caption(text, {sub, dur, pos})` | lower-third timed to *now* (non-blocking) |
| `spotlight(target, {label, dur, pad})` | animated outline (+ label chip) around an element, timed to *now* |
| `redact({selector, text})` | blur matching elements (CSS selector, or text/input value regex) for the rest of the page's life |
| `mark(name)` | free marker in the JSON (for your own checks) |
| `page`, `config`, `time()` | raw Playwright page, demo.json recording config + `env`, seconds since start |

`target` is a CSS/Playwright selector string or a Locator. Prefer stable
selectors (roles, labels, test ids); never coordinates on real UIs.

## Invariants (never violate these)

1. **No narration, so text carries the story.** Every section opens with a
   caption within its first ~1 s and has a caption for each distinct feature
   shown. A stretch of >8 s of activity with no caption needs one.
2. **Captions are headlines.** Headline ≤ 7 words, detail (`sub`) ≤ 12 words,
   sentence case, no trailing period. One idea per caption.
3. **Captions are timed to the action, not after it.** Call `caption()` just
   *before* the action it explains, so the viewer reads, then sees it happen.
4. **Reading time is respected.** Default duration is `1.2 s + 0.32 s/word`
   (min 2.6 s, max 6.5 s). Do not start the next caption sooner than the
   previous one can be read; captions never stack: a new caption ends the
   previous one.
5. **Never cover the action.** Captions sit bottom-left by default; use
   `pos: "top"` when the action happens in the lower-left area. Check in the
   contact sheet.
6. **Spotlights are rare and short.** ≤ 1 per ~6 s, 1.8–3 s each, only on the
   one element the caption talks about.
7. **Real state only.** Record against the real product/device. Never fake a
   result in the DOM for the camera. If hardware is involved, the hardware
   must actually respond (say so in the description if parts are simulated).
8. **No secrets on screen.** Type passwords with `secret: true` into password
   fields only; never show tokens, API keys, Wi-Fi passwords, serial numbers
   or personal data. Call `redact()` right after landing on a page that
   shows them (MAC addresses, SSIDs, serial numbers, e-mails), or seed demo
   values. Redaction must hide, never alter, what the product shows.
9. **Cursor discipline.** Every click is preceded by a visible cursor move;
   no teleports. Holds after clicks (≥ 0.5 s) let the UI settle.
10. **Same motion language as tutorials.** Staggered word entrances, panels
    grow from their anchor edge, lines draw, short fades out. Nothing pops.
11. **Bumpers are brief.** Section card 2.8–3.5 s, crossfaded (0.5 s) into
    the clip; title ≤ 5 s; outro ≤ 6 s. The product is the star.

## Authoring loop per section

1. Write the shot with `--headed`, `record <id>` until the actions are
   reliable (deterministic waits on selectors, not sleeps for data).
2. `grid <id>` on the raw recording: is the UI legible, is anything sensitive
   on screen, does the cursor ever jump?
3. `overlays <id>` + `compose <id>` + `grid <id>`: does each caption land on
   its action and stay clear of it? Pull full-res frames at caption times:
   `ffmpeg -ss <t> -i demo/parts/NN-<id>.mp4 -frames:v 1 frame.png`.
4. When all sections pass, `concat` and watch the whole video once at 1×.

## Demos on real devices and third-party UIs

Learned from recording an ESP32 firmware's web UI on two boards plus Home
Assistant:

- **Seed + reset script per demo.** Keep a `seed.py` that puts every device
  into the demo state *and removes what the shots create* (the light added on
  camera, the scene saved on camera). Run it before every full take; takes
  then become repeatable and a failed section can be re-recorded alone.
- **One-shot flows get their own take.** Things that only happen once (first
  sign-in, forced password change, onboarding) are recorded first with
  `setup()` skipped (e.g. an env flag), on a factory-fresh device.
- **Log in during `setup()`, not on camera**, for every origin the demo
  visits (device APIs via `page.request`, third-party UIs such as Home
  Assistant through their own login form). Sessions persist in the context.
- **Embedded servers are slow; wait on selectors, not time.** Lazy chunks
  served by a microcontroller can take seconds. Wait for the element the next
  action needs (`waitFor()` on a toolbar, a canvas node, a heading).
- **Prefer accessible names.** Survey each screen with
  `locator("main").ariaSnapshot()` and pick roles/names from it. Segmented
  controls are often `role="radio"`, not buttons; use `exact: true` for short
  names such as "Light"/"Dark"; tabs are `role="tab"`.
- **Third-party apps: pick the most deterministic page.** A device or entity
  page with explicit switches beats a dashboard whose layout depends on the
  viewport.
- **Clean stale integration state first** (e.g. retained MQTT discovery
  messages left by test runs), or it shows up in the demo.
- **Redact at section start**, via `"redact"` in demo.json, for anything
  visible in the first frame (network names, MAC addresses).

## Music

Optional. `--music file.mp3` (or `"music"` in demo.json) loops the bed under
the whole video with a 2 s fade-in, 3 s fade-out, volume `music_volume` and
loudness normalisation to -20 LUFS. Use only tracks you are licensed to use
(royalty-free libraries, your own work). Without music the video carries a
silent AAC track so every platform accepts it.

## From demo to narrated tutorial

The demo recordings are reusable as B-roll for the narrated mode: once the
narration mp3s exist, a tutorial beat can play a recorded clip segment
(trimmed with ffmpeg to the beat's scheduled duration) instead of a motion
graphic. Write the narration scripts from the same section list so the two
videos stay structurally aligned.

## Failure table

| symptom | cause | fix |
|---|---|---|
| `playwright not found` | no Playwright reachable | set `DEMO_NODE_MODULES` or `npm i -D playwright` |
| clip starts on a spinner | data loads after `start` | add `await demo.page.waitForSelector(...)` before the first caption |
| caption appears after the action | `caption()` called after `click()` | call it before the action |
| tiny UI text | `deviceScaleFactor` 1.0 | use 1.25–1.5 |
| cursor missing on one page | full reload wiped the overlay before boot | add `await demo.wait(0.3)` after navigation; overlay re-attaches itself |
| black/transparent gaps after compose | caption track shorter than clip | re-run `overlays <id>` (track length comes from the recording JSON) |
| `overlay` filter alpha looks grey | track rendered without `-t` | `overlays --force <id>` (CaptionTrack is always transparent) |
| `pycairo`/`manimpango` fail to build | system Python without headers | use a uv-managed Python: `uv venv --python 3.12 --python-preference only-managed` then `PKG_CONFIG_PATH=$(python -c 'import sys;print(sys.base_prefix)')/lib/pkgconfig uv pip install manim` |

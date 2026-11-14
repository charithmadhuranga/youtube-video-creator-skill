"""Content spec for every narration segment.

Each segment pairs one narration markdown with its audio file. Its ``beats``
are visual units; every beat claims a paragraph range ``paras: [start, end)``
(a half-open slice of the script's paragraphs). The ranges must tile the
script exactly -- ``timing.build_schedule`` enforces that, then allocates real
seconds from the audio duration proportionally to each range's character
weight.

So the numbers in ``paras`` are the only sync input: change them and the
visual timing moves with the narration. Beat text is written to be shorter
than the narration it covers (the narrator says more than the card shows).

This example ships with fixture narration in ``narration/`` (3 segments,
5 + 6 + 3 paragraphs). Replace the text, the files and the beats with your
own script -- keep the tiling rule and everything downstream just works.
"""

# Render + mux order. Every narration markdown must be verified word-for-word
# against its mp3 (see references/narration-sync.md) before you trust it.
ORDER = [
    "intro",
    "ch1",
    "end",
]

SEGMENTS: dict[str, dict] = {
    # ---------------------------------------------------------------- intro
    "intro": {
        "id": "intro",
        "title": "Series intro",
        "script": "narration/intro.md",
        "audio": "narration/intro.mp3",
        "beats": [
            {"type": "title", "paras": (0, 2),
             "eyebrow": "Episode 01",
             "text": "A Tour of the Pipeline",
             "sub": "From narration script to finished video"},
            {"type": "statement", "paras": (2, 4),
             "text": "Every word of narration drives a visual beat",
             "sub": "Synchronised to the real audio duration"},
            {"type": "bullets", "paras": (4, 5),
             "heading": "In this series",
             "items": ["Narration markdown + mp3 per chapter",
                       "Visual beats scheduled against the audio",
                       "Diagrams drawn in DrawCMS, rendered in Manim"]},
        ],
    },

    # ----------------------------------------------------------------- ch1
    "ch1": {
        "id": "ch1",
        "number": 1,
        "title": "The Pipeline",
        "script": "narration/ch1.md",
        "audio": "narration/ch1.mp3",
        "beats": [
            {"type": "title", "paras": (0, 1),
             "eyebrow": "Chapter 01",
             "text": "The Pipeline",
             "sub": "Script to finished video"},
            {"type": "bullets", "paras": (1, 3),
             "heading": "Two inputs",
             "items": ["Narration markdown - what to show",
                       "Narration audio - how long to show it"]},
            {"type": "pipeline", "paras": (3, 4),
             "heading": "The build pipeline",
             "steps": ["Split script", "Schedule beats",
                       "Render scenes", "Mux + concat"]},
            # Two consecutive beats on the same diagram + heading: the second
            # reuses the on-screen wrapper and animates the highlight change
            # instead of re-entering the diagram.
            {"type": "architecture", "paras": (4, 5),
             "diagram": "example-architecture",
             "heading": "How the pieces fit",
             "nodes": ["script", "schedule", "renderer"],
             "edges": ["script>schedule", "schedule>renderer"]},
            {"type": "architecture", "paras": (5, 6),
             "diagram": "example-architecture",
             "heading": "How the pieces fit",
             "nodes": ["audio", "muxer", "viewer"],
             "edges": ["audio>muxer", "muxer>viewer"]},
        ],
    },

    # ----------------------------------------------------------------- end
    "end": {
        "id": "end",
        "title": "Outro",
        "script": "narration/end.md",
        "audio": "narration/end.mp3",
        "beats": [
            {"type": "statement", "paras": (0, 2),
             "text": "That is the whole pipeline",
             "sub": "Rewrite the script, retune the beats, rebuild"},
            {"type": "outro", "paras": (2, 3),
             "text": "Thanks for watching",
             "sub": "Subscribe for more"},
        ],
    },
}

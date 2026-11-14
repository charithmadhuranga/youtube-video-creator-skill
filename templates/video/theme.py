"""Visual theme for the tutorial videos.

Rebrand this palette to match the product the videos are about — matching the
product's look is the point. Every colour below is sampled from the app's own
theme; change them together, not one at a time.
"""

# --- palette (verbatim from the app) -------------------------------------
BG = "#0d1520"          # THEME bg_dark
PANEL = "#182433"       # THEME bg_panel
CARD = "#223140"        # THEME bg_card
INPUT = "#2b3a4c"       # THEME bg_input
ACCENT = "#00b4d8"      # THEME accent        — primary cyan
ACCENT_HOVER = "#0096c7"  # THEME accent_hover
ACCENT_DIM = "#0a5c74"  # THEME accent_dim
FOCUS = "#48cae4"       # THEME focus_border  — highlight glow
SUCCESS = "#2ecc71"     # THEME success
WARNING = "#f39c12"     # THEME warning
DANGER = "#e74c3c"      # THEME danger
TEXT = "#ffffff"        # THEME text
TEXT_DIM = "#c6d4e0"    # THEME text_dim
TEXT_MUTED = "#93a5b8"  # THEME text_muted
BORDER = "#2e4057"      # THEME border

# --- typography ----------------------------------------------------------
# DejaVu ships with the Linux font stack used for rendering; a missing font
# makes Manim fall back silently, which is why these are pinned.
FONT = "DejaVu Sans"
FONT_MONO = "DejaVu Sans Mono"

# --- layout --------------------------------------------------------------
FRAME_W, FRAME_H = 1920, 1080
MARGIN = 0.6                      # side margin in Manim units
CONTENT_TOP = 2.55                # top of the content area (below the header)
CONTENT_BOTTOM = -2.65            # bottom of the content area (above the bar)

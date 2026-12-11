"""Central theme for PocketCloud (colours, sizes, fonts).

All values come from the Assignment 1 style guide and Assignment 2 report.
Keep every colour and size here so the whole app looks consistent.
"""

# --- Colours (hex) ---
PRIMARY = "#2563EB"      # important buttons, active tabs, links
BACKGROUND = "#FFFFFF"   # main surface
BACKGROUND_ALT = "#F7FAFE"
SECONDARY = "#E5E7EB"    # dividers, borders, inactive areas
TEXT = "#17283B"         # main text colour
ERROR = "#DC2626"        # form error messages
WHITE = "#FFFFFF"

# Extra tints derived from the main palette (pressed states, captions, highlight cards)
PRIMARY_DARK = "#1D4ED8"  # pressed filled button
HIGHLIGHT = "#E8EFFC"     # light blue card (e.g. "Laptop: Connected")
TEXT_MUTED = "#6B7A8D"    # captions and inactive tabs

# --- Sizes (plain numbers; components will convert them with dp()/sp()) ---
CORNER_RADIUS_DP = 12    # cards and buttons
MARGIN_DP = 16
GAP_DP = 8
MIN_TOUCH_DP = 48        # NFR03: minimum touch target 48 x 48 dp

FONT_HEADER_SP = 22
FONT_BODY_SP = 16
FONT_CAPTION_SP = 13

FONT_NAME = "Roboto"


def hex_to_rgba(hex_colour, alpha=1.0):
    """Convert '#RRGGBB' to the (r, g, b, a) tuple Kivy uses (values 0 to 1)."""
    h = hex_colour.lstrip("#")
    if len(h) != 6:
        raise ValueError("Colour must look like #RRGGBB")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return (r, g, b, alpha)

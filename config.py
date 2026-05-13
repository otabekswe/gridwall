CELL_SIZE = 120
GRID_ROWS = 6
GRID_COLS = 6

SIDE_PANEL_WIDTH = 360
WINDOW_WIDTH = GRID_COLS * CELL_SIZE + SIDE_PANEL_WIDTH
WINDOW_HEIGHT = GRID_ROWS * CELL_SIZE

# Rendering runs at 60 FPS for smooth visuals
FPS = 60

# Agent takes this many steps per second (adjustable with +/- keys)
STEPS_PER_SECOND = 4
MIN_STEPS_PER_SECOND = 1
MAX_STEPS_PER_SECOND = 60

# Pause at end of episode (in seconds)
EPISODE_PAUSE_DURATION = 0.5

MAX_STEPS_PER_EPISODE = 100

ACTIONS = {
    0: (-1, 0),  # UP
    1: (1, 0),   # DOWN
    2: (0, -1),  # LEFT
    3: (0, 1),   # RIGHT
}

ACTION_NAMES = {
    0: "UP",
    1: "DOWN",
    2: "LEFT",
    3: "RIGHT",
}

# ─── Dark Theme Palette ─────────────────────────────────────────────

# Backgrounds
BG_PRIMARY = (18, 18, 24)
BG_PANEL = (24, 24, 32)
BG_CARD = (32, 32, 44)

# Grid
GRID_LINE = (40, 40, 52)
CELL_EMPTY = (28, 28, 38)

# Walls
WALL_COLOR = (50, 50, 62)
WALL_HIGHLIGHT = (62, 62, 74)

# Goal — Emerald
GOAL_COLOR = (16, 185, 129)
GOAL_GLOW = (16, 185, 129, 40)

# Trap — Crimson
TRAP_COLOR = (239, 68, 68)
TRAP_GLOW = (239, 68, 68, 40)

# Start — Amber
START_COLOR = (245, 158, 11)
START_GLOW = (245, 158, 11, 40)

# Agent
AGENT_COLOR = (99, 102, 241)
AGENT_HIGHLIGHT = (139, 142, 255)
AGENT_SHADOW = (60, 62, 180)

# Policy arrows
ARROW_COLOR = (148, 163, 184)
ARROW_HIGH_Q = (129, 230, 180)

# Text
TEXT_PRIMARY = (226, 232, 240)
TEXT_SECONDARY = (148, 163, 184)
TEXT_MUTED = (100, 116, 139)
TEXT_ACCENT = (99, 102, 241)

# Accent
ACCENT = (99, 102, 241)
ACCENT_LIGHT = (139, 142, 255)
SUCCESS_COLOR = (16, 185, 129)
DANGER_COLOR = (239, 68, 68)

# Episode-end flash
FLASH_SUCCESS = (16, 185, 129)
FLASH_FAILURE = (239, 68, 68)

# Legacy aliases (keep for compatibility)
WHITE = (245, 245, 245)
BLACK = (20, 20, 20)
GRAY = (190, 190, 190)
DARK_GRAY = (90, 90, 90)
BLUE = (80, 140, 255)
GREEN = (80, 200, 120)
RED = (230, 80, 80)
ORANGE = (245, 170, 70)
PURPLE = (160, 100, 220)

"""
config.py — MechaWorks Platform global configuration constants.
All application-wide settings, paths, and defaults are defined here.
No hardcoded strings should appear elsewhere in the application.
"""

from pathlib import Path

# ── Application Identity ────────────────────────────────────────────────────
APP_NAME: str = "MechaWorks Platform"
APP_VERSION: str = "0.1.0"
APP_AUTHOR: str = "Chiheb BEN JEDDOU"
APP_DESCRIPTION: str = "Modular Mechanical & Structural Engineering Desktop Platform"
APP_WEBSITE: str = "https://mechaworks.io"

# ── Directory Layout ────────────────────────────────────────────────────────
ROOT_DIR: Path = Path(__file__).resolve().parent
DATA_DIR: Path = ROOT_DIR / "data"
SESSION_DIR: Path = ROOT_DIR / "sessions"
REPORTS_DIR: Path = ROOT_DIR / "reports"
LOGS_DIR: Path = ROOT_DIR / "logs"
THEMES_DIR: Path = ROOT_DIR / "app" / "themes"

# Ensure runtime directories exist
for _d in (SESSION_DIR, REPORTS_DIR, LOGS_DIR):
    _d.mkdir(exist_ok=True)

# ── Default User Settings ───────────────────────────────────────────────────
DEFAULT_UNIT_SYSTEM: str = "SI"          # "SI" | "IMPERIAL"
DEFAULT_THEME: str = "dark"              # "dark" | "light"
DEFAULT_LANGUAGE: str = "EN"            # "EN" | "FR"
DEFAULT_DECIMAL_PLACES: int = 3
DEFAULT_SAFETY_FACTOR_DISPLAY: bool = True

# ── Window Defaults ─────────────────────────────────────────────────────────
WINDOW_MIN_WIDTH: int = 1280
WINDOW_MIN_HEIGHT: int = 800
SIDEBAR_DEFAULT_WIDTH: int = 260
SIDEBAR_MIN_WIDTH: int = 200
SIDEBAR_MAX_WIDTH: int = 400

# ── Data Sub-paths ──────────────────────────────────────────────────────────
SECTIONS_DIR: Path = DATA_DIR / "sections"
MATERIALS_DIR: Path = DATA_DIR / "materials"
BOLTS_DIR: Path = DATA_DIR / "bolts"
PIPES_DIR: Path = DATA_DIR / "pipes"
FLANGES_DIR: Path = DATA_DIR / "flanges"
LIFTING_DIR: Path = DATA_DIR / "lifting"
STANDARDS_DIR: Path = DATA_DIR / "standards"
SCHEMA_DIR: Path = DATA_DIR / "schema"

# ── Autosave ────────────────────────────────────────────────────────────────
AUTOSAVE_INTERVAL_SECONDS: int = 120
MAX_RECENT_PROJECTS: int = 10

# ── Standards Supported ─────────────────────────────────────────────────────
SUPPORTED_STANDARDS: list = [
    "ASME VIII Div.1", "ASME VIII Div.2", "ASME B31.3", "ASME B16.5",
    "EN 13445", "EN 1993", "EN 1991",
    "AISC 360", "AISC 341",
    "API 650", "API 620", "API 2000",
    "DNV 2.7-1", "EN 12079", "ISO 4301",
    "AWS D1.1", "ISO 9606",
]

# ── Unit Systems Map ─────────────────────────────────────────────────────────
UNIT_SYSTEMS: dict = {
    "SI": {
        "force": "N",
        "moment": "N·m",
        "pressure": "MPa",
        "length": "mm",
        "temperature": "°C",
        "stress": "MPa",
        "mass": "kg",
    },
    "IMPERIAL": {
        "force": "lbf",
        "moment": "lbf·ft",
        "pressure": "psi",
        "length": "in",
        "temperature": "°F",
        "stress": "ksi",
        "mass": "lb",
    },
}

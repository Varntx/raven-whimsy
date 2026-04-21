from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

CATEGORIES = ["count", "line_style", "border", "shape"]
DIFFICULTY_TO_RULE_COUNT = {
    "easy": 1,
    "medium": 2,
    "hard": 3,
    "hard_plus": 3,
}

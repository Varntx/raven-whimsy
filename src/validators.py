from __future__ import annotations

from src.models import TileSpec


def validate_guess(tile: TileSpec) -> bool:
    return 1 <= tile.count <= 3

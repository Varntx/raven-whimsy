from __future__ import annotations

import random

from src.models import CharacterMapping, Clue, TileSpec


def generate_clues(
    tile: TileSpec,
    mapping: CharacterMapping,
    lexicon: dict,
    silent_character: str | None = None,
) -> list[Clue]:
    clues: list[Clue] = []
    for category, character_id in mapping.category_to_character.items():
        if silent_character == character_id:
            clues.append(Clue(character_id=character_id, category=category, text="..."))
            continue
        value = getattr(tile, category)
        choices = lexicon[category][str(value) if category == "count" else value]
        text = random.choice(choices)
        clues.append(Clue(character_id=character_id, category=category, text=text))
    return clues

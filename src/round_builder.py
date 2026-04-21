from __future__ import annotations

import random
from typing import Literal

from src.config import CATEGORIES, DIFFICULTY_TO_RULE_COUNT
from src.models import CharacterMapping, Clue, RoundState, RuleSet, TileSpec
from src.narrative import generate_clues


DOMAIN = {
    "count": [1, 2, 3],
    "line_style": ["straight", "wavy"],
    "border": ["none", "square", "circle"],
    "shape": ["line", "dot", "triangle"],
}


def _category_grid_values(category: str, active: bool) -> tuple[list[list], dict]:
    values = DOMAIN[category]
    n = len(values)
    start = random.randrange(n)
    # Affine pattern keeps row/column transforms coherent like classic matrices.
    if active:
        step_row = random.randrange(n)
        step_col = random.randrange(n)
        if step_row == 0 and step_col == 0:
            step_row = 1 % n
    else:
        step_row = random.choice([0, 1 % n])
        step_col = random.choice([0, 1 % n])

    grid_idx = [
        [(start + r * step_row + c * step_col) % n for c in range(3)]
        for r in range(3)
    ]
    metadata = {
        "start": start,
        "step_row": step_row,
        "step_col": step_col,
        "domain_size": n,
        "active": active,
    }
    return [[values[idx] for idx in row] for row in grid_idx], metadata


def _build_coherent_grid(active_categories: list[str]) -> tuple[list[list[TileSpec]], dict[str, dict]]:
    value_maps: dict[str, list[list]] = {}
    pattern_meta: dict[str, dict] = {}
    for category in CATEGORIES:
        values, meta = _category_grid_values(category, category in active_categories)
        value_maps[category] = values
        pattern_meta[category] = meta

    grid: list[list[TileSpec]] = []
    for r in range(3):
        row: list[TileSpec] = []
        for c in range(3):
            row.append(
                TileSpec(
                    count=value_maps["count"][r][c],
                    line_style=value_maps["line_style"][r][c],
                    border=value_maps["border"][r][c],
                    shape=value_maps["shape"][r][c],
                )
            )
        grid.append(row)
    return grid, pattern_meta


def build_round_block(
    difficulty: Literal["easy", "medium", "hard", "hard_plus"],
    characters: list[dict],
    lexicon: dict,
    seed: int | None = None,
) -> list[RoundState]:
    if seed is not None:
        random.seed(seed)

    chosen_characters = random.sample([c["id"] for c in characters], k=4)
    random.shuffle(chosen_characters)
    mapping = CharacterMapping(
        round_block_id=f"{difficulty}_{random.randint(1000, 9999)}",
        category_to_character={cat: chosen_characters[i] for i, cat in enumerate(CATEGORIES)},
    )

    active_count = DIFFICULTY_TO_RULE_COUNT[difficulty]
    rounds: list[RoundState] = []
    silent_character = random.choice(chosen_characters) if difficulty == "hard_plus" else None

    for round_idx in range(1, 4):
        active_categories = random.sample(CATEGORIES, k=active_count)
        rule_type = random.choice(["identity", "accumulation", "attribute_shift"])
        rules = RuleSet(rule_type=rule_type, active_categories=active_categories)

        coherent_grid, pattern_meta = _build_coherent_grid(active_categories)
        grid: list[list[TileSpec | None]] = [[tile for tile in row] for row in coherent_grid]

        expected_answer = grid[2][2]
        assert expected_answer is not None
        grid[2][2] = None

        silent = silent_character if (difficulty == "hard_plus" and round_idx == 3) else None
        tile_clues: list[list[list[Clue] | None]] = [[None for _ in range(3)] for _ in range(3)]
        for r in range(3):
            for c in range(3):
                tile = grid[r][c]
                if tile is None:
                    tile_clues[r][c] = None
                else:
                    tile_clues[r][c] = generate_clues(tile, mapping, lexicon, silent)

        # Keep a default clue list for compatibility with existing UI flow.
        clues = tile_clues[0][0] if tile_clues[0][0] is not None else []
        fingerprint_bits = []
        for category in CATEGORIES:
            meta = pattern_meta[category]
            on_off = "A" if meta["active"] else "P"
            fingerprint_bits.append(
                f"{category}:{on_off}(s{meta['start']},r{meta['step_row']},c{meta['step_col']})"
            )
        pattern_debug_label = (
            f"{rules.rule_type} | active: {', '.join(rules.active_categories)} | "
            f"{' ; '.join(fingerprint_bits)}"
        )

        rounds.append(
            RoundState(
                difficulty=difficulty,
                round_index=round_idx,
                grid=grid,
                mapping=mapping,
                tile_clues=tile_clues,
                clues=clues,
                rules=rules,
                pattern_debug_label=pattern_debug_label,
                expected_answer=expected_answer,
                silent_character=silent,
            )
        )
    return rounds

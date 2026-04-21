from __future__ import annotations

from src.models import RoundState, TileSpec


def is_correct(user_tile: TileSpec, expected_tile: TileSpec) -> bool:
    return user_tile == expected_tile


def difficulty_score(round_state: RoundState) -> int:
    rule_complexity = {"identity": 20, "accumulation": 30, "attribute_shift": 40}[round_state.rules.rule_type]
    active_categories = len(round_state.rules.active_categories) * 8
    memory = 25 if round_state.silent_character else 0
    distractor = 10
    return min(100, rule_complexity + active_categories + memory + distractor)

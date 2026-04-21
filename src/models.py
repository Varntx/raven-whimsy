from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


CountType = Literal[1, 2, 3]
LineStyle = Literal["straight", "wavy"]
BorderType = Literal["none", "square", "circle"]
ShapeType = Literal["line", "dot", "triangle"]
RuleType = Literal["identity", "accumulation", "attribute_shift"]
Difficulty = Literal["easy", "medium", "hard", "hard_plus"]


class TileSpec(BaseModel):
    count: CountType
    line_style: LineStyle
    border: BorderType
    shape: ShapeType


class RuleSet(BaseModel):
    rule_type: RuleType
    active_categories: list[str] = Field(default_factory=list)


class CharacterMapping(BaseModel):
    round_block_id: str
    category_to_character: dict[str, str]


class Clue(BaseModel):
    character_id: str
    category: str
    text: str


class RoundState(BaseModel):
    difficulty: Difficulty
    round_index: int
    grid: list[list[TileSpec | None]]
    mapping: CharacterMapping
    tile_clues: list[list[list[Clue] | None]]
    clues: list[Clue]
    rules: RuleSet
    pattern_debug_label: str = ""
    silent_character: str | None = None
    expected_answer: TileSpec

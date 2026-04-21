from __future__ import annotations

from src.models import RuleSet, TileSpec


def _shift_border(value: str) -> str:
    order = ["none", "square", "circle"]
    return order[(order.index(value) + 1) % len(order)]


def _shift_shape(value: str) -> str:
    order = ["line", "dot", "triangle"]
    return order[(order.index(value) + 1) % len(order)]


def _shift_line_style(value: str) -> str:
    return "wavy" if value == "straight" else "straight"


def _apply_for_category(category: str, t1: TileSpec, t2: TileSpec, rule_type: str):
    if rule_type == "identity":
        return getattr(t2, category)
    if rule_type == "accumulation":
        if category == "count":
            return min(3, t1.count + t2.count)
        return getattr(t2, category)
    if rule_type == "attribute_shift":
        value = getattr(t2, category)
        if category == "border":
            return _shift_border(value)
        if category == "shape":
            return _shift_shape(value)
        if category == "line_style":
            return _shift_line_style(value)
        if category == "count":
            return min(3, value + 1)
    return getattr(t2, category)


def infer_missing_tile(tile1: TileSpec, tile2: TileSpec, rules: RuleSet) -> TileSpec:
    data = tile2.model_dump()
    for category in rules.active_categories:
        data[category] = _apply_for_category(category, tile1, tile2, rules.rule_type)
    return TileSpec(**data)

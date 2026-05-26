"""Helpers for report builder column selection order."""
import json

from .gujarati_labels import ALL_COLUMNS

_VALID = frozenset(ALL_COLUMNS)


def normalize_column_order(col_order: list, selected_cols: list) -> list:
    """
    Keep only selected columns in drag-and-drop order (DOM order from column_order).
    Appends any selected column missing from col_order at the end.
    """
    selected_set = set(selected_cols or [])
    seen: set[str] = set()
    result: list[str] = []
    for col in col_order or []:
        if col in selected_set and col in _VALID and col not in seen:
            result.append(col)
            seen.add(col)
    for col in selected_cols or []:
        if col in _VALID and col not in seen:
            result.append(col)
            seen.add(col)
    return result


def parse_column_order_from_post(post) -> list:
    raw = post.get('column_order', '[]')
    try:
        col_order = json.loads(raw) if raw else []
    except (json.JSONDecodeError, TypeError):
        col_order = []
    if not isinstance(col_order, list):
        col_order = []
    return normalize_column_order(col_order, post.getlist('columns'))

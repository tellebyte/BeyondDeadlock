"""Formatting helpers for matrices, vectors and trace text (no GUI code)."""
from __future__ import annotations


def default_resource_name(index):
    return chr(65 + index) if index < 26 else f"R{index + 1}"


def fmt_list(vec):
    """[3, 3, 2]"""
    return "[" + ", ".join(str(v) for v in vec) + "]"


def fmt_flags(flags):
    """[F, T, F] - compact Finish flags."""
    return "[" + ", ".join("T" if f else "F" for f in flags) + "]"


def fmt_bool_list(flags):
    """[False, True, False] - full Finish flags."""
    return "[" + ", ".join("True" if f else "False" for f in flags) + "]"


def fmt_vec(resources, vec):
    """A: 3 · B: 3 · C: 2  (falls back to a plain list if names do not match)."""
    if not vec:
        return "—"
    if resources and len(resources) == len(vec):
        return "  ·  ".join(f"{r}: {v}" for r, v in zip(resources, vec))
    return fmt_list(vec)


def fmt_sequence(sequence):
    return " → ".join(sequence)


def fmt_comparison(resources, need, work):
    """A: 7 > 3 | B: 4 > 3 | C: 3 > 2  - one entry per resource."""
    parts = []
    for j in range(len(work)):
        name = resources[j] if resources and j < len(resources) else str(j)
        op = "<=" if need[j] <= work[j] else ">"
        parts.append(f"{name}: {need[j]} {op} {work[j]}")
    return " | ".join(parts)

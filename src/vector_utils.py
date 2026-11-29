"""Vector comparison and arithmetic helpers used by the Banker's Algorithm engine.

Everything here is pure (inputs are never modified) and has no GUI dependency.
"""
from __future__ import annotations


def vec_leq(a, b):
    """Component-wise comparison: True when a[j] <= b[j] for every j."""
    return all(x <= y for x, y in zip(a, b))


def vec_flags(a, b):
    """Per-component result of a[j] <= b[j] (used to show *why* a check failed)."""
    return [x <= y for x, y in zip(a, b)]


def vec_add(a, b):
    return [x + y for x, y in zip(a, b)]


def vec_sub(a, b):
    return [x - y for x, y in zip(a, b)]


def is_zero(vec):
    return not any(vec)


def has_negative(vec):
    return any(x < 0 for x in vec)


def column_sums(matrix, width):
    """Sum of each column of a matrix (used for Σ Allocation)."""
    return [sum(row[j] for row in matrix) for j in range(width)]


def copy_matrix(matrix):
    return [list(row) for row in matrix]


def matrix_sub(a, b):
    """Element-wise a - b (used for Need = Max - Allocation)."""
    return [[a[i][j] - b[i][j] for j in range(len(a[i]))] for i in range(len(a))]


def resize_matrix(matrix, rows, cols, fill=0):
    """Return a rows x cols matrix keeping every overlapping value."""
    return [
        [matrix[i][j] if i < len(matrix) and j < len(matrix[i]) else fill for j in range(cols)]
        for i in range(rows)
    ]

"""Data structures and system-state models for the Banker's Algorithm simulator."""
from __future__ import annotations

from dataclasses import dataclass, field

MAX_PROCESSES = 12
MAX_RESOURCES = 8


# ------------------------------------------------------------
# Results produced by the engine
# ------------------------------------------------------------

@dataclass
class SafetyStep:
    """One Need <= Work comparison made by the safety algorithm."""
    step_number: int
    pass_number: int
    process: str
    need: list
    work_before: list
    work_after: list
    can_finish: bool
    comparison: str          # per-resource "Need <= Work" evaluation text
    reason: str
    finish_flags: list


@dataclass
class SafetyResult:
    is_safe: bool
    safe_sequence: list
    unfinished: list
    steps: list
    final_work: list = field(default_factory=list)


@dataclass
class RequestCheck:
    name: str
    passed: bool
    detail: str


@dataclass
class RequestResult:
    approved: bool
    decision: str            # "GRANT", "WAIT" or "DENY"
    stage: str
    message: str
    checks: list
    tentative_available: list | None
    tentative_allocation: list | None
    tentative_need: list | None
    safety: SafetyResult | None


# ------------------------------------------------------------
# System state (the user's inputs)
# ------------------------------------------------------------

@dataclass
class SystemState:
    """The inputs of the problem: resource names, Total, Allocation and Max."""
    resources: list
    total: list
    allocation: list
    maximum: list

    @property
    def processes(self):
        return [f"P{i}" for i in range(len(self.allocation))]

    @property
    def process_count(self):
        return len(self.allocation)

    @property
    def resource_count(self):
        return len(self.resources)

    def copy(self):
        return SystemState(
            list(self.resources), list(self.total),
            [list(r) for r in self.allocation], [list(r) for r in self.maximum],
        )


# ------------------------------------------------------------
# Sample inputs (INPUTS ONLY - every output is computed by banker_logic)
# ------------------------------------------------------------

@dataclass
class Example:
    name: str
    description: str
    state: SystemState
    request: tuple | None = None     # (process_index, request_vector) for the request dialog


EXAMPLES = [
    Example(
        "Classic textbook 5x3 (safe)",
        "Silberschatz textbook example.",
        SystemState(
            ["A", "B", "C"], [10, 5, 7],
            [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]],
            [[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]],
        ),
        (1, [1, 0, 2]),
    ),
    Example(
        "Safe state 5x4",
        "Five processes, four resource types, a safe sequence exists.",
        SystemState(
            ["A", "B", "C", "D"], [3, 14, 12, 12],
            [[0, 0, 1, 2], [1, 0, 0, 0], [1, 3, 5, 4], [0, 6, 3, 2], [0, 0, 1, 4]],
            [[0, 0, 1, 2], [1, 7, 5, 0], [2, 3, 5, 6], [0, 6, 5, 2], [0, 6, 5, 6]],
        ),
        None,
    ),
    Example(
        "Unsafe state 3x2",
        "Three processes, two resource types, no process can ever finish.",
        SystemState(
            ["A", "B"], [3, 3],
            [[1, 1], [1, 1], [1, 0]],
            [[3, 3], [3, 3], [3, 2]],
        ),
        None,
    ),
    Example(
        "Resource request 4x3",
        "Four processes, three resource types; P1 asks for [1, 0, 2].",
        SystemState(
            ["A", "B", "C"], [10, 5, 7],
            [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1]],
            [[7, 5, 3], [3, 2, 2], [9, 0, 2], [4, 2, 2]],
        ),
        (1, [1, 0, 2]),
    ),
]

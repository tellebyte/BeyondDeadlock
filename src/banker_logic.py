"""Core Banker's Algorithm: Need, Available, Safety algorithm and Request checking.

No GUI code and no hidden state: every method is a pure function of its inputs
(inputs are never modified).
"""
from __future__ import annotations

from banker_format import fmt_comparison, fmt_list
from banker_models import RequestCheck, RequestResult, SafetyResult, SafetyStep
from vector_utils import (
    column_sums, copy_matrix, has_negative, is_zero, matrix_sub,
    vec_add, vec_flags, vec_leq, vec_sub,
)


class BankersEngine:
    # --------------------------------------------------------
    # Derived values
    # --------------------------------------------------------

    @staticmethod
    def calculate_need(maximum, allocation):
        """Need[i][j] = Max[i][j] - Allocation[i][j]"""
        return matrix_sub(maximum, allocation)

    @staticmethod
    def calculate_available(total, allocation):
        """Available[j] = Total[j] - sum of column j of Allocation.
        Returns (allocated_totals, available)."""
        allocated = column_sums(allocation, len(total))
        return allocated, vec_sub(total, allocated)

    # --------------------------------------------------------
    # Input validation
    # --------------------------------------------------------

    @staticmethod
    def validate_state(total, allocation, maximum, resources=None):
        p_count, r_count = len(allocation), len(total)

        def rname(j):
            return resources[j] if resources and j < len(resources) else f"resource {j}"

        if p_count == 0 or r_count == 0:
            return False, "Enter at least one process and one resource type."
        if len(maximum) != p_count:
            return False, "Max matrix must have the same number of rows as Allocation."
        if has_negative(total):
            return False, "Total supply cannot be negative."

        for i in range(p_count):
            if len(allocation[i]) != r_count or len(maximum[i]) != r_count:
                return False, f"Column count mismatch in P{i}."
            for j in range(r_count):
                if allocation[i][j] < 0 or maximum[i][j] < 0:
                    return False, f"Negative value at P{i}, {rname(j)}."
                if allocation[i][j] > maximum[i][j]:
                    return False, f"P{i}: Allocation exceeds Max on {rname(j)}."
                if maximum[i][j] > total[j]:
                    return False, f"P{i}: Max claim exceeds Total supply on {rname(j)}."

        allocated, _ = BankersEngine.calculate_available(total, allocation)
        for j in range(r_count):
            if allocated[j] > total[j]:
                return False, f"Allocated units of {rname(j)} exceed its Total supply."
        return True, "Valid"

    # --------------------------------------------------------
    # Safety algorithm
    # --------------------------------------------------------

    @staticmethod
    def safety_check(allocation, need, available, processes, resources=None):
        """
        Banker's Safety Algorithm.
          Work = Available;  Finish[i] = False for every process
          repeat: find an unfinished Pi with Need[i] <= Work (component-wise)
                  Work = Work + Allocation[i];  Finish[i] = True
          safe  <=>  every Finish[i] is True

        The scan restarts from the first unfinished process after every
        completion, and every single comparison is recorded in `steps`.
        """
        work = list(available)
        finish = [False] * len(processes)
        safe_sequence, steps = [], []
        step_no, pass_no = 1, 0

        while not all(finish):
            pass_no += 1
            found = False
            for i, proc in enumerate(processes):
                if finish[i]:
                    continue
                before = list(work)
                ok = vec_leq(need[i], work)
                comparison = fmt_comparison(resources, need[i], work)
                if ok:
                    work = vec_add(work, allocation[i])
                    finish[i] = True
                    safe_sequence.append(proc)
                    steps.append(SafetyStep(
                        step_no, pass_no, proc, list(need[i]), before, list(work), True,
                        comparison,
                        "Need <= Work: finishes, Work = Work + Allocation, Finish = True",
                        list(finish)))
                    step_no += 1
                    found = True
                    break                       # restart the scan
                steps.append(SafetyStep(
                    step_no, pass_no, proc, list(need[i]), before, list(work), False,
                    comparison,
                    "Need > Work on some resource: skipped, Work and Finish unchanged",
                    list(finish)))
                step_no += 1
            if not found:
                break

        unfinished = [processes[i] for i, done in enumerate(finish) if not done]
        return SafetyResult(not unfinished, safe_sequence, unfinished, steps, list(work))

    # --------------------------------------------------------
    # Resource-request algorithm
    # --------------------------------------------------------

    @staticmethod
    def check_resource_request(process_index, request, allocation, need, available,
                               processes, resources=None):
        """
        Pure: never modifies its inputs; the caller commits `tentative_*` on GRANT.
          1. Request <= Need       else DENY  (process exceeded its Max claim)
          2. Request <= Available  else WAIT
          3. Tentative state, then safety algorithm:
             safe -> GRANT, unsafe -> WAIT (tentative state discarded)
        """
        proc = processes[process_index]
        m = len(available)
        checks = []

        if len(request) != m or has_negative(request):
            return RequestResult(False, "DENY", "Validation",
                                 "Request needs one non-negative whole number per resource.",
                                 checks, None, None, None, None)
        if is_zero(request):
            return RequestResult(False, "DENY", "Validation",
                                 "Request is all zeros; enter at least one unit.",
                                 checks, None, None, None, None)

        need_ok = vec_leq(request, need[process_index])
        checks.append(RequestCheck(
            "1. Request <= Need", need_ok,
            f"{fmt_list(request)} <= {fmt_list(need[process_index])}  ->  "
            f"{'PASS' if need_ok else 'FAIL'}"))
        if not need_ok:
            return RequestResult(False, "DENY", "1. Request <= Need",
                                 f"DENY: {proc} requested more than its remaining Need "
                                 f"(it exceeded its maximum claim).",
                                 checks, None, None, None, None)

        avail_ok = vec_leq(request, available)
        checks.append(RequestCheck(
            "2. Request <= Available", avail_ok,
            f"{fmt_list(request)} <= {fmt_list(available)}  ->  "
            f"{'PASS' if avail_ok else 'FAIL'}"))
        if not avail_ok:
            return RequestResult(False, "WAIT", "2. Request <= Available",
                                 f"WAIT: not enough Available units right now for {proc}.",
                                 checks, None, None, None, None)

        t_avail = vec_sub(available, request)
        t_alloc = copy_matrix(allocation)
        t_need = copy_matrix(need)
        t_alloc[process_index] = vec_add(t_alloc[process_index], request)
        t_need[process_index] = vec_sub(t_need[process_index], request)

        safety = BankersEngine.safety_check(t_alloc, t_need, t_avail, processes, resources)
        checks.append(RequestCheck(
            "3. Tentative state is safe", safety.is_safe,
            ("SAFE, sequence " + " -> ".join(safety.safe_sequence)) if safety.is_safe
            else "UNSAFE STATE, blocked: " + ", ".join(safety.unfinished)))

        if safety.is_safe:
            return RequestResult(True, "GRANT", "3. Safety check",
                                 f"GRANT: giving {fmt_list(request)} to {proc} leaves the "
                                 f"system in a safe state.",
                                 checks, t_avail, t_alloc, t_need, safety)
        return RequestResult(False, "WAIT", "3. Safety check",
                             f"WAIT: granting {fmt_list(request)} to {proc} would be an UNSAFE "
                             f"STATE; the tentative state was discarded.",
                             checks, t_avail, t_alloc, t_need, safety)

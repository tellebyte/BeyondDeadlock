"""Step-by-step formula and algorithm guide (with a live-computed worked example)."""
from __future__ import annotations

import tkinter as tk

from banker_format import fmt_list, fmt_sequence
from banker_gui import bullet_list, code_box, image_label, matrix_table
from banker_logic import BankersEngine
from banker_models import EXAMPLES
from pages.base import BasePage
from theme import FONTS, PALETTE, LightCard

STEPS = [
    ("Step 1 — Enter the inputs",
     "In the Simulator choose the number of processes and resource types, name the resources, then fill "
     "in the Total vector, the Allocation matrix and the Max matrix. Rules checked before running:",
     ["All values are whole numbers ≥ 0.", "Allocation ≤ Max for every cell.",
      "Max ≤ Total for every resource.", "Σ Allocation of a resource ≤ its Total."],
     None, "Step1.jpg", PALETTE["cobalt"]),
    ("Step 2 — Compute Need and Available",
     "The program derives two things from the inputs:",
     [],
     "Need[i][j]      = Max[i][j] − Allocation[i][j]\n"
     "Available[j]    = Total[j] − Σ_i Allocation[i][j]\n"
     "Work            = Available\n"
     "Finish[i]       = False   (for every process)",
     "Step2.jpg", PALETTE["indigo"]),
    ("Step 3 — Run the Safety Algorithm",
     "Repeat until no more processes can be chosen:",
     [],
     "1. Find an unfinished process Pi with Need[i] ≤ Work (every resource).\n"
     "2. Pretend Pi runs to completion:  Work = Work + Allocation[i]\n"
     "3. Mark Finish[i] = True and append Pi to the safe sequence.\n"
     "4. Restart the scan from the first unfinished process.\n\n"
     "All Finish = True  →  SAFE STATE (print the safe sequence)\n"
     "Otherwise          →  UNSAFE STATE",
     "Step3.jpg", PALETTE["emerald"]),
    ("Step 4 — Test a Resource Request",
     "Open 'Resource Request' in the Simulator, pick a process and enter the requested units:",
     ["1) Request ≤ Need?  If not → DENY (process exceeded its maximum claim).",
      "2) Request ≤ Available?  If not → WAIT.",
      "3) Tentatively set Available −= Request, Allocation += Request, Need −= Request, then run the safety "
      "algorithm. Safe → GRANT. Unsafe → WAIT and the tentative state is discarded."],
     None, "Step4.jpg", PALETTE["amber"]),
]


class HowPage(BasePage):
    title = "How It Works"
    subtitle = "Formulas and the Banker's Algorithm, step by step"

    def build(self):
        for heading, intro, bullets, code, img, accent in STEPS:
            card = LightCard(self.body, heading, None, accent=accent)
            card.pack(fill="x", pady=(0, 12))
            row = tk.Frame(card.body, bg=PALETTE["bg_card"])
            row.pack(fill="x")
            text = tk.Frame(row, bg=PALETTE["bg_card"])
            text.pack(side="left", fill="both", expand=True)
            lbl = image_label(row, img, max_width=260, max_height=200)
            wrap = 640 if lbl else 980
            tk.Label(text, text=intro, font=FONTS.ui, fg=PALETTE["ink_secondary"],
                     bg=PALETTE["bg_card"], wraplength=wrap, justify="left").pack(anchor="w", pady=(0, 6))
            bullet_list(text, bullets, wrap=wrap)
            if code:
                code_box(text, code)
            if lbl:
                lbl.pack(side="right", padx=(16, 0))

        self._worked_example()

    def _worked_example(self):
        """Computed live by the engine from the classic example inputs (nothing hard-coded)."""
        ex = EXAMPLES[0]
        s = ex.state
        need = BankersEngine.calculate_need(s.maximum, s.allocation)
        allocated, available = BankersEngine.calculate_available(s.total, s.allocation)
        res = BankersEngine.safety_check(s.allocation, need, available, s.processes, s.resources)

        card = LightCard(self.body, "Worked example (computed live)",
                         f"{ex.name}.  Total = {fmt_list(s.total)},  Available = {fmt_list(available)}",
                         accent=PALETTE["indigo"])
        card.pack(fill="x", pady=(0, 12))
        trio = tk.Frame(card.body, bg=PALETTE["bg_card"])
        trio.pack(fill="x")
        for c, (ttl, mat) in enumerate([("ALLOCATION", s.allocation), ("MAX", s.maximum), ("NEED", need)]):
            trio.grid_columnconfigure(c, weight=1, uniform="wx")
            cell = tk.Frame(trio, bg=PALETTE["bg_card"])
            cell.grid(row=0, column=c, sticky="nsew", padx=(0 if c == 0 else 6, 0 if c == 2 else 6))
            tk.Label(cell, text=ttl, font=FONTS.ui_xs, fg=PALETTE["indigo"],
                     bg=PALETTE["bg_card"]).pack(anchor="w", pady=(0, 4))
            matrix_table(cell, s.processes, s.resources, mat, compact=True)
        verdict = ("SAFE STATE  →  " + fmt_sequence(res.safe_sequence)) if res.is_safe else "UNSAFE STATE"
        tk.Label(card.body, text=f"Result: {verdict}", font=FONTS.mono_bold,
                 fg=PALETTE["emerald"] if res.is_safe else PALETTE["crimson"],
                 bg=PALETTE["bg_card"]).pack(anchor="w", pady=(12, 0))

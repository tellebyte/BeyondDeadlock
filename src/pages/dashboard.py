"""Dashboard: summary metrics and visual charts for the current system."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from banker_format import fmt_list, fmt_vec
from banker_gui import chip_row, draw_grouped_bars, draw_resource_bars, info_row
from pages.base import BasePage
from theme import FONTS, PALETTE, LightCard, make_button


class DashboardPage(BasePage):
    title = "Dashboard"
    subtitle = "Summary metrics and charts for the current system"

    def on_show(self):
        super().on_show()
        self.clear_body()
        self._render()

    # ------------------------------------------------------------
    def _render(self):
        app = self.app
        if not app.has_state:
            card = LightCard(self.body, "No system loaded",
                             "Run the Simulator first, or load a sample to see the dashboard.",
                             accent=PALETTE["amber"])
            card.pack(fill="x")
            row = tk.Frame(card.body, bg=PALETTE["bg_card"])
            row.pack(anchor="w")
            make_button(row, "Load Classic Example", lambda: app.load_example(0, "Dashboard")).pack(side="left", padx=(0, 8))
            make_button(row, "Open Simulator", lambda: app.navigate("Simulator"),
                        PALETTE["cobalt"], False).pack(side="left")
            return

        state, res = app.state, app.safety
        safe = res.is_safe

        # ---- KPI cards ----
        kpis = [
            ("PROCESSES", str(state.process_count), PALETTE["cobalt"]),
            ("RESOURCE TYPES", str(state.resource_count), PALETTE["indigo"]),
            ("AVAILABLE UNITS", str(sum(app.available)), PALETTE["emerald"]),
            ("STATE", "SAFE" if safe else "UNSAFE", PALETTE["emerald"] if safe else PALETTE["crimson"]),
        ]
        grid = tk.Frame(self.body, bg=PALETTE["bg_app"])
        grid.pack(fill="x", pady=(0, 14))
        for i, (lbl, val, col) in enumerate(kpis):
            grid.grid_columnconfigure(i, weight=1, uniform="kpi")
            c = tk.Frame(grid, bg=PALETTE["bg_card"], highlightthickness=1,
                         highlightbackground=PALETTE["border"])
            c.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0))
            tk.Frame(c, bg=col, height=3).pack(fill="x")
            inner = tk.Frame(c, bg=PALETTE["bg_card"])
            inner.pack(fill="both", expand=True, padx=16, pady=12)
            tk.Label(inner, text=lbl, font=FONTS.ui_xs, fg=PALETTE["ink_muted"], bg=PALETTE["bg_card"]).pack(anchor="w")
            tk.Label(inner, text=val, font=FONTS.stat, fg=col, bg=PALETTE["bg_card"]).pack(anchor="w", pady=(2, 0))

        # ---- snapshot + chart ----
        cols = tk.Frame(self.body, bg=PALETTE["bg_app"])
        cols.pack(fill="x", pady=(0, 14))
        cols.grid_columnconfigure(0, weight=1, uniform="dash")
        cols.grid_columnconfigure(1, weight=1, uniform="dash")

        snap = LightCard(cols, "System Snapshot", "Totals, free capacity and result of the safety check",
                         accent=PALETTE["emerald"])
        snap.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        info_row(snap.body, "Total", fmt_vec(state.resources, state.total))
        info_row(snap.body, "Allocated", fmt_vec(state.resources, app.allocated_totals), PALETTE["amber"])
        info_row(snap.body, "Available", fmt_vec(state.resources, app.available), PALETTE["emerald"])
        info_row(snap.body, "Result", "SAFE STATE" if safe else "UNSAFE STATE",
                 PALETTE["emerald"] if safe else PALETTE["crimson"])
        draw_resource_bars(snap.body, state.resources, app.allocated_totals, state.total)

        chart = LightCard(cols, "Allocation vs Remaining Need",
                          "Total units per process (sum across all resource types)", accent=PALETTE["cobalt"])
        chart.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        draw_grouped_bars(chart.body, state.processes, [
            ("Allocation", [sum(r) for r in state.allocation], PALETTE["cobalt"]),
            ("Need", [sum(r) for r in app.need], PALETTE["amber"]),
        ])

        # ---- safe sequence ----
        seq = LightCard(self.body, "Safe Sequence" if safe else "UNSAFE STATE",
                        "Order in which the processes can run to completion" if safe
                        else "No unfinished process satisfies Need ≤ Work",
                        accent=PALETTE["emerald"] if safe else PALETTE["crimson"])
        seq.pack(fill="x", pady=(0, 14))
        seq.title_lbl.configure(fg=PALETTE["emerald"] if safe else PALETTE["crimson"])
        if res.safe_sequence:
            chip_row(seq.body, res.safe_sequence, PALETTE["emerald"], PALETTE["emerald_soft"])
        if res.unfinished:
            tk.Label(seq.body, text="Blocked processes:", font=FONTS.ui_bold, fg=PALETTE["ink_secondary"],
                     bg=PALETTE["bg_card"]).pack(anchor="w", pady=(8, 2))
            chip_row(seq.body, res.unfinished, PALETTE["crimson"], PALETTE["crimson_soft"], arrows=False)

        # ---- Work progression ----
        done = [s for s in res.steps if s.can_finish]
        if done:
            prog = LightCard(self.body, "Work Vector Progression",
                             "Work after each process finishes and releases its Allocation",
                             accent=PALETTE["indigo"])
            prog.pack(fill="x")
            cols_ = ("order", "proc", "before", "released", "after")
            tv = ttk.Treeview(prog.body, columns=cols_, show="headings", style="Light.Treeview",
                              height=len(done))
            for cid, ttl, w in [("order", "ORDER", 70), ("proc", "PROCESS", 90),
                                ("before", "WORK BEFORE", 150), ("released", "ALLOCATION RELEASED", 190),
                                ("after", "WORK AFTER", 150)]:
                tv.heading(cid, text=ttl)
                tv.column(cid, width=w, anchor="center", stretch=True)
            for n, s in enumerate(done, 1):
                idx = state.processes.index(s.process)
                tv.insert("", "end", values=(n, s.process, fmt_list(s.work_before),
                                             fmt_list(state.allocation[idx]), fmt_list(s.work_after)))
            tv.pack(fill="x")

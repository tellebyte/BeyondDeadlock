
"""Main Safety Simulator page with an embedded Resource Request panel."""
from __future__ import annotations

import csv
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from banker_format import (
    default_resource_name,
    fmt_bool_list,
    fmt_flags,
    fmt_list,
    fmt_sequence,
)
from banker_gui import matrix_table, trace_table, vector_table
from banker_logic import BankersEngine
from banker_models import EXAMPLES, MAX_PROCESSES, MAX_RESOURCES, SystemState
from pages.base import BasePage
from theme import FONTS, PALETTE, LightCard, make_button


def _entry(parent, var, width=6, accent=PALETTE["cobalt"]):
    return tk.Entry(
        parent,
        textvariable=var,
        font=FONTS.mono,
        fg=PALETTE["ink_primary"],
        bg=PALETTE["bg_surface"],
        insertbackground=accent,
        relief="flat",
        highlightthickness=1,
        highlightbackground=PALETTE["border_strong"],
        width=width,
        justify="center",
    )


def _parse_int(text, what):
    try:
        return int(str(text).strip())
    except ValueError:
        raise ValueError(
            f"{what} must be a whole number (got '{text}')."
        ) from None


# ============================================================
# SIMULATOR PAGE
# ============================================================

class SimulatorPage(BasePage):
    title = "Simulator"
    subtitle = (
        "Enter the system, run the Banker's Safety Algorithm, "
        "and test resource requests"
    )

    def build(self):
        self.name_vars = []
        self.total_vars = []
        self.alloc_vars = []
        self.max_vars = []

        self.walk_index = 0
        self.current_example = None
        self.step_detail_lbl = None
        self.request_panel = None
        self.has_valid_safety_result = False

        self._building_inputs = False

        self.p_var = tk.StringVar(value="5")
        self.r_var = tk.StringVar(value="3")
        self.example_var = tk.StringVar(value=EXAMPLES[0].name)

        self._build_config_card()

        self.input_host = tk.Frame(
            self.body,
            bg=PALETTE["bg_app"]
        )
        self.input_host.pack(fill="x", pady=(12, 0))

        self._build_action_bar()

        self.request_host = tk.Frame(
            self.body,
            bg=PALETTE["bg_app"]
        )

        self.result_host = tk.Frame(
            self.body,
            bg=PALETTE["bg_app"]
        )
        self.result_host.pack(fill="x")

        self.build_tables(5, 3, seed=([], [], [], []))

    # --------------------------------------------------------
    # INPUT VALIDATION STATUS
    # --------------------------------------------------------

    def _watch_input_variables(self):
        """Mark the previous safety result as outdated when inputs change."""
        variables = (
            self.name_vars
            + self.total_vars
            + [
                var
                for row in self.alloc_vars
                for var in row
            ]
            + [
                var
                for row in self.max_vars
                for var in row
            ]
        )

        for var in variables:
            var.trace_add(
                "write",
                self._on_input_changed
            )

    def _on_input_changed(self, *_args):
        if self._building_inputs:
            return

        self.has_valid_safety_result = False

        self.status_lbl.configure(
            text="  CHECK REQUIRED  ",
            fg=PALETTE["cobalt"],
            bg=PALETTE["cobalt_soft"],
        )

        self.app.status_lbl.configure(
            text=(
                "●  SIMULATOR   •   "
                "CHECK REQUIRED   •   BANKER'S ALGORITHM"
            )
        )

        if self.request_panel is not None:
            self.request_panel.refresh_state_message()
            self.request_panel.refresh_controls()

    # --------------------------------------------------------
    # CONFIGURATION
    # --------------------------------------------------------

    def _build_config_card(self):
        card = LightCard(
            self.body,
            "System Configuration",
            f"Up to {MAX_PROCESSES} processes and "
            f"{MAX_RESOURCES} resource types. "
            "Change the counts and press 'Build Tables'; "
            "existing values are kept.",
            accent=PALETTE["cobalt"],
        )
        card.pack(fill="x")

        row = tk.Frame(card.body, bg=PALETTE["bg_card"])
        row.pack(fill="x")

        for label, var in (
            ("PROCESSES", self.p_var),
            ("RESOURCE TYPES", self.r_var),
        ):
            col = tk.Frame(row, bg=PALETTE["bg_card"])
            col.pack(side="left", padx=(0, 14))

            tk.Label(
                col,
                text=label,
                font=FONTS.ui_xs,
                fg=PALETTE["ink_secondary"],
                bg=PALETTE["bg_card"],
            ).pack(anchor="w")

            entry = _entry(col, var, width=8)
            entry.pack(pady=(4, 0), ipady=5)
            entry.bind(
                "<Return>",
                lambda _e: self._on_build_click()
            )

        make_button(
            row,
            "Build Tables",
            self._on_build_click,
            PALETTE["cobalt"],
            False,
        ).pack(side="left", pady=(18, 0), padx=(0, 26))

        ex_col = tk.Frame(row, bg=PALETTE["bg_card"])
        ex_col.pack(side="left")

        tk.Label(
            ex_col,
            text="SAMPLE INPUTS (inputs only; results are computed)",
            font=FONTS.ui_xs,
            fg=PALETTE["ink_secondary"],
            bg=PALETTE["bg_card"],
        ).pack(anchor="w")

        line = tk.Frame(ex_col, bg=PALETTE["bg_card"])
        line.pack(anchor="w", pady=(4, 0))

        ttk.Combobox(
            line,
            textvariable=self.example_var,
            values=[e.name for e in EXAMPLES],
            state="readonly",
            style="Light.TCombobox",
            width=28,
        ).pack(side="left", padx=(0, 8))

        make_button(
            line,
            "Load & Run",
            self._on_load_click,
            PALETTE["emerald"],
        ).pack(side="left")

    def _on_build_click(self):
        try:
            p = _parse_int(self.p_var.get(), "Process count")
            r = _parse_int(self.r_var.get(), "Resource count")
        except ValueError as err:
            messagebox.showerror("Setup Error", str(err))
            return

        if not (
            1 <= p <= MAX_PROCESSES
            and 1 <= r <= MAX_RESOURCES
        ):
            messagebox.showerror(
                "Setup Error",
                f"Use 1-{MAX_PROCESSES} processes and "
                f"1-{MAX_RESOURCES} resource types."
            )
            return

        self.current_example = None
        self.has_valid_safety_result = False
        self.hide_request_panel()
        self.build_tables(p, r)

        for widget in self.result_host.winfo_children():
            widget.destroy()

        self.app.clear_state()
        self.refresh_status()

        self.app.status_lbl.configure(
            text=(
                "●  SIMULATOR   •   READY FOR INPUT   "
                "•   BANKER'S ALGORITHM"
            )
        )

    def _on_load_click(self):
        for example in EXAMPLES:
            if example.name == self.example_var.get():
                self.load_example(example)
                return

    def _build_action_bar(self):
        bar = tk.Frame(self.body, bg=PALETTE["bg_app"])
        bar.pack(fill="x", pady=12)

        make_button(
            bar,
            "▶  Run Safety Check",
            self.run_safety,
            PALETTE["emerald"],
        ).pack(side="left", padx=(0, 8))

        make_button(
            bar,
            "⇄  Resource Request",
            self.open_request_dialog,
            PALETTE["amber"],
        ).pack(side="left", padx=(0, 8))

        make_button(
            bar,
            "Clear",
            self.clear_all,
            PALETTE["crimson"],
            False,
        ).pack(side="right")

    # --------------------------------------------------------
    # INPUT TABLES
    # --------------------------------------------------------

    def _raw(self):
        return (
            [v.get() for v in self.name_vars],
            [v.get() for v in self.total_vars],
            [[v.get() for v in row] for row in self.alloc_vars],
            [[v.get() for v in row] for row in self.max_vars],
        )

    def build_tables(self, p, r, seed=None):
        self._building_inputs = True

        names, total, alloc, mx = (
            seed if seed is not None else self._raw()
        )

        def cell(matrix, i, j):
            if i < len(matrix) and j < len(matrix[i]):
                return str(matrix[i][j])
            return "0"

        for widget in self.input_host.winfo_children():
            widget.destroy()

        self.name_vars = [
            tk.StringVar(
                value=(
                    str(names[j])
                    if j < len(names)
                    else default_resource_name(j)
                )
            )
            for j in range(r)
        ]

        self.total_vars = [
            tk.StringVar(
                value=str(total[j]) if j < len(total) else "0"
            )
            for j in range(r)
        ]

        self.alloc_vars = [
            [
                tk.StringVar(value=cell(alloc, i, j))
                for j in range(r)
            ]
            for i in range(p)
        ]

        self.max_vars = [
            [
                tk.StringVar(value=cell(mx, i, j))
                for j in range(r)
            ]
            for i in range(p)
        ]

        res_card = LightCard(
            self.input_host,
            "Resources & Total Vector",
            "Resource names are editable; Total is the number "
            "of units that exist.",
            accent=PALETTE["emerald"],
        )
        res_card.pack(fill="x", pady=(0, 12))

        grid = tk.Frame(res_card.body, bg=PALETTE["bg_card"])
        grid.pack(anchor="w")

        tk.Label(
            grid,
            text="NAME",
            font=FONTS.ui_xs,
            fg=PALETTE["ink_muted"],
            bg=PALETTE["bg_card"],
            width=8,
            anchor="w",
        ).grid(row=0, column=0, pady=3)

        tk.Label(
            grid,
            text="TOTAL",
            font=FONTS.ui_xs,
            fg=PALETTE["ink_muted"],
            bg=PALETTE["bg_card"],
            width=8,
            anchor="w",
        ).grid(row=1, column=0, pady=3)

        for j in range(r):
            _entry(
                grid,
                self.name_vars[j],
                accent=PALETTE["cobalt"],
            ).grid(
                row=0,
                column=j + 1,
                padx=3,
                pady=3,
                ipady=5,
            )

            _entry(
                grid,
                self.total_vars[j],
                accent=PALETTE["emerald"],
            ).grid(
                row=1,
                column=j + 1,
                padx=3,
                pady=3,
                ipady=5,
            )

        pair = tk.Frame(self.input_host, bg=PALETTE["bg_app"])
        pair.pack(fill="x")

        pair.grid_columnconfigure(0, weight=1, uniform="mx")
        pair.grid_columnconfigure(1, weight=1, uniform="mx")

        self._matrix_editor(
            pair, "Allocation Matrix", self.alloc_vars,
            0, PALETTE["cobalt"]
        )
        self._matrix_editor(
            pair, "Max Matrix", self.max_vars,
            1, PALETTE["indigo"]
        )

        self._building_inputs = False
        self.has_valid_safety_result = False
        self._watch_input_variables()

        if self.request_panel is not None:
            self.request_panel.refresh_state_message()
            self.request_panel.refresh_controls()

    def _matrix_editor(self, parent, title, vars_, col, accent):
        card = LightCard(
            parent,
            title,
            "Rows = processes, columns = resource types",
            accent=accent,
        )

        card.grid(
            row=0,
            column=col,
            sticky="nsew",
            padx=(
                0 if col == 0 else 8,
                8 if col == 0 else 0,
            ),
        )

        grid = tk.Frame(card.body, bg=PALETTE["bg_card"])
        grid.pack(anchor="w")

        tk.Label(
            grid,
            text="PROC",
            font=FONTS.ui_xs,
            fg=PALETTE["ink_muted"],
            bg=PALETTE["bg_card"],
            width=6,
            anchor="w",
        ).grid(row=0, column=0)

        for j, nv in enumerate(self.name_vars):
            tk.Label(
                grid,
                textvariable=nv,
                font=FONTS.mono_bold,
                fg=accent,
                bg=PALETTE["bg_card"],
                width=6,
            ).grid(row=0, column=j + 1, padx=3)

        for i, row in enumerate(vars_):
            tk.Label(
                grid,
                text=f"P{i}",
                font=FONTS.mono_bold,
                fg=PALETTE["ink_primary"],
                bg=PALETTE["bg_card"],
                width=6,
                anchor="w",
            ).grid(row=i + 1, column=0, pady=3)

            for j, var in enumerate(row):
                _entry(grid, var, accent=accent).grid(
                    row=i + 1,
                    column=j + 1,
                    padx=3,
                    pady=3,
                    ipady=5,
                )

    # --------------------------------------------------------
    # READING INPUTS
    # --------------------------------------------------------

    def _read_state(self):
        names = [v.get().strip() for v in self.name_vars]

        if any(not name for name in names):
            raise ValueError("Every resource needs a name.")

        if len(set(names)) != len(names):
            raise ValueError("Resource names must be unique.")

        total = [
            _parse_int(v.get(), f"Total of {names[j]}")
            for j, v in enumerate(self.total_vars)
        ]

        alloc = [
            [
                _parse_int(v.get(), f"Allocation P{i}/{names[j]}")
                for j, v in enumerate(row)
            ]
            for i, row in enumerate(self.alloc_vars)
        ]

        mx = [
            [
                _parse_int(v.get(), f"Max P{i}/{names[j]}")
                for j, v in enumerate(row)
            ]
            for i, row in enumerate(self.max_vars)
        ]

        return SystemState(names, total, alloc, mx)

    @staticmethod
    def _set_matrix(vars_, values):
        for i, row in enumerate(vars_):
            for j, var in enumerate(row):
                var.set(str(values[i][j]))

    # --------------------------------------------------------
    # MAIN ACTIONS
    # --------------------------------------------------------

    def load_example(self, example):
        state = example.state

        self.current_example = example
        self.p_var.set(str(state.process_count))
        self.r_var.set(str(state.resource_count))
        self.example_var.set(example.name)

        self.has_valid_safety_result = False
        self.hide_request_panel()

        self.build_tables(
            state.process_count,
            state.resource_count,
            seed=(
                state.resources,
                state.total,
                state.allocation,
                state.maximum,
            ),
        )

        self.run_safety()

    def clear_all(self):
        self.current_example = None
        self.has_valid_safety_result = False
        self.hide_request_panel()

        self.build_tables(
            len(self.alloc_vars),
            len(self.name_vars),
            seed=([], [], [], []),
        )

        for widget in self.result_host.winfo_children():
            widget.destroy()

        self.app.clear_state()
        self.refresh_status()

        self.app.status_lbl.configure(
            text=(
                "●  SIMULATOR   •   READY FOR INPUT   "
                "•   BANKER'S ALGORITHM"
            )
        )

    def run_safety(self):
        try:
            state = self._read_state()
        except ValueError as err:
            self.has_valid_safety_result = False

            if self.request_panel is not None:
                self.request_panel.refresh_state_message()
                self.request_panel.refresh_controls()

            messagebox.showerror("Input Error", str(err))
            return False

        ok, msg = BankersEngine.validate_state(
            state.total,
            state.allocation,
            state.maximum,
            state.resources,
        )

        if not ok:
            self.has_valid_safety_result = False

            if self.request_panel is not None:
                self.request_panel.refresh_state_message()
                self.request_panel.refresh_controls()

            messagebox.showerror("Validation Error", msg)
            return False

        # Save the actual scroll position in pixels before rebuilding.
        canvas = self.app.scroll.canvas
        canvas.update_idletasks()

        old_bbox = canvas.bbox("all")

        if old_bbox:
            old_height = old_bbox[3] - old_bbox[1]
            old_top = canvas.yview()[0] * old_height
        else:
            old_top = 0

        self.app.set_state(state)
        self.walk_index = 0
        self.has_valid_safety_result = True

        self._render_results()

        self.refresh_status()
        self.app.set_status_for(self.title)

        if self.request_panel is not None:
            self.request_panel.refresh_state_message()
            self.request_panel.refresh_available()
            self.request_panel.refresh_controls()

        # Restore the same pixel position after layout recalculation.
        def restore_scroll():
            try:
                canvas.update_idletasks()

                new_bbox = canvas.bbox("all")

                if not new_bbox:
                    return

                new_height = new_bbox[3] - new_bbox[1]
                visible_height = canvas.winfo_height()

                max_top = max(0, new_height - visible_height)
                target_top = min(old_top, max_top)

                if new_height > 0:
                    canvas.yview_moveto(target_top / new_height)

            except tk.TclError:
                pass

        # Run after Tkinter has completed the widget layout.
        self.after(50, restore_scroll)

        return True

    def apply_committed_state(self, allocation):
        self._set_matrix(self.alloc_vars, allocation)
        return self.run_safety()

    # --------------------------------------------------------
    # RESOURCE REQUEST PANEL SHOW / HIDE
    # --------------------------------------------------------

    def open_request_dialog(self):
        if self.request_host.winfo_manager():
            self.hide_request_panel()
            return

        if not self.has_valid_safety_result or not self.app.safety:
            messagebox.showinfo(
                "Run Safety Check First",
                "Please click 'Run Safety Check' first. "
                "The Resource Request panel needs a valid "
                "system state before it can be opened."
            )
            return

        if self.request_panel is None:
            self.request_panel = RequestPanel(self, self.app)

        self.request_panel.refresh_state_message()
        self.request_panel.refresh_available()
        self.request_panel.refresh_controls()

        self.request_host.pack(
            fill="x",
            before=self.result_host,
        )

        self.request_panel.pack(
            fill="x",
            pady=(0, 12),
        )

    def hide_request_panel(self):
        if self.request_panel is not None:
            self.request_panel.pack_forget()

        self.request_host.pack_forget()

    # --------------------------------------------------------
    # RESULTS
    # --------------------------------------------------------

    def _render_results(self):
        for widget in self.result_host.winfo_children():
            widget.destroy()

        app = self.app
        host = self.result_host
        res = app.safety
        state = app.state

        good = (
            PALETTE["emerald"]
            if res.is_safe
            else PALETTE["crimson"]
        )

        if res.is_safe:
            sub = (
                "Safe sequence:  "
                + fmt_sequence(res.safe_sequence)
            )
        else:
            sub = (
                "No unfinished process satisfies "
                "Need ≤ Work. Blocked: "
                + ", ".join(res.unfinished)
            )

            if res.safe_sequence:
                sub += (
                    "   (finished before blocking: "
                    + fmt_sequence(res.safe_sequence)
                    + ")"
                )

        banner = LightCard(
            host,
            "SAFE STATE" if res.is_safe else "UNSAFE STATE",
            sub,
            accent=good,
        )
        banner.pack(fill="x", pady=(0, 12))
        banner.title_lbl.configure(fg=good)

        init = LightCard(
            host,
            "1. Initial State",
            "Need = Max − Allocation   •   "
            "Available = Total − column sums of Allocation   "
            "•   Work = Available   "
            "•   Finish = False for every process",
            accent=PALETTE["indigo"],
        )
        init.pack(fill="x", pady=(0, 12))

        vector_table(
            init.body,
            state.resources,
            [
                ("Total", state.total),
                ("Total Allocated", app.allocated_totals),
                ("Available", app.available),
                ("Initial Work", app.available),
            ],
        )

        tk.Label(
            init.body,
            text=(
                "Initial Finish = "
                + fmt_bool_list([False] * state.process_count)
            ),
            font=FONTS.mono_bold,
            fg=PALETTE["ink_secondary"],
            bg=PALETTE["bg_card"],
        ).pack(anchor="w", pady=(8, 10))

        trio = tk.Frame(init.body, bg=PALETTE["bg_card"])
        trio.pack(fill="x")

        matrices = [
            ("ALLOCATION", state.allocation),
            ("MAX", state.maximum),
            ("NEED", app.need),
        ]

        for c, (title, matrix) in enumerate(matrices):
            trio.grid_columnconfigure(c, weight=1, uniform="trio")

            cell = tk.Frame(trio, bg=PALETTE["bg_card"])
            cell.grid(
                row=0,
                column=c,
                sticky="nsew",
                padx=(
                    0 if c == 0 else 6,
                    0 if c == 2 else 6,
                ),
            )

            tk.Label(
                cell,
                text=title,
                font=FONTS.ui_xs,
                fg=PALETTE["indigo"],
                bg=PALETTE["bg_card"],
            ).pack(anchor="w", pady=(0, 4))

            matrix_table(
                cell,
                state.processes,
                state.resources,
                matrix,
                compact=True,
            )

        stepper = LightCard(
            host,
            "2. Step-by-Step Walkthrough",
            "One comparison per step. The scan restarts from "
            "the first unfinished process after each completion.",
            accent=PALETTE["cobalt"],
        )
        stepper.pack(fill="x", pady=(0, 12))

        self.step_detail_lbl = tk.Label(
            stepper.body,
            text="",
            font=FONTS.mono_bold,
            fg=PALETTE["ink_primary"],
            bg=PALETTE["bg_card"],
            justify="left",
            wraplength=1000,
        )
        self.step_detail_lbl.pack(anchor="w", pady=(0, 8))

        ctrl = tk.Frame(stepper.body, bg=PALETTE["bg_card"])
        ctrl.pack(anchor="w")

        make_button(
            ctrl, "← Previous", self._prev_walk,
            PALETTE["cobalt"], False
        ).pack(side="left", padx=(0, 6))

        make_button(
            ctrl, "Next Step →", self._next_walk,
            PALETTE["cobalt"], True
        ).pack(side="left", padx=(0, 6))

        make_button(
            ctrl, "Reset", self._reset_walk,
            PALETTE["cobalt"], False
        ).pack(side="left")

        self._sync_walk_label()

        tbl = LightCard(
            host,
            "3. Full Trace Table",
            f"Final Work = {fmt_list(res.final_work)}",
            accent=PALETTE["indigo"],
        )
        tbl.pack(fill="x", pady=(0, 12))

        trace_table(tbl.body, res.steps)

        make_button(
            tbl.body,
            "Export Trace to CSV",
            self.export_trace_csv,
            PALETTE["indigo"],
            False,
        ).pack(anchor="w", pady=(10, 0))

    # --------------------------------------------------------
    # WALKTHROUGH CONTROLS
    # --------------------------------------------------------

    def _sync_walk_label(self):
        res = self.app.safety

        if not res or not res.steps:
            if self.step_detail_lbl:
                self.step_detail_lbl.configure(
                    text="No trace steps available."
                )
            return

        st = res.steps[
            max(0, min(self.walk_index, len(res.steps) - 1))
        ]

        outcome = (
            "PROCESS FINISHES"
            if st.can_finish
            else "MUST WAIT (skipped)"
        )

        self.step_detail_lbl.configure(
            text=(
                f"Step {st.step_number}/{len(res.steps)}  "
                f"•  Scan {st.pass_number}  "
                f"•  {st.process}  •  {outcome}\n"
                f"Need:  {fmt_list(st.need)}     "
                f"Work before:  {fmt_list(st.work_before)}\n"
                f"Need ≤ Work ?  {st.comparison}\n"
                f"Work after:  {fmt_list(st.work_after)}     "
                f"Finish:  {fmt_bool_list(st.finish_flags)}\n"
                f"{st.reason}"
            ),
            fg=(
                PALETTE["emerald"]
                if st.can_finish
                else PALETTE["crimson"]
            ),
        )

    def _next_walk(self):
        res = self.app.safety

        if res and self.walk_index < len(res.steps) - 1:
            self.walk_index += 1
            self._sync_walk_label()

    def _prev_walk(self):
        if self.walk_index > 0:
            self.walk_index -= 1
            self._sync_walk_label()

    def _reset_walk(self):
        self.walk_index = 0
        self._sync_walk_label()

    # --------------------------------------------------------
    # CSV EXPORT
    # --------------------------------------------------------

    def export_trace_csv(self):
        res = self.app.safety

        if not res:
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile="safety_trace.csv",
            filetypes=[("CSV file", "*.csv")],
        )

        if not path:
            return

        try:
            with open(
                path,
                "w",
                newline="",
                encoding="utf-8"
            ) as f:
                writer = csv.writer(f)

                writer.writerow([
                    "Step",
                    "Scan",
                    "Process",
                    "Need",
                    "Work Before",
                    "Need<=Work",
                    "Work After",
                    "Finish",
                    "Result",
                ])

                for st in res.steps:
                    writer.writerow([
                        st.step_number,
                        st.pass_number,
                        st.process,
                        fmt_list(st.need),
                        fmt_list(st.work_before),
                        st.comparison,
                        fmt_list(st.work_after),
                        fmt_flags(st.finish_flags),
                        st.reason,
                    ])

                writer.writerow([])

                writer.writerow([
                    "Result",
                    (
                        "SAFE: " + " -> ".join(res.safe_sequence)
                    )
                    if res.is_safe
                    else "UNSAFE STATE",
                ])

            messagebox.showinfo(
                "Exported",
                f"Trace saved to:\n{path}"
            )

        except OSError as err:
            messagebox.showerror("Export failed", str(err))


# ============================================================
# RESOURCE REQUEST PANEL
# ============================================================

class RequestPanel(tk.Frame):
    """Embedded Resource Request interface."""

    def __init__(self, page, app):
        super().__init__(
            page.request_host,
            bg=PALETTE["bg_app"]
        )

        self.page = page
        self.app = app

        self.entries = []
        self.entry_widgets = []
        self.request_buttons = []

        tk.Label(
            self,
            text="Resource Request",
            font=FONTS.title,
            fg=PALETTE["ink_primary"],
            bg=PALETTE["bg_app"],
        ).pack(anchor="w", pady=(8, 2))

        tk.Label(
            self,
            text=(
                "Evaluate a process request using the "
                "Banker's Resource Request Algorithm."
            ),
            font=FONTS.ui,
            fg=PALETTE["ink_secondary"],
            bg=PALETTE["bg_app"],
        ).pack(anchor="w", pady=(0, 12))

        self.status_box = tk.Frame(
            self,
            bg=PALETTE["bg_card"],
            highlightthickness=1,
            highlightbackground=PALETTE["border"],
        )
        self.status_box.pack(fill="x", pady=(0, 12))

        self.status_title = tk.Label(
            self.status_box,
            text="",
            font=FONTS.h2,
            bg=PALETTE["bg_card"],
        )
        self.status_title.pack(
            anchor="w",
            padx=14,
            pady=(10, 2),
        )

        self.status_message = tk.Label(
            self.status_box,
            text="",
            font=FONTS.ui,
            fg=PALETTE["ink_primary"],
            bg=PALETTE["bg_card"],
            justify="left",
            wraplength=1000,
        )
        self.status_message.pack(
            anchor="w",
            padx=14,
            pady=(0, 10),
        )

        self.req_card = LightCard(
            self,
            "Submit Request",
            "Enter the resource units requested by a process.",
            accent=PALETTE["cobalt"],
        )
        self.req_card.pack(fill="x", pady=(0, 12))

        self._build_request_inputs()

        self.out_card = LightCard(
            self,
            "Decision Output",
            "The result of your resource request will appear here.",
            accent=PALETTE["indigo"],
        )
        self.out_card.pack(fill="x")

        self.out_host = tk.Frame(
            self.out_card.body,
            bg=PALETTE["bg_card"]
        )
        self.out_host.pack(fill="x")

        self._show_initial_output()
        self.refresh_state_message()
        self.refresh_available()
        self.refresh_controls()

    # --------------------------------------------------------
    # REQUEST INPUTS
    # --------------------------------------------------------

    def _build_request_inputs(self):
        top = tk.Frame(
            self.req_card.body,
            bg=PALETTE["bg_card"]
        )
        top.pack(fill="x")

        tk.Label(
            top,
            text="PROCESS",
            font=FONTS.ui_xs,
            fg=PALETTE["ink_secondary"],
            bg=PALETTE["bg_card"],
        ).pack(side="left", padx=(0, 6))

        suggestion = (
            self.page.current_example.request
            if self.page.current_example
            else None
        )

        use_suggestion = bool(
            suggestion
            and suggestion[0] < self.app.state.process_count
            and len(suggestion[1]) == self.app.state.resource_count
        )

        default_process = (
            self.app.processes[suggestion[0]]
            if use_suggestion
            else self.app.processes[0]
        )

        self.proc_var = tk.StringVar(value=default_process)

        self.process_combo = ttk.Combobox(
            top,
            textvariable=self.proc_var,
            values=self.app.processes,
            state="readonly",
            style="Light.TCombobox",
            width=8,
        )
        self.process_combo.pack(side="left")

        self.grid = tk.Frame(
            self.req_card.body,
            bg=PALETTE["bg_card"]
        )
        self.grid.pack(fill="x", pady=(12, 0))

        for j, name in enumerate(self.app.resources):
            cell = tk.Frame(
                self.grid,
                bg=PALETTE["bg_card"]
            )
            cell.grid(
                row=j // 4,
                column=j % 4,
                sticky="w",
                padx=(0, 18),
                pady=4,
            )

            tk.Label(
                cell,
                text=name,
                font=FONTS.mono_bold,
                fg=PALETTE["cobalt"],
                bg=PALETTE["bg_card"],
            ).pack(side="left", padx=(0, 6))

            value = (
                str(suggestion[1][j])
                if use_suggestion
                else "0"
            )

            sv = tk.StringVar(value=value)

            entry_widget = _entry(cell, sv)
            entry_widget.pack(side="left", ipady=5)

            self.entries.append(sv)
            self.entry_widgets.append(entry_widget)

        btns = tk.Frame(
            self.req_card.body,
            bg=PALETTE["bg_card"]
        )
        btns.pack(fill="x", pady=(14, 0))

        test_button = make_button(
            btns,
            "Test Request (no changes)",
            lambda: self._run(False),
            PALETTE["cobalt"],
            False,
        )
        test_button.pack(side="left", padx=(0, 8))

        grant_button = make_button(
            btns,
            "Grant if Safe (commit)",
            lambda: self._run(True),
            PALETTE["emerald"],
        )
        grant_button.pack(side="left", padx=(0, 8))

        self.request_buttons = [
            test_button,
            grant_button,
        ]

        make_button(
            btns,
            "Close Section",
            self.page.hide_request_panel,
            PALETTE["cobalt"],
            False,
        ).pack(side="right")

    # --------------------------------------------------------
    # STATUS MESSAGE AND CONTROL STATES
    # --------------------------------------------------------

    def refresh_state_message(self):
        if not self.page.has_valid_safety_result:
            self.status_box.configure(
                highlightbackground=PALETTE["amber"]
            )
            self.status_title.configure(
                text="!  SAFETY CHECK REQUIRED",
                fg=PALETTE["amber"],
            )
            self.status_message.configure(
                text=(
                    "The system inputs have changed since the last "
                    "Safety Check, or the current inputs have not "
                    "been checked yet. Run Safety Check again before "
                    "submitting a resource request."
                )
            )

        else:
            safety = self.app.safety

            if safety and safety.is_safe:
                self.status_box.configure(
                    highlightbackground=PALETTE["emerald"]
                )
                self.status_title.configure(
                    text="✓  SYSTEM IS SAFE",
                    fg=PALETTE["emerald"],
                )
                self.status_message.configure(
                    text=(
                        "The current system has a safe sequence. "
                        "You may submit a resource request. "
                        "The program will check whether granting "
                        "that request keeps the system safe."
                    )
                )
            else:
                self.status_box.configure(
                    highlightbackground=PALETTE["crimson"]
                )
                self.status_title.configure(
                    text="⚠  SYSTEM IS UNSAFE",
                    fg=PALETTE["crimson"],
                )
                self.status_message.configure(
                    text=(
                        "The current system has no safe sequence. "
                        "Resource requests are disabled while the "
                        "system is unsafe. Review your Allocation "
                        "and Maximum values, correct the system state, "
                        "and run the Safety Check again."
                    )
                )

        self.refresh_controls()

    def refresh_controls(self):
        """Enable request controls only when the latest state is safe."""
        safety = self.app.safety

        enabled = bool(
            self.page.has_valid_safety_result
            and safety
            and safety.is_safe
        )

        self.process_combo.configure(
            state="readonly" if enabled else "disabled"
        )

        entry_state = "normal" if enabled else "disabled"

        for entry_widget in self.entry_widgets:
            entry_widget.configure(state=entry_state)

        button_state = "normal" if enabled else "disabled"

        for button in self.request_buttons:
            button.configure(state=button_state)

    def refresh_available(self):
        if not self.app.state:
            return

        self.req_card.subtitle_lbl.configure(
            text=(
                "Available right now: "
                + str(self.app.available)
                + "    •    Enter the units requested by a process."
            )
        )

    def _show_initial_output(self):
        for widget in self.out_host.winfo_children():
            widget.destroy()

        tk.Label(
            self.out_host,
            text=(
                "Choose a process and enter the requested units. "
                "Then select Test Request or Grant if Safe."
            ),
            font=FONTS.ui,
            fg=PALETTE["ink_secondary"],
            bg=PALETTE["bg_card"],
            justify="left",
            wraplength=1000,
        ).pack(anchor="w")

    # --------------------------------------------------------
    # RUN REQUEST
    # --------------------------------------------------------

    def _run(self, commit):
        # Do not process requests using outdated safety results.
        if not self.page.has_valid_safety_result:
            self.refresh_state_message()
            self.refresh_controls()

            messagebox.showwarning(
                "Safety Check Required",
                "Your system inputs have changed. "
                "Run Safety Check again before submitting a request.",
                parent=self.winfo_toplevel(),
            )
            return

        if not self.app.safety or not self.app.safety.is_safe:
            self.refresh_state_message()
            self.refresh_controls()
            self._show_blocked_message()
            return

        try:
            vec = [
                _parse_int(
                    value.get(),
                    f"Request for {self.app.resources[j]}"
                )
                for j, value in enumerate(self.entries)
            ]
        except ValueError as err:
            messagebox.showerror(
                "Invalid Request",
                str(err),
                parent=self.winfo_toplevel(),
            )
            return

        proc = self.proc_var.get()

        if proc not in self.app.processes:
            messagebox.showerror(
                "Invalid Process",
                "Please select a valid process.",
                parent=self.winfo_toplevel(),
            )
            return

        idx = self.app.processes.index(proc)

        out = BankersEngine.check_resource_request(
            idx,
            vec,
            self.app.state.allocation,
            self.app.need,
            self.app.available,
            self.app.processes,
            self.app.resources,
        )

        committed = False

        if commit and out.approved:
            updated = self.page.apply_committed_state(
                out.tentative_allocation
            )

            if not updated:
                return

            committed = True
            self.refresh_state_message()
            self.refresh_available()
            self.refresh_controls()

        self._render(proc, vec, out, committed)

    def _show_blocked_message(self):
        for widget in self.out_host.winfo_children():
            widget.destroy()

        tk.Label(
            self.out_host,
            text="REQUEST NOT PROCESSED",
            font=FONTS.h2,
            fg=PALETTE["crimson"],
            bg=PALETTE["bg_card"],
        ).pack(anchor="w", pady=(0, 6))

        tk.Label(
            self.out_host,
            text=(
                "The current system is already unsafe. "
                "The Resource Request Algorithm requires a safe "
                "starting state before it can test a new request. "
                "No resources were allocated or changed."
            ),
            font=FONTS.ui,
            fg=PALETTE["ink_primary"],
            bg=PALETTE["bg_card"],
            justify="left",
            wraplength=1000,
        ).pack(anchor="w")

    # --------------------------------------------------------
    # DISPLAY REQUEST DECISION
    # --------------------------------------------------------

    def _render(self, proc, vec, out, committed):
        body = self.out_host

        for widget in body.winfo_children():
            widget.destroy()

        def line(
            text,
            color=PALETTE["ink_primary"],
            font=None,
        ):
            tk.Label(
                body,
                text=text,
                font=font or FONTS.mono,
                fg=color,
                bg=PALETTE["bg_card"],
                justify="left",
                anchor="w",
                wraplength=1000,
            ).pack(anchor="w", pady=2)

        line(
            f"Process {proc} requests {fmt_list(vec)}",
            font=FONTS.mono_bold,
        )

        for chk in out.checks:
            line(
                f"{'✓' if chk.passed else '✕'}  "
                f"{chk.name}:  {chk.detail}",
                (
                    PALETTE["emerald"]
                    if chk.passed
                    else PALETTE["crimson"]
                ),
            )

        if out.tentative_available is not None:
            i = self.app.processes.index(proc)

            tk.Frame(
                body,
                bg=PALETTE["border"],
                height=1,
            ).pack(fill="x", pady=8)

            line(
                "Tentative state (request pretended granted):",
                PALETTE["indigo"],
                FONTS.mono_bold,
            )

            line(
                f"Available       = "
                f"{fmt_list(out.tentative_available)}"
            )
            line(
                f"Allocation[{proc}]  = "
                f"{fmt_list(out.tentative_allocation[i])}"
            )
            line(
                f"Need[{proc}]        = "
                f"{fmt_list(out.tentative_need[i])}"
            )

        if out.safety:
            tk.Frame(
                body,
                bg=PALETTE["border"],
                height=1,
            ).pack(fill="x", pady=8)

            verdict = (
                "SAFE STATE  →  "
                + fmt_sequence(out.safety.safe_sequence)
                if out.safety.is_safe
                else "UNSAFE STATE"
            )

            line(
                "Safety result: " + verdict,
                (
                    PALETTE["emerald"]
                    if out.safety.is_safe
                    else PALETTE["crimson"]
                ),
                FONTS.mono_bold,
            )

            trace_table(body, out.safety.steps)

        color = (
            PALETTE["emerald"]
            if out.approved
            else (
                PALETTE["crimson"]
                if out.decision == "DENY"
                else PALETTE["amber"]
            )
        )

        soft = (
            PALETTE["emerald_soft"]
            if out.approved
            else (
                PALETTE["crimson_soft"]
                if out.decision == "DENY"
                else PALETTE["amber_soft"]
            )
        )

        box = tk.Frame(body, bg=soft)
        box.pack(fill="x", pady=(12, 0))

        tk.Label(
            box,
            text=f"DECISION: {out.decision}",
            font=FONTS.h2,
            fg=color,
            bg=soft,
        ).pack(anchor="w", padx=14, pady=(10, 0))

        extra = ""

        if committed:
            extra = (
                " State committed: Allocation, Need and "
                "Available were updated in the simulator."
            )
        elif out.approved:
            extra = (
                " Test only: the system state was not changed."
            )

        tk.Label(
            box,
            text=out.message + extra,
            font=FONTS.ui,
            fg=PALETTE["ink_primary"],
            bg=soft,
            wraplength=1000,
            justify="left",
        ).pack(anchor="w", padx=14, pady=(2, 10))

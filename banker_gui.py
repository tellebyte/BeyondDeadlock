
"""GUI helper widgets & layout utilities shared by every page."""
from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import ttk

from banker_format import fmt_list
from theme import FONTS, PALETTE

IMAGE_DIR = Path(__file__).resolve().parent / "images"
_image_cache = {}


# ------------------------------------------------------------
# Scrolling container
# ------------------------------------------------------------

class ScrollFrame(tk.Frame):
    """Vertically scrollable container. Put widgets in `.inner`."""

    _wheel_installed = False

    def __init__(self, parent, bg):
        super().__init__(parent, bg=bg)

        self._scrollregion_job = None

        self.canvas = tk.Canvas(
            self,
            bg=bg,
            highlightthickness=0,
            bd=0,
        )

        self.vbar = ttk.Scrollbar(
            self,
            orient="vertical",
            command=self.canvas.yview,
        )

        self.canvas.configure(
            yscrollcommand=self.vbar.set,
        )

        self.vbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.inner = tk.Frame(
            self.canvas,
            bg=bg,
        )

        self._win = self.canvas.create_window(
            (0, 0),
            window=self.inner,
            anchor="nw",
        )

        # Update the scroll region after the inner frame changes size.
        self.inner.bind(
            "<Configure>",
            self._on_inner_configure,
        )

        # Keep the inner frame as wide as the visible canvas.
        self.canvas.bind(
            "<Configure>",
            self._on_canvas_configure,
        )

        if not ScrollFrame._wheel_installed:
            for seq in (
                "<MouseWheel>",
                "<Button-4>",
                "<Button-5>",
            ):
                self.bind_all(
                    seq,
                    ScrollFrame._on_wheel,
                )

            ScrollFrame._wheel_installed = True

    # --------------------------------------------------------
    # SCROLL REGION MANAGEMENT
    # --------------------------------------------------------

    def _on_inner_configure(self, _event=None):
        """
        Schedule a scroll-region update.

        Multiple Configure events are combined into one update.
        """
        if self._scrollregion_job is not None:
            try:
                self.after_cancel(self._scrollregion_job)
            except tk.TclError:
                pass

        self._scrollregion_job = self.after_idle(
            self._refresh_scrollregion
        )

    def _refresh_scrollregion(self):
        """
        Update the scroll region without changing the user's
        current vertical position.

        The old scroll position is saved in pixels, not as a
        percentage. This is important when result widgets are
        destroyed and rebuilt.
        """
        self._scrollregion_job = None

        try:
            # Get the previous scroll region before replacing it.
            old_region = self.canvas.cget("scrollregion")

            old_height = 0

            if old_region:
                try:
                    values = [
                        float(value)
                        for value in self.canvas.tk.splitlist(
                            old_region
                        )
                    ]

                    if len(values) == 4:
                        old_height = max(
                            0,
                            values[3] - values[1],
                        )

                except (ValueError, tk.TclError):
                    old_height = 0

            # Save the current scroll offset in actual pixels.
            current_view = self.canvas.yview()

            if old_height > 0 and current_view:
                old_position = current_view[0] * old_height
            else:
                old_position = 0

            # Calculate and apply the new scroll region.
            bbox = self.canvas.bbox("all")

            if bbox is None:
                self.canvas.configure(
                    scrollregion=(0, 0, 0, 0)
                )
                return

            self.canvas.configure(
                scrollregion=bbox
            )

            # Get the new scrollable height.
            new_height = max(
                0,
                bbox[3] - bbox[1],
            )

            # Restore the same pixel position.
            if new_height > 0:
                new_fraction = (
                    old_position / new_height
                )

                new_fraction = max(
                    0.0,
                    min(1.0, new_fraction),
                )

                self.canvas.yview_moveto(
                    new_fraction
                )
            else:
                self.canvas.yview_moveto(0)

        except tk.TclError:
            pass

    def _on_canvas_configure(self, event):
        """Keep the inner frame fitted to the canvas width."""
        try:
            self.canvas.itemconfigure(
                self._win,
                width=event.width,
            )
        except tk.TclError:
            pass

    # --------------------------------------------------------
    # MOUSE WHEEL
    # --------------------------------------------------------

    @staticmethod
    def _on_wheel(event):
        """Find the ScrollFrame containing the mouse pointer."""
        widget = event.widget

        try:
            widget = widget.winfo_containing(
                event.x_root,
                event.y_root,
            )
        except (
            AttributeError,
            KeyError,
            tk.TclError,
        ):
            pass

        while widget is not None:
            if isinstance(widget, ScrollFrame):
                widget.scroll(event)
                return

            widget = getattr(
                widget,
                "master",
                None,
            )

    def scroll(self, event):
        """Scroll vertically using the mouse wheel."""
        if (
            self.canvas.winfo_height()
            >= self.inner.winfo_reqheight()
        ):
            return

        num = getattr(event, "num", 0)

        if num == 4:
            step = -2
        elif num == 5:
            step = 2
        else:
            delta = getattr(event, "delta", 0)
            step = -2 if delta > 0 else 2

        self.canvas.yview_scroll(
            step,
            "units",
        )

    # --------------------------------------------------------
    # POSITION CONTROLS
    # --------------------------------------------------------

    def to_top(self):
        """Move the page to the top."""
        self.canvas.yview_moveto(0)

    def get_scroll_position(self):
        """Return the current vertical position in pixels."""
        try:
            region = self.canvas.cget("scrollregion")

            if not region:
                return 0

            values = [
                float(value)
                for value in self.canvas.tk.splitlist(region)
            ]

            if len(values) != 4:
                return 0

            height = values[3] - values[1]
            view = self.canvas.yview()

            if not view:
                return 0

            return view[0] * height

        except (ValueError, tk.TclError):
            return 0

    def restore_scroll_position(self, position):
        """Restore a previously saved pixel position."""
        try:
            self.update_idletasks()

            bbox = self.canvas.bbox("all")

            if bbox is None:
                return

            height = max(
                0,
                bbox[3] - bbox[1],
            )

            if height <= 0:
                self.canvas.yview_moveto(0)
                return

            fraction = max(
                0.0,
                min(1.0, position / height),
            )

            self.canvas.yview_moveto(fraction)

        except tk.TclError:
            pass


# ------------------------------------------------------------
# Images
# ------------------------------------------------------------

def load_image(name, max_width=None, max_height=None):
    """Return a PhotoImage for src/images/<name>, or None if unavailable."""
    key = (name, max_width, max_height)

    if key in _image_cache:
        return _image_cache[key]

    path = IMAGE_DIR / name
    photo = None

    if path.exists():
        try:
            from PIL import Image, ImageTk
            img = Image.open(path)

            scale = min(
                (max_width / img.width) if max_width else 1.0,
                (max_height / img.height) if max_height else 1.0,
                1.0,
            )

            if scale < 1.0:
                img = img.resize(
                    (
                        max(1, int(img.width * scale)),
                        max(1, int(img.height * scale)),
                    ),
                    Image.LANCZOS,
                )

            photo = ImageTk.PhotoImage(img)

        except ImportError:
            if path.suffix.lower() in (".png", ".gif"):
                photo = tk.PhotoImage(file=str(path))

        except Exception:
            photo = None

    _image_cache[key] = photo
    return photo


def image_label(parent, name, max_width=None, max_height=None, bg=None):
    """Label showing an image, or None if the image cannot be loaded."""
    photo = load_image(name, max_width, max_height)

    if photo is None:
        return None

    lbl = tk.Label(
        parent,
        image=photo,
        bg=bg or PALETTE["bg_card"],
        bd=0,
    )

    lbl.image = photo
    return lbl


# ------------------------------------------------------------
# Text blocks
# ------------------------------------------------------------

def text_section(
    parent,
    heading,
    body,
    wrap=900,
    heading_color=None,
    bg=None,
):
    bg = bg or PALETTE["bg_card"]

    tk.Label(
        parent,
        text=heading,
        font=FONTS.h2,
        fg=heading_color or PALETTE["cobalt"],
        bg=bg,
    ).pack(anchor="w", pady=(6, 2))

    tk.Label(
        parent,
        text=body,
        font=FONTS.ui,
        fg=PALETTE["ink_secondary"],
        bg=bg,
        wraplength=wrap,
        justify="left",
    ).pack(anchor="w", pady=(0, 8))


def bullet_list(parent, items, wrap=900, bg=None):
    bg = bg or PALETTE["bg_card"]

    for item in items:
        tk.Label(
            parent,
            text=f"•  {item}",
            font=FONTS.ui,
            fg=PALETTE["ink_secondary"],
            bg=bg,
            wraplength=wrap,
            justify="left",
            anchor="w",
        ).pack(anchor="w", pady=1)


def code_box(parent, text, bg=None):
    box = tk.Label(
        parent,
        text=text,
        font=FONTS.mono_sm,
        fg=PALETTE["ink_primary"],
        bg=bg or PALETTE["bg_surface"],
        justify="left",
        anchor="w",
        padx=14,
        pady=10,
        highlightthickness=1,
        highlightbackground=PALETTE["border"],
    )

    box.pack(fill="x", pady=(2, 8))
    return box


def info_row(
    parent,
    key,
    value,
    color=None,
    key_width=14,
    wrap=420,
):
    row = tk.Frame(
        parent,
        bg=PALETTE["bg_card"],
    )
    row.pack(fill="x", pady=4)

    tk.Label(
        row,
        text=key,
        font=FONTS.ui_bold,
        fg=PALETTE["ink_secondary"],
        bg=PALETTE["bg_card"],
        width=key_width,
        anchor="w",
    ).pack(side="left")

    tk.Label(
        row,
        text=value,
        font=FONTS.mono_bold,
        fg=color or PALETTE["ink_primary"],
        bg=PALETTE["bg_card"],
        wraplength=wrap,
        justify="left",
    ).pack(side="left")


def chip_row(parent, items, fg, bg, arrows=True):
    row = tk.Frame(
        parent,
        bg=PALETTE["bg_card"],
    )
    row.pack(anchor="w", pady=4)

    for i, text in enumerate(items):
        if i and arrows:
            tk.Label(
                row,
                text="→",
                font=FONTS.h2,
                fg=PALETTE["ink_muted"],
                bg=PALETTE["bg_card"],
            ).pack(side="left", padx=6)

        tk.Label(
            row,
            text=f" {text} ",
            font=FONTS.mono_bold,
            fg=fg,
            bg=bg,
            padx=8,
            pady=5,
        ).pack(
            side="left",
            padx=(0 if arrows else 4, 0),
        )

    return row


# ------------------------------------------------------------
# Matrix table
# ------------------------------------------------------------

def matrix_table(
    parent,
    processes,
    resources,
    matrix,
    compact=False,
    title_col="PROCESS",
):
    cols = ["proc"] + [
        f"c_{i}"
        for i in range(len(resources))
    ]

    tv = ttk.Treeview(
        parent,
        columns=cols,
        show="headings",
        style="Light.Treeview",
        height=max(2, len(processes)),
    )

    tv.heading("proc", text=title_col)

    tv.column(
        "proc",
        width=70 if compact else 105,
        anchor="center",
        stretch=True,
    )

    for i, resource in enumerate(resources):
        tv.heading(
            f"c_{i}",
            text=resource,
        )

        tv.column(
            f"c_{i}",
            width=55 if compact else 85,
            anchor="center",
            stretch=True,
        )

    for process, row in zip(processes, matrix):
        tv.insert(
            "",
            "end",
            values=[process] + list(row),
        )

    tv.pack(fill="x", expand=True)
    return tv


# ------------------------------------------------------------
# Vector table
# ------------------------------------------------------------

def vector_table(parent, resources, rows):
    """rows: list of (label, vector); one table row per vector."""
    cols = ["lbl"] + [
        f"c_{i}"
        for i in range(len(resources))
    ]

    tv = ttk.Treeview(
        parent,
        columns=cols,
        show="headings",
        style="Light.Treeview",
        height=len(rows),
    )

    tv.heading("lbl", text="VECTOR")

    tv.column(
        "lbl",
        width=130,
        anchor="w",
        stretch=False,
    )

    for i, resource in enumerate(resources):
        tv.heading(
            f"c_{i}",
            text=resource,
        )

        tv.column(
            f"c_{i}",
            width=70,
            anchor="center",
            stretch=True,
        )

    for label, vec in rows:
        tv.insert(
            "",
            "end",
            values=[label] + list(vec),
        )

    tv.pack(fill="x", expand=True)
    return tv


# ------------------------------------------------------------
# Minimalist Blue Trace Table
# ------------------------------------------------------------

def trace_table(parent, steps):
    """
    Clean Banker's Algorithm trace table.

    Shows the initial Work vector, successful process completions,
    allocation released, Work after each completion, and final result.
    """

    BLUE = "#2563EB"
    BLUE_SOFT = "#EFF6FF"
    BLUE_BORDER = "#DBEAFE"
    TEXT = "#334155"
    MUTED = "#64748B"
    WHITE = "#FFFFFF"
    LIGHT = "#F8FAFC"

    completed = [
        st
        for st in steps
        if st.can_finish
    ]

    initial_work = (
        steps[0].work_before
        if steps
        else []
    )

    safe_sequence = [
        st.process
        for st in completed
    ]

    is_safe = (
        bool(completed)
        and all(completed[-1].finish_flags)
    )

    outer = tk.Frame(
        parent,
        bg=WHITE,
        highlightthickness=1,
        highlightbackground=BLUE_BORDER,
    )
    outer.pack(fill="x", expand=True)

    heading = tk.Frame(
        outer,
        bg=BLUE,
    )
    heading.pack(fill="x")

    tk.Label(
        heading,
        text="SAFETY ALGORITHM TRACE",
        font=FONTS.ui_bold,
        fg=WHITE,
        bg=BLUE,
        padx=14,
        pady=10,
    ).pack(side="left")

    tk.Label(
        heading,
        text="PROCESS COMPLETION",
        font=FONTS.ui_xs,
        fg="#DBEAFE",
        bg=BLUE,
        padx=14,
    ).pack(side="right")

    style = ttk.Style(parent)

    style.configure(
        "Trace.Treeview",
        background=WHITE,
        foreground=TEXT,
        fieldbackground=WHITE,
        font=FONTS.mono,
        rowheight=36,
        borderwidth=0,
    )

    style.configure(
        "Trace.Treeview.Heading",
        background=LIGHT,
        foreground=TEXT,
        font=FONTS.ui_bold,
        relief="flat",
        padding=(8, 10),
    )

    style.map(
        "Trace.Treeview",
        background=[("selected", BLUE_SOFT)],
        foreground=[("selected", TEXT)],
    )

    style.map(
        "Trace.Treeview.Heading",
        background=[("active", BLUE_SOFT)],
    )

    table_frame = tk.Frame(
        outer,
        bg=WHITE,
    )
    table_frame.pack(
        fill="x",
        padx=2,
        pady=2,
    )

    columns = (
        "iteration",
        "before",
        "process",
        "released",
        "after",
    )

    tv = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings",
        style="Trace.Treeview",
        height=min(len(completed) + 1, 16),
    )

    headings = [
        ("iteration", "ITERATION", 100),
        ("before", "WORK BEFORE", 145),
        ("process", "PROCESS SELECTED", 165),
        ("released", "ALLOCATION RELEASED", 185),
        ("after", "WORK AFTER", 145),
    ]

    for col, title, width in headings:
        tv.heading(
            col,
            text=title,
        )

        tv.column(
            col,
            width=width,
            minwidth=80,
            anchor="center",
            stretch=True,
        )

    tv.insert(
        "",
        "end",
        values=(
            "Initial",
            fmt_list(initial_work) if initial_work else "—",
            "—",
            "—",
            fmt_list(initial_work) if initial_work else "—",
        ),
        tags=("initial",),
    )

    for number, st in enumerate(completed, start=1):
        released = [
            after - before
            for before, after in zip(
                st.work_before,
                st.work_after,
            )
        ]

        tv.insert(
            "",
            "end",
            values=(
                number,
                fmt_list(st.work_before),
                st.process,
                fmt_list(released),
                fmt_list(st.work_after),
            ),
            tags=("iteration",),
        )

    tv.tag_configure(
        "initial",
        background=LIGHT,
        foreground=MUTED,
        font=FONTS.mono,
    )

    tv.tag_configure(
        "iteration",
        background=BLUE_SOFT,
        foreground=TEXT,
        font=FONTS.mono,
    )

    tv.pack(fill="x", expand=True)

    result_bg = LIGHT

    result = tk.Frame(
        outer,
        bg=result_bg,
        highlightthickness=0,
    )
    result.pack(
        fill="x",
        pady=(3, 0),
    )

    result_inner = tk.Frame(
        result,
        bg=result_bg,
    )
    result_inner.pack(
        fill="x",
        padx=14,
        pady=12,
    )

    if is_safe:
        tk.Label(
            result_inner,
            text="✓  SAFE STATE",
            font=FONTS.ui_bold,
            fg=BLUE,
            bg=result_bg,
        ).pack(anchor="center")

        tk.Label(
            result_inner,
            text="All processes can finish successfully.",
            font=FONTS.ui_sm,
            fg=MUTED,
            bg=result_bg,
        ).pack(
            anchor="center",
            pady=(3, 6),
        )

        sequence_frame = tk.Frame(
            result_inner,
            bg=BLUE_SOFT,
            highlightthickness=1,
            highlightbackground=BLUE_BORDER,
        )
        sequence_frame.pack(anchor="center")

        tk.Label(
            sequence_frame,
            text="Safe Sequence",
            font=FONTS.ui_xs,
            fg=MUTED,
            bg=BLUE_SOFT,
            padx=12,
            pady=(7, 1),
        ).pack()

        tk.Label(
            sequence_frame,
            text="  →  ".join(safe_sequence),
            font=FONTS.mono_bold,
            fg=BLUE,
            bg=BLUE_SOFT,
            padx=14,
            pady=(2, 8),
        ).pack()

    else:
        tk.Label(
            result_inner,
            text="UNSAFE STATE",
            font=FONTS.ui_bold,
            fg="#B45309",
            bg=result_bg,
        ).pack(anchor="center")

        tk.Label(
            result_inner,
            text="No safe sequence can be guaranteed.",
            font=FONTS.ui_sm,
            fg=MUTED,
            bg=result_bg,
        ).pack(
            anchor="center",
            pady=(3, 0),
        )

        if safe_sequence:
            tk.Label(
                result_inner,
                text=(
                    "Completed before blocking: "
                    + "  →  ".join(safe_sequence)
                ),
                font=FONTS.mono,
                fg=TEXT,
                bg=result_bg,
            ).pack(
                anchor="center",
                pady=(5, 0),
            )

    return tv


# ------------------------------------------------------------
# Charts
# ------------------------------------------------------------

def draw_resource_bars(parent, resources, used, total):
    tk.Label(
        parent,
        text="RESOURCE UTILIZATION",
        font=FONTS.ui_xs,
        fg=PALETTE["ink_muted"],
        bg=PALETTE["bg_card"],
        anchor="w",
    ).pack(
        fill="x",
        pady=(14, 6),
    )

    row_h, pad_y = 28, 6
    h = max(
        42,
        len(resources) * (row_h + pad_y) + 6,
    )

    cv = tk.Canvas(
        parent,
        height=h,
        bg=PALETTE["bg_surface"],
        highlightthickness=1,
        highlightbackground=PALETTE["border"],
    )
    cv.pack(fill="x")

    def render(_e=None):
        cv.delete("all")

        w = max(
            240,
            cv.winfo_width(),
        )

        left_w, right_w = 88, 84
        bar_w = max(
            70,
            w - left_w - right_w,
        )

        for idx, (res, u, cap) in enumerate(
            zip(resources, used, total)
        ):
            y0 = 6 + idx * (row_h + pad_y)
            y1 = y0 + row_h

            frac = (
                (u / cap)
                if cap > 0
                else 0.0
            )

            fill = int(
                bar_w * min(
                    1.0,
                    max(0.0, frac),
                )
            )

            col = (
                PALETTE["crimson"]
                if frac > 0.85
                else (
                    PALETTE["amber"]
                    if frac > 0.5
                    else PALETTE["cobalt"]
                )
            )

            cv.create_text(
                12,
                (y0 + y1) // 2,
                text=res,
                fill=PALETTE["ink_primary"],
                font=FONTS.mono_bold,
                anchor="w",
            )

            cv.create_rectangle(
                left_w,
                y0 + 5,
                left_w + bar_w,
                y1 - 5,
                fill=PALETTE["bg_card_subtle"],
                outline="",
            )

            if fill > 0:
                cv.create_rectangle(
                    left_w,
                    y0 + 5,
                    left_w + fill,
                    y1 - 5,
                    fill=col,
                    outline="",
                )

            cv.create_text(
                w - 12,
                (y0 + y1) // 2,
                text=f"{u}/{cap}",
                fill=PALETTE["ink_secondary"],
                font=FONTS.mono_sm,
                anchor="e",
            )

    cv.bind("<Configure>", render)


def draw_grouped_bars(parent, labels, series):
    """Horizontal grouped bar chart. series: list of (name, values, colour)."""

    legend = tk.Frame(
        parent,
        bg=PALETTE["bg_card"],
    )
    legend.pack(
        anchor="w",
        pady=(0, 6),
    )

    for name, _vals, color in series:
        tk.Frame(
            legend,
            bg=color,
            width=12,
            height=12,
        ).pack(
            side="left",
            padx=(0, 4),
        )

        tk.Label(
            legend,
            text=name,
            font=FONTS.ui_sm,
            fg=PALETTE["ink_secondary"],
            bg=PALETTE["bg_card"],
        ).pack(
            side="left",
            padx=(0, 14),
        )

    bar_h, gap = 12, 3
    group_h = len(series) * (bar_h + gap) + 12

    h = max(
        60,
        len(labels) * group_h + 10,
    )

    cv = tk.Canvas(
        parent,
        height=h,
        bg=PALETTE["bg_surface"],
        highlightthickness=1,
        highlightbackground=PALETTE["border"],
    )
    cv.pack(fill="x")

    def render(_e=None):
        cv.delete("all")

        w = max(
            300,
            cv.winfo_width(),
        )

        left, right = 60, 56
        bar_w = max(
            60,
            w - left - right,
        )

        vmax = max(
            [
                v
                for _n, vals, _c in series
                for v in vals
            ] + [1]
        )

        for gi, label in enumerate(labels):
            y = 8 + gi * group_h

            cv.create_text(
                12,
                y + (
                    len(series) * (bar_h + gap)
                ) // 2,
                text=label,
                fill=PALETTE["ink_primary"],
                font=FONTS.mono_bold,
                anchor="w",
            )

            for si, (_name, vals, color) in enumerate(series):
                y0 = y + si * (bar_h + gap)
                length = int(
                    bar_w * vals[gi] / vmax
                )

                if length > 0:
                    cv.create_rectangle(
                        left,
                        y0,
                        left + length,
                        y0 + bar_h,
                        fill=color,
                        outline="",
                    )

                cv.create_text(
                    left + length + 6,
                    y0 + bar_h / 2,
                    text=str(vals[gi]),
                    fill=PALETTE["ink_secondary"],
                    font=FONTS.mono_sm,
                    anchor="w",
                )

    cv.bind("<Configure>", render)

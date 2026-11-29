
"""Custom UI components, colour palette and typography (light theme: alabaster & blue)."""
from __future__ import annotations

import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk

PALETTE = {
    "bg_app": "#F3F5F9", "bg_rail": "#FFFFFF", "bg_surface": "#F8FAFC",
    "bg_card": "#FFFFFF", "bg_card_subtle": "#EEF2F7", "bg_hover": "#E2E8F0",
    "bg_selected": "#DBEAFE", "border": "#DCE3EE", "border_strong": "#BCC7D8",

    "ink_primary": "#0F172A", "ink_secondary": "#475569", "ink_muted": "#64748B",

    # Brand title colors
    "brand_beyond": "#1E40AF",
    "brand_deadlock": "#3B82F6",

    # Main accent colors
    "cobalt": "#2563EB", "cobalt_soft": "#DBEAFE",
    "emerald": "#059669", "emerald_soft": "#D1FAE5",
    "crimson": "#DC2626", "crimson_soft": "#FEE2E2",
    "amber": "#B45309", "amber_soft": "#FEF3C7",
    "indigo": "#4F46E5", "indigo_soft": "#E0E7FF",
}


class _Fonts:
    """Namespace for fonts. Always read as FONTS.ui, never copy the tuple at import time,
    because init_fonts() replaces the values once the Tk root exists."""

    def __init__(self):
        self.brand = self.title = self.hero = self.h2 = self.stat = ("Helvetica", 12)
        self.ui = self.ui_bold = self.ui_sm = self.ui_xs = ("Helvetica", 10)
        self.mono = self.mono_bold = self.mono_sm = ("Courier", 10)


FONTS = _Fonts()


def _pick(root, options, fallback):
    available = set(tkfont.families(root))
    for name in options:
        if name in available:
            return name
    return fallback


def init_fonts(root):
    head = _pick(
        root,
        ["Bahnschrift", "Segoe UI", "Helvetica Neue", "DejaVu Sans", "Arial"],
        "Helvetica"
    )
    ui = _pick(
        root,
        ["Segoe UI", "Helvetica Neue", "DejaVu Sans", "Arial"],
        "Helvetica"
    )
    mono = _pick(
        root,
        ["Consolas", "Menlo", "DejaVu Sans Mono", "Courier New"],
        "Courier"
    )

    FONTS.brand = (head, 23, "bold")
    FONTS.title = (head, 23, "bold")
    FONTS.hero = (head, 20, "bold")
    FONTS.h2 = (head, 13, "bold")
    FONTS.stat = (head, 22, "bold")
    FONTS.ui = (ui, 10)
    FONTS.ui_bold = (ui, 10, "bold")
    FONTS.ui_sm = (ui, 9)
    FONTS.ui_xs = (ui, 8, "bold")
    FONTS.mono = (mono, 10)
    FONTS.mono_bold = (mono, 10, "bold")
    FONTS.mono_sm = (mono, 9)


def setup_styles(root):
    """ttk styles (call after init_fonts)."""
    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure(
        "Light.TEntry",
        fieldbackground=PALETTE["bg_surface"],
        background=PALETTE["bg_surface"],
        foreground=PALETTE["ink_primary"],
        insertcolor=PALETTE["cobalt"],
        bordercolor=PALETTE["border_strong"],
        lightcolor=PALETTE["border_strong"],
        darkcolor=PALETTE["border_strong"],
        padding=7,
        font=FONTS.mono
    )

    style.configure(
        "Light.TCombobox",
        fieldbackground=PALETTE["bg_surface"],
        background=PALETTE["bg_surface"],
        foreground=PALETTE["ink_primary"],
        arrowcolor=PALETTE["cobalt"],
        bordercolor=PALETTE["border_strong"],
        padding=6,
        font=FONTS.ui_bold
    )

    style.map(
        "Light.TCombobox",
        fieldbackground=[("readonly", PALETTE["bg_surface"])],
        selectbackground=[("readonly", PALETTE["cobalt_soft"])],
        selectforeground=[("readonly", PALETTE["cobalt"])]
    )

    style.configure(
        "Light.Treeview",
        background=PALETTE["bg_card"],
        fieldbackground=PALETTE["bg_card"],
        foreground=PALETTE["ink_primary"],
        rowheight=30,
        borderwidth=0,
        font=FONTS.mono
    )

    style.configure(
        "Light.Treeview.Heading",
        background=PALETTE["bg_card_subtle"],
        foreground=PALETTE["ink_primary"],
        font=FONTS.ui_xs,
        relief="flat"
    )

    style.map(
        "Light.Treeview",
        background=[("selected", PALETTE["cobalt_soft"])],
        foreground=[("selected", PALETTE["cobalt"])]
    )


class LightCard(tk.Frame):
    """White card with an optional coloured accent bar, title and subtitle."""

    def __init__(self, parent, title=None, subtitle=None, accent=None,
                 wrap=1000, **kwargs):
        bg = kwargs.pop("bg", PALETTE["bg_card"])

        super().__init__(
            parent,
            bg=bg,
            highlightthickness=1,
            highlightbackground=PALETTE["border"],
            bd=0,
            **kwargs
        )

        self.title_lbl = None
        self.subtitle_lbl = None

        if accent:
            tk.Frame(self, bg=accent, height=3).pack(fill="x")

        self.body = tk.Frame(self, bg=bg)
        self.body.pack(fill="both", expand=True, padx=18, pady=16)

        if title:
            self.title_lbl = tk.Label(
                self.body,
                text=title,
                font=FONTS.h2,
                fg=PALETTE["ink_primary"],
                bg=bg
            )
            self.title_lbl.pack(anchor="w")

        if subtitle:
            self.subtitle_lbl = tk.Label(
                self.body,
                text=subtitle,
                font=FONTS.ui_sm,
                fg=PALETTE["ink_secondary"],
                bg=bg,
                wraplength=wrap,
                justify="left"
            )
            self.subtitle_lbl.pack(anchor="w", pady=(2, 8))

        tk.Frame(
            self.body,
            bg=PALETTE["border"],
            height=1
        ).pack(fill="x", pady=(4, 12))


def make_button(parent, text, command,
                accent=PALETTE["cobalt"], primary=True):
    """Flat button with hover colours. primary=True is filled, False is outlined."""

    bg = accent if primary else PALETTE["bg_surface"]
    fg = "#FFFFFF" if primary else PALETTE["ink_primary"]
    hover_bg = PALETTE["ink_primary"] if primary else PALETTE["bg_hover"]
    hover_fg = "#FFFFFF" if primary else accent

    b = tk.Button(
        parent,
        text=text,
        command=command,
        font=FONTS.ui_bold,
        fg=fg,
        bg=bg,
        activeforeground=hover_fg,
        activebackground=hover_bg,
        relief="flat",
        bd=0,
        cursor="hand2",
        padx=15,
        pady=8,
        highlightthickness=0 if primary else 1,
        highlightbackground=PALETTE["border_strong"]
    )

    b.bind("<Enter>", lambda _e: b.configure(bg=hover_bg, fg=hover_fg))
    b.bind("<Leave>", lambda _e: b.configure(bg=bg, fg=fg))

    return b


def status_style(has_state, is_safe):
    """(label text, foreground, background) for the SAFE / UNSAFE / READY pill."""

    if not has_state:
        return (
            "● READY FOR INPUT",
            PALETTE["amber"],
            PALETTE["amber_soft"]
        )

    if is_safe:
        return (
            "● SAFE STATE",
            PALETTE["emerald"],
            PALETTE["emerald_soft"]
        )

    return (
        "● UNSAFE STATE",
        PALETTE["crimson"],
        PALETTE["crimson_soft"]
    )

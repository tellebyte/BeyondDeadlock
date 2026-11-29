"""Base page template: header (title, subtitle, SAFE/UNSAFE pill) + a content body."""
from __future__ import annotations

import tkinter as tk

from theme import FONTS, PALETTE, status_style


class BasePage(tk.Frame):
    """Subclass and override build(); override on_show() to refresh when the page opens."""

    title = ""
    subtitle = ""

    def __init__(self, parent, app):
        super().__init__(parent, bg=PALETTE["bg_app"])
        self.app = app
        self._build_header()
        self.body = tk.Frame(self, bg=PALETTE["bg_app"])
        self.body.pack(fill="both", expand=True, padx=28, pady=(0, 16))
        self.build()

    # ---- header ----
    def _build_header(self):
        top = tk.Frame(self, bg=PALETTE["bg_app"])
        top.pack(fill="x", padx=28, pady=(20, 14))
        left = tk.Frame(top, bg=PALETTE["bg_app"])
        left.pack(side="left", fill="x", expand=True)
        tk.Label(left, text=self.title, font=FONTS.title, fg=PALETTE["ink_primary"],
                 bg=PALETTE["bg_app"]).pack(anchor="w")
        tk.Label(left, text=self.subtitle, font=FONTS.ui, fg=PALETTE["ink_secondary"],
                 bg=PALETTE["bg_app"]).pack(anchor="w", pady=(2, 0))
        self.status_lbl = tk.Label(top, text="", font=FONTS.ui_xs, padx=12, pady=7)
        self.status_lbl.pack(side="right", anchor="n")
        self.refresh_status()

    def refresh_status(self):
        safe = bool(self.app.safety and self.app.safety.is_safe)
        tag, fg, bg = status_style(self.app.has_state, safe)
        self.status_lbl.configure(text=f"  {tag}  ", fg=fg, bg=bg)

    # ---- hooks ----
    def build(self):
        """Create the page widgets inside self.body."""

    def on_show(self):
        """Called every time the page becomes visible."""
        self.refresh_status()

    # ---- helpers ----
    def clear_body(self):
        for w in self.body.winfo_children():
            w.destroy()

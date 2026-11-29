
"""Landing page."""
from __future__ import annotations

import tkinter as tk

from banker_gui import image_label
from pages.base import BasePage
from theme import FONTS, PALETTE, LightCard, make_button


class HomePage(BasePage):
    title = "Home"
    subtitle = "Deadlock Avoidance  ·  Banker's Algorithm Simulator"

    def build(self):
        # ----------------------------------------------------
        # HERO SECTION
        # ----------------------------------------------------

        hero = tk.Frame(
            self.body,
            bg=PALETTE["bg_card"],
            highlightthickness=1,
            highlightbackground=PALETTE["border"],
        )
        hero.pack(fill="x", pady=(0, 14))

        tk.Frame(
            hero,
            bg=PALETTE["cobalt"],
            height=4,
        ).pack(fill="x")

        banner = image_label(
            hero,
            "sd_banner.jpg",
            max_width=1100,
            max_height=145,
            bg=PALETTE["bg_card"],
        )

        if banner:
            banner.pack(fill="x")

        inner = tk.Frame(
            hero,
            bg=PALETTE["bg_card"],
        )
        inner.pack(
            fill="x",
            padx=26,
            pady=16,
        )

        tk.Label(
            inner,
            text="BANKER'S ALGORITHM  /  DEADLOCK AVOIDANCE",
            font=FONTS.ui_xs,
            fg=PALETTE["cobalt"],
            bg=PALETTE["bg_card"],
        ).pack(anchor="w")

        tk.Label(
            inner,
            text="Check every allocation\nbefore it can deadlock.",
            font=FONTS.hero,
            fg=PALETTE["ink_primary"],
            bg=PALETTE["bg_card"],
            justify="left",
            wraplength=950,
        ).pack(
            anchor="w",
            pady=(6, 12),
        )

        # ----------------------------------------------------
        # HERO BUTTONS
        # ----------------------------------------------------

        button_row = tk.Frame(
            inner,
            bg=PALETTE["bg_card"],
        )
        button_row.pack(anchor="w")

        make_button(
            button_row,
            "Open Simulator",
            lambda: self.app.navigate("Simulator"),
            PALETTE["cobalt"],
        ).pack(side="left", padx=(0, 8))

        make_button(
            button_row,
            "How It Works",
            lambda: self.app.navigate("How It Works"),
            PALETTE["cobalt"],
            False,
        ).pack(side="left")

        # ----------------------------------------------------
        # FEATURE SECTION
        # ----------------------------------------------------

        section_header = tk.Frame(
            self.body,
            bg=PALETTE["bg_app"],
        )
        section_header.pack(
            fill="x",
            pady=(0, 10),
        )

        tk.Label(
            section_header,
            text="EXPLORE THE SIMULATOR",
            font=FONTS.ui_bold,
            fg=PALETTE["ink_primary"],
            bg=PALETTE["bg_app"],
        ).pack(anchor="w")

        # ----------------------------------------------------
        # FEATURE CARDS
        # ----------------------------------------------------

        grid = tk.Frame(
            self.body,
            bg=PALETTE["bg_app"],
        )
        grid.pack(fill="x")

        features = [
            (
                "01",
                "Safety Simulator",
                "Calculate Need, Available, and the safe sequence.",
                "Simulator",
                PALETTE["cobalt"],
            ),
            (
                "02",
                "Resource Requests",
                "Test resource requests and check system safety.",
                "Simulator",
                "#0D9488",
            ),
            (
                "03",
                "System Dashboard",
                "View resource utilization and system summaries.",
                "Dashboard",
                "#8B5CF6",
            ),
        ]

        for column, (number, title, description, target, accent) in enumerate(features):
            grid.grid_columnconfigure(
                column,
                weight=1,
                uniform="feature_cards",
            )

            card = LightCard(
                grid,
                title,
                None,
                accent=accent,
            )

            card.grid(
                row=0,
                column=column,
                sticky="nsew",
                padx=(
                    0 if column == 0 else 6,
                    0 if column == 2 else 6,
                ),
            )

            tk.Label(
                card.body,
                text=number,
                font=FONTS.h2,
                fg=accent,
                bg=PALETTE["bg_card"],
            ).pack(anchor="w")

            tk.Label(
                card.body,
                text=description,
                font=FONTS.ui,
                fg=PALETTE["ink_secondary"],
                bg=PALETTE["bg_card"],
                wraplength=280,
                justify="left",
            ).pack(
                anchor="w",
                pady=(6, 10),
            )

            make_button(
                card.body,
                "Open " + target,
                lambda t=target: self.app.navigate(t),
                accent,
                False,
            ).pack(anchor="w")

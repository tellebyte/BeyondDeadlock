
"""Project and team information. EDIT the constants below before submitting."""
from __future__ import annotations

import tkinter as tk

from banker_gui import image_label
from pages.base import BasePage
from theme import FONTS, PALETTE, LightCard


# ---------------------------------------------------------------------------
# PROJECT INFORMATION
# ---------------------------------------------------------------------------

PROJECT_INFO = [
    ("Project", "PT Final Project — Group 3"),
    ("Topic", "Topic 5: Deadlock Avoidance — Banker's Algorithm"),
    ("Course / Section", "IT-2105"),
    ("Instructor", "Mr. James Gerald Daño"),
    ("Language", "Python 3 (Tkinter)"),
]

TEAM = [
    ("Albuñan, Haze Darel L.", "System Foundation and README"),
    ("Doliente, Ronabel E.", "UI/UX Design"),
    ("Ebora, Rodalyn R.", "Algorithm Implementation"),
    ("Epa, Camille P.", "Testing and Debugging"),
    ("Panganiban, Kristelle Mhae B.", "Documentation and Presentation"),
]


class AboutPage(BasePage):
    title = "About"
    subtitle = "Project and team information"

    def build(self):
        # ----------------------------------------------------
        # PROJECT IMAGES
        # ----------------------------------------------------

        row = tk.Frame(
            self.body,
            bg=PALETTE["bg_app"]
        )

        shown = 0

        for i in (1, 2, 3):
            lbl = image_label(
                row,
                f"About{i}.jpg",
                max_width=330,
                max_height=200,
                bg=PALETTE["bg_app"]
            )

            if lbl:
                lbl.pack(
                    side="left",
                    padx=(0, 10)
                )
                shown += 1

        if shown:
            row.pack(
                fill="x",
                pady=(0, 12)
            )
        else:
            row.destroy()

        # ----------------------------------------------------
        # PROJECT INFORMATION
        # ----------------------------------------------------

        info = LightCard(
            self.body,
            "Project",
            None,
            accent=PALETTE["cobalt"]
        )

        info.pack(
            fill="x",
            pady=(0, 12)
        )

        for key, value in PROJECT_INFO:
            r = tk.Frame(
                info.body,
                bg=PALETTE["bg_card"]
            )

            r.pack(
                fill="x",
                pady=3
            )

            tk.Label(
                r,
                text=key,
                font=FONTS.ui_bold,
                fg=PALETTE["ink_secondary"],
                bg=PALETTE["bg_card"],
                width=18,
                anchor="w"
            ).pack(side="left")

            tk.Label(
                r,
                text=value,
                font=FONTS.ui,
                fg=PALETTE["ink_primary"],
                bg=PALETTE["bg_card"]
            ).pack(side="left")

        # ----------------------------------------------------
        # TEAM MEMBERS
        # ----------------------------------------------------

        team = LightCard(
            self.body,
            "Team Members",
            None,
            accent=PALETTE["cobalt"]
        )

        team.pack(
            fill="x",
            pady=(0, 12)
        )

        for name, role in TEAM:
            r = tk.Frame(
                team.body,
                bg=PALETTE["bg_card"]
            )

            r.pack(
                fill="x",
                pady=3
            )

            tk.Label(
                r,
                text=name,
                font=FONTS.ui_bold,
                fg=PALETTE["ink_primary"],
                bg=PALETTE["bg_card"],
                width=24,
                anchor="w"
            ).pack(side="left")

            tk.Label(
                r,
                text=role,
                font=FONTS.ui,
                fg=PALETTE["ink_secondary"],
                bg=PALETTE["bg_card"]
            ).pack(side="left")

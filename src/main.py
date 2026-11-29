
"""Application entry point & navigation controller.

Run from the project root:   python src/main.py
(or from inside src/:        python main.py)
"""
from __future__ import annotations

import tkinter as tk

from banker_gui import ScrollFrame
from banker_logic import BankersEngine
from banker_models import EXAMPLES
from pages.about import AboutPage
from pages.background import BackgroundPage
from pages.dashboard import DashboardPage
from pages.home import HomePage
from pages.how import HowPage
from pages.simulator import SimulatorPage
from theme import FONTS, PALETTE, init_fonts, setup_styles


class BankersApp:
    """Owns the shared system state and switches between pages."""

    NAV = [
    ("Home", "⌂", HomePage),
    ("Concepts", "❖", BackgroundPage),
    ("How It Works", "ƒ", HowPage),
    ("Simulator", "◎", SimulatorPage),
    ("Dashboard", "◆", DashboardPage),
    ("About", "ℹ", AboutPage),
    ]

    def __init__(self, root: tk.Tk):
        self.root = root

        init_fonts(root)
        setup_styles(root)

        root.title(
            "BEYOND DEADLOCK — Banker's Algorithm Simulator | PT Final Project, Group 3"
        )
        root.geometry("1460x890")
        root.minsize(1080, 680)
        root.configure(bg=PALETTE["bg_app"])

        # Shared system state
        self.state = None
        self.need = []
        self.allocated_totals = []
        self.available = []
        self.safety = None

        self.pages = {}
        self.nav_buttons = {}
        self.current = None

        self._build_layout()
        self.navigate("Home")

    # ------------------------------------------------------------
    # Shared state API
    # ------------------------------------------------------------

    @property
    def has_state(self):
        return self.state is not None

    @property
    def processes(self):
        return self.state.processes if self.state else []

    @property
    def resources(self):
        return self.state.resources if self.state else []

    def set_state(self, state):
        """Store a validated SystemState and compute derived values."""
        self.state = state

        self.need = BankersEngine.calculate_need(
            state.maximum,
            state.allocation
        )

        self.allocated_totals, self.available = (
            BankersEngine.calculate_available(
                state.total,
                state.allocation
            )
        )

        self.safety = BankersEngine.safety_check(
            state.allocation,
            self.need,
            self.available,
            state.processes,
            state.resources
        )

    def clear_state(self):
        self.state = None
        self.safety = None
        self.need = []
        self.allocated_totals = []
        self.available = []

    def load_example(self, index, then="Simulator"):
        """Load an example into the simulator."""
        self.pages["Simulator"].load_example(EXAMPLES[index])
        self.navigate(then)

    # ------------------------------------------------------------
    # Main layout
    # ------------------------------------------------------------

    def _build_layout(self):

        self.sidebar = tk.Frame(
            self.root,
            bg=PALETTE["bg_rail"],
            width=246,
            highlightthickness=1,
            highlightbackground=PALETTE["border"]
        )

        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        main = tk.Frame(
            self.root,
            bg=PALETTE["bg_app"]
        )
        main.pack(side="right", fill="both", expand=True)

        # Top accent stripe
        stripe = tk.Frame(
            main,
            bg=PALETTE["border"],
            height=3
        )
        stripe.pack(side="top", fill="x")

        tk.Frame(
            stripe,
            bg=PALETTE["cobalt"],
            width=190
        ).pack(side="left", fill="y")

        tk.Frame(
            stripe,
            bg=PALETTE["emerald"],
            width=110
        ).pack(side="left", fill="y")

        # Bottom status bar
        status = tk.Frame(
            main,
            bg=PALETTE["bg_rail"],
            height=30,
            highlightthickness=1,
            highlightbackground=PALETTE["border"]
        )
        status.pack(side="bottom", fill="x")
        status.pack_propagate(False)

        self.status_lbl = tk.Label(
            status,
            text="",
            font=FONTS.ui_xs,
            fg=PALETTE["ink_muted"],
            bg=PALETTE["bg_rail"]
        )
        self.status_lbl.pack(side="left", padx=20, pady=6)

        # Scrollable page container
        self.scroll = ScrollFrame(
            main,
            PALETTE["bg_app"]
        )
        self.scroll.pack(side="top", fill="both", expand=True)

        # Build sidebar
        self._build_sidebar()

        # Initialize pages
        for name, _icon, page_cls in self.NAV:
            self.pages[name] = page_cls(
                self.scroll.inner,
                self
            )

    # ------------------------------------------------------------
    # Sidebar
    # ------------------------------------------------------------

    def _build_sidebar(self):

        brand = tk.Frame(
            self.sidebar,
            bg=PALETTE["bg_rail"]
        )
        brand.pack(
            fill="x",
            padx=22,
            pady=(24, 18)
        )

        # BEYOND - Slightly dark blue
        tk.Label(
            brand,
            text="BEYOND",
            font=FONTS.brand,
            fg="#1E40AF",
            bg=PALETTE["bg_rail"]
        ).pack(anchor="w")

        # DEADLOCK - Brighter blue
        tk.Label(
            brand,
            text="DEADLOCK",
            font=FONTS.brand,
            fg="#3B82F6",
            bg=PALETTE["bg_rail"]
        ).pack(anchor="w")

        # Subtitle
        tk.Label(
            brand,
            text="BANKER'S ALGORITHM",
            font=FONTS.ui_xs,
            fg=PALETTE["ink_muted"],
            bg=PALETTE["bg_rail"]
        ).pack(
            anchor="w",
            pady=(3, 0)
        )

        # Divider
        tk.Frame(
            self.sidebar,
            bg=PALETTE["border"],
            height=1
        ).pack(
            fill="x",
            padx=18,
            pady=(0, 12)
        )

        # Navigation buttons
        for name, icon, _cls in self.NAV:

            b = tk.Button(
                self.sidebar,
                text=f"  {icon}   {name}",
                command=lambda n=name: self.navigate(n),
                font=FONTS.ui_bold,
                fg=PALETTE["ink_secondary"],
                bg=PALETTE["bg_rail"],
                activeforeground=PALETTE["cobalt"],
                activebackground=PALETTE["cobalt_soft"],
                relief="flat",
                bd=0,
                anchor="w",
                cursor="hand2",
                padx=14,
                pady=11
            )

            b.pack(
                fill="x",
                padx=12,
                pady=2
            )

            def on_enter(_e, n=name, bb=b):
                if self.current != n:
                    bb.configure(
                        bg=PALETTE["bg_surface"],
                        fg=PALETTE["ink_primary"]
                    )

            def on_leave(_e, n=name, bb=b):
                if self.current != n:
                    bb.configure(
                        bg=PALETTE["bg_rail"],
                        fg=PALETTE["ink_secondary"]
                    )

            b.bind("<Enter>", on_enter)
            b.bind("<Leave>", on_leave)

            self.nav_buttons[name] = b

        # Flexible empty space
        tk.Frame(
            self.sidebar,
            bg=PALETTE["bg_rail"]
        ).pack(fill="both", expand=True)

        # Bottom divider
        tk.Frame(
            self.sidebar,
            bg=PALETTE["border"],
            height=1
        ).pack(
            fill="x",
            padx=18
        )

        # Core formulas
        tk.Label(
            self.sidebar,
            text="CORE FORMULAS",
            font=FONTS.ui_xs,
            fg=PALETTE["cobalt"],
            bg=PALETTE["bg_rail"]
        ).pack(
            anchor="w",
            padx=22,
            pady=(12, 2)
        )

        tk.Label(
            self.sidebar,
            text=(
                "Need = Max − Allocation\n"
                "Available = Total − ΣAlloc\n"
                "Safe iff all Finish = True"
            ),
            font=FONTS.ui_sm,
            fg=PALETTE["ink_secondary"],
            bg=PALETTE["bg_rail"],
            justify="left"
        ).pack(
            anchor="w",
            padx=22,
            pady=(0, 16)
        )

    # ------------------------------------------------------------
    # Navigation
    # ------------------------------------------------------------

    def navigate(self, name):

        if self.current and self.current in self.pages:
            self.pages[self.current].pack_forget()

        self.current = name

        for n, b in self.nav_buttons.items():

            if n == name:
                b.configure(
                    bg=PALETTE["cobalt_soft"],
                    fg=PALETTE["cobalt"]
                )
            else:
                b.configure(
                    bg=PALETTE["bg_rail"],
                    fg=PALETTE["ink_secondary"]
                )

        page = self.pages[name]

        page.pack(
            fill="both",
            expand=True
        )

        page.on_show()
        self.scroll.to_top()

        self.set_status_for(name)

    # ------------------------------------------------------------
    # Status bar
    # ------------------------------------------------------------

    def set_status_for(self, page_name):

        if not self.has_state:
            state_txt = "READY FOR INPUT"
        else:
            state_txt = (
                "SAFE STATE"
                if self.safety.is_safe
                else "UNSAFE STATE"
            )

        self.status_lbl.configure(
            text=(
                f"●  {page_name.upper()}   •   "
                f"{state_txt}   •   BANKER'S ALGORITHM"
            )
        )


# ------------------------------------------------------------
# Application entry point
# ------------------------------------------------------------

def main():
    root = tk.Tk()
    BankersApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

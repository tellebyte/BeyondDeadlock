"""Deadlock and Banker's Algorithm concepts."""
from __future__ import annotations

import tkinter as tk

from banker_gui import bullet_list, image_label
from pages.base import BasePage
from theme import FONTS, PALETTE, LightCard

SECTIONS = [
    ("What is a deadlock?",
     "A deadlock is a situation where a set of processes are all blocked, each waiting for a resource "
     "held by another process in the set, so none of them can ever continue. It needs all four Coffman "
     "conditions to hold at the same time:",
     ["Mutual exclusion: a resource can be used by only one process at a time.",
      "Hold and wait: a process holds some resources while waiting for others.",
      "No preemption: resources cannot be forcibly taken away from a process.",
      "Circular wait: a cycle of processes exists, each waiting for the next one's resource."],
     PALETTE["crimson"], "Bg1.jpg"),
    ("Ways of handling deadlocks",
     "Operating systems generally choose one of these strategies:",
     ["Prevention: design the system so at least one Coffman condition can never hold.",
      "Avoidance: use advance information (maximum claims) to only grant requests that keep the "
      "system safe. The Banker's Algorithm is an avoidance method.",
      "Detection and recovery: allow deadlocks, detect them, then recover (terminate or preempt).",
      "Ignore the problem (the 'ostrich' approach used by most general-purpose systems)."],
     PALETTE["indigo"], None),
    ("Safe and unsafe states",
     "A state is SAFE if there is at least one ordering of the processes (a safe sequence) in which "
     "every process can obtain its remaining Need, finish, and release its resources. If no such "
     "ordering exists the state is UNSAFE. An unsafe state does not always mean a deadlock has "
     "occurred, but it means a deadlock can no longer be ruled out, so the Banker's Algorithm "
     "refuses to enter it.",
     [], PALETTE["emerald"], "Bg2.jpg"),
    ("The Banker's Algorithm",
     "Proposed by Edsger Dijkstra, it works like a cautious banker who only lends money if every "
     "customer can still eventually be paid back. Each process declares its maximum claim up front. "
     "The system keeps these data structures:",
     ["Total: how many units of each resource type exist.",
      "Allocation: units each process currently holds.",
      "Max: the most units each process may ever request.",
      "Need = Max − Allocation: what each process may still request.",
      "Available = Total − Σ Allocation: units currently free."],
     PALETTE["cobalt"], "Bg3.jpg"),
]


class BackgroundPage(BasePage):
    title = "Background"
    subtitle = "Deadlock and Banker's Algorithm concepts"

    def build(self):
        for heading, intro, bullets, accent, img in SECTIONS:
            card = LightCard(self.body, heading, None, accent=accent)
            card.pack(fill="x", pady=(0, 12))
            row = tk.Frame(card.body, bg=PALETTE["bg_card"])
            row.pack(fill="x")
            text = tk.Frame(row, bg=PALETTE["bg_card"])
            text.pack(side="left", fill="both", expand=True)
            tk.Label(text, text=intro, font=FONTS.ui, fg=PALETTE["ink_secondary"],
                     bg=PALETTE["bg_card"], wraplength=640 if img else 980,
                     justify="left").pack(anchor="w", pady=(0, 6))
            bullet_list(text, bullets, wrap=640 if img else 980)
            if img:
                lbl = image_label(row, img, max_width=300, max_height=220)
                if lbl:
                    lbl.pack(side="right", padx=(16, 0))

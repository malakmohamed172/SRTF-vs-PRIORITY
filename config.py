# config.py
import customtkinter as ctk

BG = "#0b1020"
SURFACE = "#111827"
SURFACE2 = "#172033"
TEXT = "#e5e7eb"
PRI_COL = "#8b5cf6"
SRTF_COL = "#14b8a6"
ACCENT = "#f59e0b"
DANGER = "#f43f5e"
SUCCESS = "#22c55e"

PROCESS_COLORS = ["#8b5cf6", "#14b8a6", "#f59e0b", "#ec4899", "#38bdf8", "#a3e635", "#fb7185"]

SCENARIOS = {
    "A: Basic": [
        {"pid": "P1", "at": 0, "bt": 8, "pr": 3},
        {"pid": "P2", "at": 1, "bt": 4, "pr": 1},
        {"pid": "P3", "at": 2, "bt": 9, "pr": 4},
        {"pid": "P4", "at": 3, "bt": 5, "pr": 2}
    ],
    "B: Priority vs Burst": [
        {"pid": "P1", "at": 0, "bt": 12, "pr": 1},
        {"pid": "P2", "at": 2, "bt": 2, "pr": 4},
        {"pid": "P3", "at": 3, "bt": 3, "pr": 5},
        {"pid": "P4", "at": 5, "bt": 1, "pr": 3}
    ],
    "C: Starvation": [
        {"pid": "P1", "at": 0, "bt": 15, "pr": 5},
        {"pid": "P2", "at": 1, "bt": 2,  "pr": 1},
        {"pid": "P3", "at": 2, "bt": 2,  "pr": 1},
        {"pid": "P4", "at": 3, "bt": 2,  "pr": 1},
        {"pid": "P5", "at": 4, "bt": 2,  "pr": 1}
    ],
    "Same Priority": [
        {"pid": "P1", "at": 0, "bt": 6, "pr": 2},
        {"pid": "P2", "at": 1, "bt": 2, "pr": 2},
        {"pid": "P3", "at": 3, "bt": 8, "pr": 2},
        {"pid": "P4", "at": 4, "bt": 3, "pr": 2}
    ],
    "Same Burst": [
        {"pid": "P1", "at": 0, "bt": 5, "pr": 3},
        {"pid": "P2", "at": 1, "bt": 5, "pr": 1},
        {"pid": "P3", "at": 2, "bt": 5, "pr": 4},
        {"pid": "P4", "at": 3, "bt": 5, "pr": 2}
    ],
    "Same Arrival": [
        {"pid": "P1", "at": 0, "bt": 7, "pr": 2},
        {"pid": "P2", "at": 0, "bt": 3, "pr": 4},
        {"pid": "P3", "at": 0, "bt": 5, "pr": 1},
        {"pid": "P4", "at": 0, "bt": 2, "pr": 3}
    ],
    "SRTF Starvation": [
        {"pid": "P1", "at": 0, "bt": 20, "pr": 1},
        {"pid": "P2", "at": 2, "bt": 3, "pr": 3},
        {"pid": "P3", "at": 4, "bt": 2, "pr": 3},
        {"pid": "P4", "at": 6, "bt": 1, "pr": 3},
        {"pid": "P5", "at": 8, "bt": 2, "pr": 3}
    ]
}

def setup_ctk_theme():
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

import tkinter as tk
from tkinter import messagebox

import customtkinter as ctk
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from config import (
    ACCENT,
    BG,
    DANGER,
    PRI_COL,
    PROCESS_COLORS,
    SCENARIOS,
    SRTF_COL,
    SUCCESS,
    SURFACE,
    SURFACE2,
    TEXT,
)
from scheduler_logic import avg, detect_starvation, generate_comparison, simulate_priority, simulate_srtf


MUTED = "#94a3b8"
FROST = "#202638"
LINE = "#30384f"


def validate_pid(pid, existing_pids):
    if not pid:
        return "Process ID cannot be empty."
    if not pid.isalnum():
        return "Process ID must be letters and numbers only, like P1 or A2."
    if pid in existing_pids:
        return f"Process ID '{pid}' already exists."
    return None


def validate_number(value, field_name, allow_zero=True):
    try:
        parsed = int(value)
        if allow_zero and parsed < 0:
            return f"{field_name} must be 0 or greater."
        if not allow_zero and parsed <= 0:
            return f"{field_name} must be greater than 0."
        return None
    except ValueError:
        return f"{field_name} must be a whole number."


class SchedulerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("SRTF vs Priority CPU Scheduling Lab")
        self.geometry("1440x900")
        self.minsize(1180, 780)
        ctk.set_appearance_mode("dark")
        self.configure(fg_color=BG)

        self.processes = []
        self.stat_labels = {}
        self.gantt_canvases = []

        self._build_ui()
        self.load_scenario("A: Basic")

    def _build_ui(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(self, width=280, corner_radius=0, fg_color="#111827")
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        self.main = ctk.CTkScrollableFrame(self, fg_color=BG, corner_radius=0)
        self.main.grid(row=0, column=1, sticky="nsew")
        self.main.grid_columnconfigure(0, weight=1)

        self._build_sidebar()
        self._build_header()
        self._build_metrics()
        self._build_input_section()
        self._build_table_section()
        self._build_results_workspace()

    def _build_sidebar(self):
        brand = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=22, pady=(24, 20))
        ctk.CTkLabel(
            brand,
            text="CPU Scheduler",
            font=("Segoe UI", 25, "bold"),
            text_color="#f8fafc",
            anchor="w",
        ).pack(fill="x")
        ctk.CTkLabel(
            brand,
            text="Priority vs SRTF simulator",
            font=("Segoe UI", 13),
            text_color=MUTED,
            anchor="w",
        ).pack(fill="x", pady=(4, 0))

        ctk.CTkLabel(
            self.sidebar,
            text="SCENARIOS",
            font=("Segoe UI", 11, "bold"),
            text_color="#64748b",
            anchor="w",
        ).pack(fill="x", padx=24, pady=(8, 8))

        for name in SCENARIOS:
            ctk.CTkButton(
                self.sidebar,
                text=name,
                height=38,
                corner_radius=8,
                fg_color="transparent",
                hover_color=FROST,
                text_color=TEXT,
                anchor="w",
                font=("Segoe UI", 13),
                command=lambda n=name: self.load_scenario(n),
            ).pack(fill="x", padx=16, pady=2)

        info = ctk.CTkFrame(self.sidebar, fg_color=FROST, corner_radius=8)
        info.pack(side="bottom", fill="x", padx=18, pady=22)
        ctk.CTkLabel(
            info,
            text="Priority: lower number runs first\nSRTF: shortest remaining burst wins",
            justify="left",
            font=("Segoe UI", 12),
            text_color=MUTED,
        ).pack(fill="x", padx=14, pady=14)

    def _build_header(self):
        header = ctk.CTkFrame(self.main, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(24, 12))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="SRTF vs Priority",
            font=("Segoe UI", 34, "bold"),
            text_color="#f8fafc",
            anchor="w",
        ).grid(row=0, column=0, sticky="ew")
        ctk.CTkLabel(
            header,
            text="Build workloads, run both schedulers, and compare waiting, turnaround, response, and starvation risk.",
            font=("Segoe UI", 14),
            text_color=MUTED,
            anchor="w",
        ).grid(row=1, column=0, sticky="ew", pady=(5, 0))

        ctk.CTkButton(
            header,
            text="Run simulation",
            width=150,
            height=42,
            corner_radius=8,
            fg_color=SUCCESS,
            hover_color="#16a34a",
            font=("Segoe UI", 13, "bold"),
            command=self.run_simulation,
        ).grid(row=0, column=1, rowspan=2, padx=(16, 0))

    def _build_metrics(self):
        self.metrics = ctk.CTkFrame(self.main, fg_color="transparent")
        self.metrics.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 12))
        for i in range(4):
            self.metrics.grid_columnconfigure(i, weight=1, uniform="stats")

        cards = [
            ("Processes", "process_count", "#38bdf8"),
            ("Total burst", "total_burst", ACCENT),
            ("Best waiting", "best_waiting", SRTF_COL),
            ("Fairness risk", "fairness", DANGER),
        ]
        for col, (title, key, color) in enumerate(cards):
            card = ctk.CTkFrame(self.metrics, fg_color=SURFACE, corner_radius=8, border_width=1, border_color=LINE)
            card.grid(row=0, column=col, sticky="ew", padx=(0 if col == 0 else 8, 0))
            ctk.CTkLabel(card, text=title, font=("Segoe UI", 12), text_color=MUTED, anchor="w").pack(
                fill="x", padx=16, pady=(12, 0)
            )
            value = ctk.CTkLabel(card, text="--", font=("Segoe UI", 24, "bold"), text_color=color, anchor="w")
            value.pack(fill="x", padx=16, pady=(0, 12))
            self.stat_labels[key] = value

    def _build_input_section(self):
        panel = self._panel(self.main, row=2)
        panel.grid_columnconfigure(4, weight=1)

        labels = ["Process ID", "Arrival", "Burst", "Priority"]
        for col, label in enumerate(labels):
            ctk.CTkLabel(panel, text=label, font=("Segoe UI", 12, "bold"), text_color=MUTED).grid(
                row=0, column=col, sticky="w", padx=(16, 8), pady=(14, 4)
            )

        entry_style = {
            "height": 40,
            "corner_radius": 8,
            "fg_color": SURFACE2,
            "border_color": LINE,
            "text_color": TEXT,
            "font": ("Segoe UI", 13),
        }
        self.pid_entry = ctk.CTkEntry(panel, width=130, placeholder_text="P1", **entry_style)
        self.at_entry = ctk.CTkEntry(panel, width=130, placeholder_text="0", **entry_style)
        self.bt_entry = ctk.CTkEntry(panel, width=130, placeholder_text="5", **entry_style)
        self.pr_entry = ctk.CTkEntry(panel, width=130, placeholder_text="2", **entry_style)
        for col, entry in enumerate([self.pid_entry, self.at_entry, self.bt_entry, self.pr_entry]):
            entry.grid(row=1, column=col, sticky="w", padx=(16, 8), pady=(0, 14))

        ctk.CTkButton(
            panel,
            text="Add process",
            height=40,
            width=132,
            corner_radius=8,
            fg_color=PRI_COL,
            hover_color="#6366f1",
            font=("Segoe UI", 13, "bold"),
            command=self.add_process,
        ).grid(row=1, column=4, sticky="w", padx=(10, 8), pady=(0, 14))
        ctk.CTkButton(
            panel,
            text="Clear",
            height=40,
            width=92,
            corner_radius=8,
            fg_color=FROST,
            hover_color="#334155",
            font=("Segoe UI", 13),
            command=self.clear_all,
        ).grid(row=1, column=5, sticky="e", padx=(8, 16), pady=(0, 14))

        self.warn_label = ctk.CTkLabel(panel, text="", font=("Segoe UI", 12), text_color=DANGER, anchor="w")
        self.warn_label.grid(row=2, column=0, columnspan=6, sticky="ew", padx=16, pady=(0, 12))

    def _build_table_section(self):
        panel = self._panel(self.main, row=3)
        panel.grid_columnconfigure(0, weight=1)
        self._section_title(panel, "Process Queue", "Live workload before simulation")

        self.proc_scroll = ctk.CTkScrollableFrame(panel, fg_color="transparent", height=190, corner_radius=0)
        self.proc_scroll.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 14))
        self.proc_scroll.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)

    def _build_results_workspace(self):
        panel = self._panel(self.main, row=4)
        panel.grid_columnconfigure(0, weight=1)
        self._section_title(panel, "Analysis Workspace", "Charts, result tables, comparison, and recommendation")

        self.tabs = ctk.CTkTabview(panel, fg_color=SURFACE, segmented_button_fg_color=SURFACE2)
        self.tabs.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 16))
        for name in ["Gantt", "Tables", "Comparison", "Conclusion"]:
            self.tabs.add(name)

        self.gantt_pri_frame = self._tab_panel(self.tabs.tab("Gantt"))
        self.gantt_srtf_frame = self._tab_panel(self.tabs.tab("Gantt"))
        self.pri_results_frame = self._tab_panel(self.tabs.tab("Tables"))
        self.srtf_results_frame = self._tab_panel(self.tabs.tab("Tables"))
        self.comparison_frame = self._tab_panel(self.tabs.tab("Comparison"))
        self.conclusion_frame = self._tab_panel(self.tabs.tab("Conclusion"))

        self._empty_state(self.gantt_pri_frame, "Run a simulation to draw the Priority Gantt chart.")
        self._empty_state(self.gantt_srtf_frame, "Run a simulation to draw the SRTF Gantt chart.")
        self._empty_state(self.pri_results_frame, "Run a simulation to fill Priority metrics.")
        self._empty_state(self.srtf_results_frame, "Run a simulation to fill SRTF metrics.")
        self._empty_state(self.comparison_frame, "Run a simulation to compare the algorithms.")

        self.conclusion_text = ctk.CTkTextbox(
            self.conclusion_frame,
            height=360,
            corner_radius=8,
            fg_color="#0f172a",
            border_width=1,
            border_color=LINE,
            text_color=TEXT,
            font=("Consolas", 12),
        )
        self.conclusion_text.pack(fill="both", expand=True, padx=14, pady=14)
        self.conclusion_text.insert("end", "Run a simulation to generate the final conclusion.")
        self.conclusion_text.configure(state="disabled")

    def _panel(self, parent, row):
        panel = ctk.CTkFrame(parent, fg_color=SURFACE, corner_radius=8, border_width=1, border_color=LINE)
        panel.grid(row=row, column=0, sticky="ew", padx=24, pady=(0, 14))
        return panel

    def _tab_panel(self, parent):
        frame = ctk.CTkFrame(parent, fg_color=SURFACE2, corner_radius=8, border_width=1, border_color=LINE)
        frame.pack(fill="both", expand=True, padx=8, pady=8)
        return frame

    def _section_title(self, parent, title, subtitle):
        wrap = ctk.CTkFrame(parent, fg_color="transparent")
        wrap.grid(row=0, column=0, sticky="ew", padx=16, pady=(14, 10))
        ctk.CTkLabel(wrap, text=title, font=("Segoe UI", 18, "bold"), text_color="#f8fafc", anchor="w").pack(
            fill="x"
        )
        ctk.CTkLabel(wrap, text=subtitle, font=("Segoe UI", 12), text_color=MUTED, anchor="w").pack(fill="x")

    def _empty_state(self, parent, text):
        for widget in parent.winfo_children():
            widget.destroy()
        ctk.CTkLabel(parent, text=text, font=("Segoe UI", 13), text_color="#64748b").pack(pady=34)

    def add_process(self):
        self.warn_label.configure(text="")
        pid = self.pid_entry.get().strip().upper()
        at_raw = self.at_entry.get().strip()
        bt_raw = self.bt_entry.get().strip()
        pr_raw = self.pr_entry.get().strip()

        existing_pids = [p["pid"] for p in self.processes]
        for error in [
            validate_pid(pid, existing_pids),
            validate_number(at_raw, "Arrival time", allow_zero=True),
            validate_number(bt_raw, "Burst time", allow_zero=False),
            validate_number(pr_raw, "Priority", allow_zero=False),
        ]:
            if error:
                self.warn_label.configure(text=f"Warning: {error}")
                return

        self.processes.append({"pid": pid, "at": int(at_raw), "bt": int(bt_raw), "pr": int(pr_raw)})
        self.refresh_process_table()
        self._refresh_workload_stats()
        for entry in [self.pid_entry, self.at_entry, self.bt_entry, self.pr_entry]:
            entry.delete(0, "end")
        self.pid_entry.focus()

    def refresh_process_table(self):
        for widget in self.proc_scroll.winfo_children():
            widget.destroy()

        headers = [("PID", 0), ("Arrival", 1), ("Burst", 2), ("Priority", 3), ("", 4)]
        header = ctk.CTkFrame(self.proc_scroll, fg_color=FROST, corner_radius=8)
        header.grid(row=0, column=0, columnspan=5, sticky="ew", pady=(0, 6))
        header.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)
        for text, col in headers:
            ctk.CTkLabel(header, text=text, font=("Segoe UI", 12, "bold"), text_color=MUTED).grid(
                row=0, column=col, sticky="ew", padx=8, pady=8
            )

        if not self.processes:
            ctk.CTkLabel(
                self.proc_scroll,
                text="No processes yet. Add one manually or load a scenario.",
                font=("Segoe UI", 13),
                text_color="#64748b",
            ).grid(row=1, column=0, columnspan=5, pady=22)
            return

        for row_index, process in enumerate(self.processes, start=1):
            row = ctk.CTkFrame(self.proc_scroll, fg_color=SURFACE if row_index % 2 else FROST, corner_radius=8)
            row.grid(row=row_index, column=0, columnspan=5, sticky="ew", pady=2)
            row.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)
            color = PROCESS_COLORS[(row_index - 1) % len(PROCESS_COLORS)]
            values = [process["pid"], process["at"], process["bt"], process["pr"]]
            for col, value in enumerate(values):
                ctk.CTkLabel(
                    row,
                    text=str(value),
                    font=("Segoe UI", 13, "bold" if col == 0 else "normal"),
                    text_color=color if col == 0 else TEXT,
                ).grid(row=0, column=col, sticky="ew", padx=8, pady=8)
            ctk.CTkButton(
                row,
                text="Remove",
                width=82,
                height=30,
                corner_radius=7,
                fg_color="#3f1f2c",
                hover_color=DANGER,
                font=("Segoe UI", 12),
                command=lambda idx=row_index - 1: self.delete_process(idx),
            ).grid(row=0, column=4, padx=8, pady=6)

    def delete_process(self, idx):
        self.processes.pop(idx)
        self.refresh_process_table()
        self._refresh_workload_stats()

    def clear_all(self):
        self.processes = []
        self.warn_label.configure(text="")
        self.refresh_process_table()
        self._refresh_workload_stats()
        for frame, text in [
            (self.gantt_pri_frame, "Run a simulation to draw the Priority Gantt chart."),
            (self.gantt_srtf_frame, "Run a simulation to draw the SRTF Gantt chart."),
            (self.pri_results_frame, "Run a simulation to fill Priority metrics."),
            (self.srtf_results_frame, "Run a simulation to fill SRTF metrics."),
            (self.comparison_frame, "Run a simulation to compare the algorithms."),
        ]:
            self._empty_state(frame, text)

    def load_scenario(self, name):
        self.processes = [dict(process) for process in SCENARIOS[name]]
        self.warn_label.configure(text="" if hasattr(self, "warn_label") else "")
        self.refresh_process_table()
        self._refresh_workload_stats()

    def run_simulation(self):
        self.warn_label.configure(text="")
        if len(self.processes) < 2:
            self.warn_label.configure(text="Warning: add at least two processes before running.")
            return

        pri_ps, pri_timeline = simulate_priority(self.processes)
        srtf_ps, srtf_timeline = simulate_srtf(self.processes)

        self._draw_gantt_chart(self.gantt_pri_frame, pri_timeline, pri_ps + srtf_ps, "Priority Scheduling", PRI_COL)
        self._draw_gantt_chart(
            self.gantt_srtf_frame,
            srtf_timeline,
            pri_ps + srtf_ps,
            "Shortest Remaining Time First",
            SRTF_COL,
        )
        self._render_results_table(self.pri_results_frame, pri_ps, PRI_COL, "Priority Results")
        self._render_results_table(self.srtf_results_frame, srtf_ps, SRTF_COL, "SRTF Results")
        self._render_comparison(pri_ps, srtf_ps)
        self._render_conclusion(pri_ps, srtf_ps)
        self._refresh_result_stats(pri_ps, srtf_ps)
        self.tabs.set("Gantt")

    def _refresh_workload_stats(self):
        count = len(self.processes)
        burst = sum(p["bt"] for p in self.processes)
        self.stat_labels["process_count"].configure(text=str(count))
        self.stat_labels["total_burst"].configure(text=str(burst))
        self.stat_labels["best_waiting"].configure(text="Run")
        self.stat_labels["fairness"].configure(text="Pending")

    def _refresh_result_stats(self, pri_ps, srtf_ps):
        p_wait = avg(pri_ps, "wt")
        s_wait = avg(srtf_ps, "wt")
        best = "SRTF" if s_wait < p_wait else "Priority" if p_wait < s_wait else "Tie"
        starved = detect_starvation(pri_ps) + detect_starvation(srtf_ps)
        self.stat_labels["best_waiting"].configure(text=best)
        self.stat_labels["fairness"].configure(text="Risk" if starved else "Clear")

    def _draw_gantt_chart(self, parent_frame, timeline, all_ps, title, title_color):
        for widget in parent_frame.winfo_children():
            widget.destroy()

        plt.style.use("dark_background")
        fig, ax = plt.subplots(1, 1, figsize=(12, 2.35), dpi=100)
        fig.patch.set_facecolor(SURFACE2)
        ax.set_facecolor(SURFACE2)

        all_pids = list(dict.fromkeys([p["pid"] for p in all_ps]))
        color_map = {pid: PROCESS_COLORS[i % len(PROCESS_COLORS)] for i, pid in enumerate(all_pids)}

        for pid, start, end in timeline:
            width = end - start
            ax.barh(0, width, left=start, color=color_map.get(pid, PRI_COL), edgecolor="#020617", linewidth=1, height=0.44)
            if width > 0.45:
                ax.text(
                    (start + end) / 2,
                    0,
                    pid,
                    ha="center",
                    va="center",
                    color="white",
                    fontweight="bold",
                    fontsize=9,
                    fontfamily="Segoe UI",
                )
            ax.text(start, -0.36, str(start), ha="center", va="top", color=MUTED, fontsize=8)
        if timeline:
            ax.text(timeline[-1][2], -0.36, str(timeline[-1][2]), ha="center", va="top", color=MUTED, fontsize=8)

        ax.set_title(title, color=title_color, fontsize=13, fontweight="bold", loc="left", pad=12)
        ax.set_yticks([])
        ax.set_xlabel("CPU time", color=MUTED, labelpad=10)
        ax.tick_params(colors=MUTED, labelsize=8)
        ax.grid(axis="x", color="#334155", alpha=0.22, linewidth=0.8)
        for spine in ["top", "left", "right"]:
            ax.spines[spine].set_visible(False)
        ax.spines["bottom"].set_color("#475569")

        legend_patches = [mpatches.Patch(color=color_map[pid], label=pid) for pid in all_pids]
        fig.legend(handles=legend_patches, loc="lower right", ncol=max(1, min(len(all_pids), 8)), framealpha=0.0, fontsize=9)
        plt.tight_layout(rect=[0, 0.08, 1, 1])

        canvas = FigureCanvasTkAgg(fig, master=parent_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=14, pady=14)
        self.gantt_canvases.append(canvas)
        plt.close(fig)

    def _render_results_table(self, parent, processes, color, title):
        for widget in parent.winfo_children():
            widget.destroy()

        ctk.CTkLabel(parent, text=title, font=("Segoe UI", 16, "bold"), text_color=color, anchor="w").pack(
            fill="x", padx=14, pady=(14, 8)
        )
        table = ctk.CTkFrame(parent, fg_color="transparent")
        table.pack(fill="x", padx=14, pady=(0, 14))
        headers = ["PID", "AT", "BT", "PR", "FT", "WT", "TAT", "RT"]
        for col, header in enumerate(headers):
            table.grid_columnconfigure(col, weight=1, uniform="results")
            ctk.CTkLabel(table, text=header, font=("Segoe UI", 12, "bold"), text_color=MUTED).grid(
                row=0, column=col, sticky="ew", padx=4, pady=6
            )

        for row_index, process in enumerate(processes, start=1):
            values = [process["pid"], process["at"], process["bt"], process["pr"], process["ft"], process["wt"], process["tat"], process["rt"]]
            for col, value in enumerate(values):
                ctk.CTkLabel(
                    table,
                    text=str(value),
                    font=("Segoe UI", 12, "bold" if col == 0 else "normal"),
                    text_color=color if col == 0 else TEXT,
                    fg_color=SURFACE if row_index % 2 else FROST,
                    corner_radius=6,
                    height=30,
                ).grid(row=row_index, column=col, sticky="ew", padx=4, pady=3)

        avg_row = len(processes) + 1
        ctk.CTkLabel(table, text="AVG", font=("Segoe UI", 12, "bold"), text_color=ACCENT).grid(
            row=avg_row, column=0, sticky="ew", padx=4, pady=(8, 4)
        )
        for col, key in zip([5, 6, 7], ["wt", "tat", "rt"]):
            ctk.CTkLabel(table, text=f"{avg(processes, key):.2f}", font=("Segoe UI", 12, "bold"), text_color=ACCENT).grid(
                row=avg_row, column=col, sticky="ew", padx=4, pady=(8, 4)
            )

    def _render_comparison(self, pri_ps, srtf_ps):
        for widget in self.comparison_frame.winfo_children():
            widget.destroy()

        metrics = [
            ("Average waiting time", avg(pri_ps, "wt"), avg(srtf_ps, "wt")),
            ("Average turnaround time", avg(pri_ps, "tat"), avg(srtf_ps, "tat")),
            ("Average response time", avg(pri_ps, "rt"), avg(srtf_ps, "rt")),
        ]
        for row_index, (metric, pri_value, srtf_value) in enumerate(metrics):
            winner = "SRTF" if srtf_value < pri_value else "Priority" if pri_value < srtf_value else "Tie"
            color = SRTF_COL if winner == "SRTF" else PRI_COL if winner == "Priority" else ACCENT
            row = ctk.CTkFrame(self.comparison_frame, fg_color=SURFACE if row_index % 2 == 0 else FROST, corner_radius=8)
            row.pack(fill="x", padx=14, pady=(14 if row_index == 0 else 4, 4))
            for text, width, text_color, weight in [
                (metric, 260, TEXT, "normal"),
                (f"Priority {pri_value:.2f}", 180, PRI_COL, "bold"),
                (f"SRTF {srtf_value:.2f}", 180, SRTF_COL, "bold"),
                (winner, 150, color, "bold"),
            ]:
                ctk.CTkLabel(row, text=text, width=width, font=("Segoe UI", 13, weight), text_color=text_color, anchor="w").pack(
                    side="left", padx=14, pady=12
                )

        p_starved = detect_starvation(pri_ps)
        s_starved = detect_starvation(srtf_ps)
        risk = ctk.CTkFrame(self.comparison_frame, fg_color="#13251d" if not (p_starved or s_starved) else "#301923", corner_radius=8)
        risk.pack(fill="x", padx=14, pady=(8, 14))
        risk_text = "No significant starvation detected."
        if p_starved or s_starved:
            risk_text = f"Priority risk: {', '.join(p_starved) or 'none'} | SRTF risk: {', '.join(s_starved) or 'none'}"
        ctk.CTkLabel(
            risk,
            text=risk_text,
            font=("Segoe UI", 13, "bold"),
            text_color=SUCCESS if not (p_starved or s_starved) else DANGER,
            anchor="w",
        ).pack(fill="x", padx=14, pady=12)

    def _render_conclusion(self, pri_ps, srtf_ps):
        text = generate_comparison(pri_ps, srtf_ps)
        self.conclusion_text.configure(state="normal")
        self.conclusion_text.delete("1.0", "end")
        self.conclusion_text.insert("end", text)
        self.conclusion_text.configure(state="disabled")

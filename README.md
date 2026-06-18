# SRTF vs Priority CPU Scheduling Simulator

A polished desktop simulator for comparing preemptive Priority Scheduling and SRTF (Shortest Remaining Time First). It lets you build CPU workloads, load test scenarios, visualize Gantt charts, compare timing metrics, and inspect starvation risk.

![Application screenshot](assets/screenshot.png)

## Features

- Modern CustomTkinter dashboard UI with scenario sidebar and live workload stats.
- Priority and SRTF simulations with arrival time, burst time, and priority inputs.
- Gantt chart visualization for both algorithms.
- Result tables for finish time, waiting time, turnaround time, and response time.
- Comparison summary and generated final recommendation.

## Run Locally

```bash
python -m pip install -r requirements.txt
python main.py
```

## Project Structure

```text
main.py              App entry point
app_ui.py            CustomTkinter user interface
scheduler_logic.py   Scheduling algorithms and comparison logic
config.py            Theme colors and built-in scenarios
```

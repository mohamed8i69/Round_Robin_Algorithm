# Round Robin Scheduler

A PySide6 desktop app that simulates Round Robin CPU scheduling and visualizes
the ready queue, CPU activity, and Gantt timeline.

## Requirements

- Python 3.10–3.14 (developed and verified with Python 3.14.7)
- PySide6 6.12.1

## Run on Windows

From this directory:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

## Use the application

1. Set the process count (1–20) and Time Quantum.
2. Select **Generate Table**, then enter each process's arrival and burst time,
   or choose **Generate Random Data**.
3. Select **Run Simulation**. The result table and averages appear, and the
   event playback starts automatically.
4. Use **Pause**, **Resume**, **Step**, **Skip to End**, and the speed slider to
   control playback. The Gantt chart includes CPU idle periods.
5. Select **Reset** to clear the current simulation and enter another case.

The ready-queue rule is deterministic: processes arriving during a time slice,
including at its end, are queued before the process that was preempted.

Keyboard shortcuts: `Ctrl+Enter` runs the simulation; `Ctrl+R` resets it.
Use **Dark mode** / **Light mode** to switch the interface theme.

## Tests

Run the unit and UI tests with:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The tests cover scheduling order, idle periods, computed metrics, invalid input,
random data bounds, theme switching, and playback controls.

## Screenshots

![Initial input screen](screenshots/input-screen.png)

![Simulation results and playback](screenshots/simulation-results.png)

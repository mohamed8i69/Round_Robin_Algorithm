from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QApplication,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSlider,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.models import SimulationEvent, SimulationResult
from app.random_data import generate_random_data
from app.scheduler import simulate_round_robin
from app.theme import stylesheet_for
from app.ui.gantt_chart import GanttChart
from app.validators import (
    validate_process_count,
    validate_process_rows,
    validate_time_quantum,
)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Round Robin Scheduler")
        self.resize(1000, 700)
        self._build_ui()
        self._set_table_values([("0", "1"), ("0", "1"), ("0", "1")])
        self._dark_mode = False
        self._set_theme()
        self._install_shortcuts()

    def _build_ui(self) -> None:
        self.latest_result: SimulationResult | None = None
        self._playback_events: tuple[SimulationEvent, ...] = ()
        self._playback_index = 0
        self._ready_queue: list[str] = []
        self._playback_timer = QTimer(self)
        self._playback_timer.setInterval(500)
        self._playback_timer.timeout.connect(self._advance_playback)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        central_widget = QWidget()
        main_layout = QVBoxLayout(central_widget)

        header_layout = QHBoxLayout()
        title = QLabel("Round Robin CPU Scheduler")
        title.setObjectName("pageTitle")
        header_layout.addWidget(title)
        header_layout.addStretch()
        self.theme_button = QPushButton("Dark mode")
        self.theme_button.clicked.connect(self._toggle_theme)
        header_layout.addWidget(self.theme_button)
        main_layout.addLayout(header_layout)

        settings = QGroupBox("Simulation settings")
        settings_layout = QHBoxLayout(settings)
        settings_layout.addWidget(QLabel("Number of processes"))
        self.process_count_input = QLineEdit("3")
        self.process_count_input.setMaximumWidth(100)
        self.process_count_input.setAccessibleName("Number of processes")
        settings_layout.addWidget(self.process_count_input)
        settings_layout.addWidget(QLabel("Time Quantum"))
        self.quantum_input = QLineEdit("2")
        self.quantum_input.setMaximumWidth(100)
        self.quantum_input.setAccessibleName("Time Quantum")
        settings_layout.addWidget(self.quantum_input)

        self.generate_button = QPushButton("Generate Table")
        self.generate_button.clicked.connect(self._generate_table)
        settings_layout.addWidget(self.generate_button)
        self.random_button = QPushButton("Generate Random Data")
        self.random_button.clicked.connect(self._generate_random_data)
        settings_layout.addWidget(self.random_button)
        self.reset_button = QPushButton("Reset")
        self.reset_button.clicked.connect(self._reset)
        settings_layout.addWidget(self.reset_button)
        self.run_button = QPushButton("Run Simulation")
        self.run_button.clicked.connect(self._run_simulation)
        settings_layout.addWidget(self.run_button)
        settings_layout.addStretch()
        main_layout.addWidget(settings)

        self.input_table = QTableWidget(3, 3)
        self.input_table.setHorizontalHeaderLabels(
            ["Process", "Arrival Time", "Burst Time"]
        )
        self.input_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.input_table.setAlternatingRowColors(True)
        self.input_table.verticalHeader().setVisible(False)
        main_layout.addWidget(self.input_table)

        self.results_group = QGroupBox("Simulation results")
        results_layout = QVBoxLayout(self.results_group)
        self.results_table = QTableWidget(0, 6)
        self.results_table.setHorizontalHeaderLabels(
            [
                "Process",
                "Arrival Time",
                "Burst Time",
                "Completion Time",
                "Turnaround Time",
                "Waiting Time",
            ]
        )
        self.results_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.results_table.setAlternatingRowColors(True)
        self.results_table.verticalHeader().setVisible(False)
        self.results_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        results_layout.addWidget(self.results_table)

        statistics_layout = QHBoxLayout()
        self.average_waiting_label = QLabel("Average Waiting Time: —")
        self.average_turnaround_label = QLabel("Average Turnaround Time: —")
        self.average_waiting_label.setAccessibleName("Average Waiting Time")
        self.average_turnaround_label.setAccessibleName(
            "Average Turnaround Time"
        )
        statistics_layout.addWidget(self.average_waiting_label)
        statistics_layout.addWidget(self.average_turnaround_label)
        statistics_layout.addStretch()
        results_layout.addLayout(statistics_layout)
        main_layout.addWidget(self.results_group)

        self.gantt_group = QGroupBox("Gantt chart")
        gantt_layout = QVBoxLayout(self.gantt_group)
        gantt_scroll_area = QScrollArea()
        gantt_scroll_area.setWidgetResizable(False)
        gantt_scroll_area.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.gantt_chart = GanttChart()
        gantt_scroll_area.setWidget(self.gantt_chart)
        gantt_layout.addWidget(gantt_scroll_area)
        main_layout.addWidget(self.gantt_group)

        self.playback_group = QGroupBox("CPU and ready queue")
        playback_layout = QVBoxLayout(self.playback_group)
        state_layout = QHBoxLayout()
        self.cpu_status_label = QLabel("CPU: Idle")
        self.queue_status_label = QLabel("Ready queue: Empty")
        self.time_status_label = QLabel("Current time: 0")
        state_layout.addWidget(self.cpu_status_label)
        state_layout.addWidget(self.queue_status_label)
        state_layout.addWidget(self.time_status_label)
        playback_layout.addLayout(state_layout)
        self.event_status_label = QLabel("Run a simulation to see its events.")
        self.event_status_label.setWordWrap(True)
        playback_layout.addWidget(self.event_status_label)

        controls_layout = QHBoxLayout()
        self.pause_button = QPushButton("Pause")
        self.pause_button.clicked.connect(self._pause_playback)
        self.resume_button = QPushButton("Resume")
        self.resume_button.clicked.connect(self._resume_playback)
        self.step_button = QPushButton("Step")
        self.step_button.clicked.connect(self._step_playback)
        self.skip_button = QPushButton("Skip to End")
        self.skip_button.clicked.connect(self._skip_to_end)
        controls_layout.addWidget(self.pause_button)
        controls_layout.addWidget(self.resume_button)
        controls_layout.addWidget(self.step_button)
        controls_layout.addWidget(self.skip_button)
        controls_layout.addWidget(QLabel("Speed (ms/event)"))
        self.speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.speed_slider.setRange(100, 1500)
        self.speed_slider.setValue(500)
        self.speed_slider.setAccessibleName("Playback speed in milliseconds")
        self.speed_slider.valueChanged.connect(self._set_playback_speed)
        controls_layout.addWidget(self.speed_slider)
        self.speed_label = QLabel("500 ms")
        controls_layout.addWidget(self.speed_label)
        playback_layout.addLayout(controls_layout)
        main_layout.addWidget(self.playback_group)

        self.results_group.setVisible(False)
        self.gantt_group.setVisible(False)
        self.playback_group.setVisible(False)

        self.status_label = QLabel()
        self.status_label.setWordWrap(True)
        self.status_label.setAccessibleName("Input status")
        main_layout.addWidget(self.status_label)
        main_layout.addStretch()
        scroll_area.setWidget(central_widget)
        self.setCentralWidget(scroll_area)
        self._update_playback_controls()

    def _generate_table(self) -> None:
        try:
            process_count = validate_process_count(self.process_count_input.text())
        except ValueError as error:
            self._show_error(str(error))
            return

        previous_values = self._read_table_values()
        if len(previous_values) != process_count:
            previous_values = [("0", "1")] * process_count
        self._set_table_values(previous_values)
        self._clear_status()

    def _generate_random_data(self) -> None:
        try:
            process_count = validate_process_count(self.process_count_input.text())
        except ValueError as error:
            self._show_error(str(error))
            return

        processes, time_quantum = generate_random_data(process_count)
        self.quantum_input.setText(str(time_quantum))
        self._set_table_values(
            [
                (str(process.arrival_time), str(process.burst_time))
                for process in processes
            ]
        )
        self._clear_status()

    def _reset(self) -> None:
        self.process_count_input.setText("3")
        self.quantum_input.setText("2")
        self._set_table_values([("0", "1"), ("0", "1"), ("0", "1")])
        self._clear_results()
        self._clear_status()

    def _run_simulation(self) -> None:
        if self._has_pending_playback():
            self._show_error(
                "Finish or reset the current simulation before starting another."
            )
            return

        self._clear_results()
        try:
            process_count = validate_process_count(
                self.process_count_input.text()
            )
            time_quantum = validate_time_quantum(self.quantum_input.text())
            processes = validate_process_rows(
                self._read_table_values(), process_count
            )
            result = simulate_round_robin(processes, time_quantum)
        except ValueError as error:
            self._show_error(str(error))
            return

        self._show_results(result)
        self._begin_playback(result)
        self._clear_status()

    def _toggle_theme(self) -> None:
        self._dark_mode = not self._dark_mode
        self._set_theme()

    def _set_theme(self) -> None:
        application = QApplication.instance()
        if application is not None:
            application.setStyleSheet(stylesheet_for(self._dark_mode))
        self.theme_button.setText(
            "Light mode" if self._dark_mode else "Dark mode"
        )

    def _install_shortcuts(self) -> None:
        run_shortcut = QShortcut(QKeySequence("Ctrl+Return"), self)
        run_shortcut.activated.connect(self.run_button.click)
        reset_shortcut = QShortcut(QKeySequence("Ctrl+R"), self)
        reset_shortcut.activated.connect(self.reset_button.click)

    def _show_results(self, result: SimulationResult) -> None:
        self.latest_result = result
        self.results_group.setVisible(True)
        self.results_table.setRowCount(len(result.results))
        self._fit_table_height(self.results_table, len(result.results))
        for row, process in enumerate(result.results):
            values = (
                process.id,
                process.arrival_time,
                process.burst_time,
                process.completion_time,
                process.turnaround_time,
                process.waiting_time,
            )
            for column, value in enumerate(values):
                self.results_table.setItem(
                    row, column, QTableWidgetItem(str(value))
                )

        self.average_waiting_label.setText(
            f"Average Waiting Time: {result.average_waiting_time:.2f}"
        )
        self.average_turnaround_label.setText(
            "Average Turnaround Time: "
            f"{result.average_turnaround_time:.2f}"
        )

    def _clear_results(self) -> None:
        self._playback_timer.stop()
        self._playback_events = ()
        self._playback_index = 0
        self._ready_queue.clear()
        self.latest_result = None
        self.results_table.setRowCount(0)
        self.average_waiting_label.setText("Average Waiting Time: —")
        self.average_turnaround_label.setText("Average Turnaround Time: —")
        self.cpu_status_label.setText("CPU: Idle")
        self.queue_status_label.setText("Ready queue: Empty")
        self.time_status_label.setText("Current time: 0")
        self.event_status_label.setText("Run a simulation to see its events.")
        self.results_group.setVisible(False)
        self.gantt_group.setVisible(False)
        self.playback_group.setVisible(False)
        self.gantt_chart.set_timeline(())
        self._update_playback_controls()

    def _begin_playback(self, result: SimulationResult) -> None:
        self._playback_timer.stop()
        self._playback_events = result.events
        self._playback_index = 0
        self._ready_queue.clear()
        self.cpu_status_label.setText("CPU: Idle")
        self.queue_status_label.setText("Ready queue: Empty")
        self.time_status_label.setText("Current time: 0")
        self.event_status_label.setText("Simulation started.")
        self.gantt_group.setVisible(True)
        self.playback_group.setVisible(True)
        self.gantt_chart.set_timeline(result.gantt_slices)
        self._playback_timer.start()
        self._update_playback_controls()

    def _pause_playback(self) -> None:
        self._playback_timer.stop()
        self._update_playback_controls()

    def _resume_playback(self) -> None:
        if self._has_pending_playback():
            self._playback_timer.start()
        self._update_playback_controls()

    def _step_playback(self) -> None:
        self._playback_timer.stop()
        self._advance_playback()
        self._update_playback_controls()

    def _skip_to_end(self) -> None:
        self._playback_timer.stop()
        while self._playback_index < len(self._playback_events):
            self._advance_playback()
        self._update_playback_controls()

    def _advance_playback(self) -> None:
        if self._playback_index >= len(self._playback_events):
            self._playback_timer.stop()
            self._update_playback_controls()
            return

        event = self._playback_events[self._playback_index]
        self._playback_index += 1
        process_id = event.process_id
        message = ""

        if event.kind == "process_arrived" and process_id is not None:
            self._ready_queue.append(process_id)
            message = f"{process_id} arrived at time {event.time}."
        elif event.kind == "process_started" and process_id is not None:
            if process_id in self._ready_queue:
                self._ready_queue.remove(process_id)
            self.cpu_status_label.setText(f"CPU: Running {process_id}")
            message = f"{process_id} started running at time {event.time}."
        elif event.kind == "cpu_idle":
            self.cpu_status_label.setText("CPU: Idle")
            message = f"CPU is idle from time {event.time}."
        elif event.kind == "quantum_expired" and process_id is not None:
            self.cpu_status_label.setText("CPU: Idle")
            message = f"{process_id}'s time slice ended at time {event.time}."
        elif event.kind == "process_requeued" and process_id is not None:
            self._ready_queue.append(process_id)
            message = f"{process_id} returned to the end of the ready queue."
        elif event.kind == "process_finished" and process_id is not None:
            self.cpu_status_label.setText("CPU: Idle")
            message = f"{process_id} finished at time {event.time}."

        self.queue_status_label.setText(
            "Ready queue: "
            + (", ".join(self._ready_queue) if self._ready_queue else "Empty")
        )
        self.time_status_label.setText(f"Current time: {event.time}")
        self.event_status_label.setText(message)
        self.gantt_chart.set_current_time(event.time)

        if self._playback_index >= len(self._playback_events):
            self._playback_timer.stop()
            self.event_status_label.setText("Simulation playback complete.")
        self._update_playback_controls()

    def _set_playback_speed(self, interval: int) -> None:
        self._playback_timer.setInterval(interval)
        self.speed_label.setText(f"{interval} ms")

    def _has_pending_playback(self) -> bool:
        return self._playback_index < len(self._playback_events)

    def _update_playback_controls(self) -> None:
        has_pending = self._has_pending_playback()
        is_playing = self._playback_timer.isActive()
        self.pause_button.setEnabled(is_playing)
        self.resume_button.setEnabled(has_pending and not is_playing)
        self.step_button.setEnabled(has_pending)
        self.skip_button.setEnabled(has_pending)

    def _read_table_values(self) -> list[tuple[str, str]]:
        values = []
        for row in range(self.input_table.rowCount()):
            arrival_item = self.input_table.item(row, 1)
            burst_item = self.input_table.item(row, 2)
            values.append(
                (
                    arrival_item.text() if arrival_item is not None else "",
                    burst_item.text() if burst_item is not None else "",
                )
            )
        return values

    def _set_table_values(self, values: list[tuple[str, str]]) -> None:
        self.input_table.setRowCount(len(values))
        self._fit_table_height(self.input_table, len(values))
        for row, (arrival_time, burst_time) in enumerate(values):
            process_item = QTableWidgetItem(f"P{row + 1}")
            process_item.setFlags(
                process_item.flags() & ~Qt.ItemFlag.ItemIsEditable
            )
            self.input_table.setItem(row, 0, process_item)
            self.input_table.setItem(row, 1, QTableWidgetItem(arrival_time))
            self.input_table.setItem(row, 2, QTableWidgetItem(burst_time))

    @staticmethod
    def _fit_table_height(table: QTableWidget, row_count: int) -> None:
        header_height = max(table.horizontalHeader().sizeHint().height(), 44)
        row_height = max(table.verticalHeader().defaultSectionSize(), 36)
        table.setFixedHeight(min(600, header_height + row_count * row_height + 16))

    def _show_error(self, message: str) -> None:
        self.status_label.setText(message)
        self.status_label.setStyleSheet("color: #b42318;")

    def _clear_status(self) -> None:
        self.status_label.clear()
        self.status_label.setStyleSheet("")

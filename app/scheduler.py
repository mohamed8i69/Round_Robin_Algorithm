from collections import deque
from collections.abc import Sequence

from app.models import (
    GanttSlice,
    ProcessInput,
    ProcessResult,
    SimulationEvent,
    SimulationResult,
)


def simulate_round_robin(
    processes: Sequence[ProcessInput], time_quantum: int
) -> SimulationResult:
    _validate_inputs(processes, time_quantum)

    ordered_processes = sorted(
        enumerate(processes), key=lambda item: (item[1].arrival_time, item[0])
    )
    remaining_times = {process.id: process.burst_time for process in processes}
    completion_times: dict[str, int] = {}
    ready_queue: deque[ProcessInput] = deque()
    gantt_slices: list[GanttSlice] = []
    events: list[SimulationEvent] = []
    next_process = 0
    current_time = 0

    while len(completion_times) < len(processes):
        while (
            next_process < len(ordered_processes)
            and ordered_processes[next_process][1].arrival_time <= current_time
        ):
            process = ordered_processes[next_process][1]
            ready_queue.append(process)
            events.append(
                SimulationEvent(
                    process.arrival_time, "process_arrived", process.id
                )
            )
            next_process += 1

        if not ready_queue:
            next_arrival = ordered_processes[next_process][1].arrival_time
            gantt_slices.append(GanttSlice(None, current_time, next_arrival))
            events.append(SimulationEvent(current_time, "cpu_idle"))
            current_time = next_arrival
            continue

        process = ready_queue.popleft()
        events.append(SimulationEvent(current_time, "process_started", process.id))
        slice_duration = min(time_quantum, remaining_times[process.id])
        slice_end = current_time + slice_duration
        gantt_slices.append(GanttSlice(process.id, current_time, slice_end))
        remaining_times[process.id] -= slice_duration
        current_time = slice_end

        while (
            next_process < len(ordered_processes)
            and ordered_processes[next_process][1].arrival_time <= current_time
        ):
            arrived_process = ordered_processes[next_process][1]
            ready_queue.append(arrived_process)
            events.append(
                SimulationEvent(
                    arrived_process.arrival_time,
                    "process_arrived",
                    arrived_process.id,
                )
            )
            next_process += 1

        if remaining_times[process.id] == 0:
            completion_times[process.id] = current_time
            events.append(
                SimulationEvent(current_time, "process_finished", process.id)
            )
        else:
            events.append(
                SimulationEvent(current_time, "quantum_expired", process.id)
            )
            ready_queue.append(process)
            events.append(
                SimulationEvent(current_time, "process_requeued", process.id)
            )

    results = tuple(
        ProcessResult(
            id=process.id,
            arrival_time=process.arrival_time,
            burst_time=process.burst_time,
            completion_time=completion_times[process.id],
            turnaround_time=completion_times[process.id] - process.arrival_time,
            waiting_time=(
                completion_times[process.id]
                - process.arrival_time
                - process.burst_time
            ),
        )
        for process in processes
    )

    return SimulationResult(
        results=results,
        gantt_slices=tuple(gantt_slices),
        events=tuple(events),
        average_turnaround_time=(
            sum(result.turnaround_time for result in results) / len(results)
        ),
        average_waiting_time=sum(result.waiting_time for result in results)
        / len(results),
    )


def _validate_inputs(
    processes: Sequence[ProcessInput], time_quantum: int
) -> None:
    if not processes:
        raise ValueError("At least one process is required.")
    if type(time_quantum) is not int or time_quantum <= 0:
        raise ValueError("Time quantum must be a positive integer.")

    process_ids: set[str] = set()
    for process in processes:
        if not isinstance(process, ProcessInput):
            raise TypeError("Each process must be a ProcessInput.")
        if not isinstance(process.id, str) or not process.id.strip():
            raise ValueError("Process IDs must be non-empty strings.")
        if process.id in process_ids:
            raise ValueError(f"Duplicate process ID: {process.id}")
        process_ids.add(process.id)
        if (
            type(process.arrival_time) is not int
            or process.arrival_time < 0
        ):
            raise ValueError(
                f"Arrival time for {process.id} must be a non-negative integer."
            )
        if type(process.burst_time) is not int or process.burst_time <= 0:
            raise ValueError(
                f"Burst time for {process.id} must be a positive integer."
            )

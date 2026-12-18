from dataclasses import dataclass


@dataclass(frozen=True)
class ProcessInput:
    id: str
    arrival_time: int
    burst_time: int


@dataclass(frozen=True)
class ProcessResult:
    id: str
    arrival_time: int
    burst_time: int
    completion_time: int
    turnaround_time: int
    waiting_time: int


@dataclass(frozen=True)
class GanttSlice:
    process_id: str | None
    start_time: int
    end_time: int


@dataclass(frozen=True)
class SimulationEvent:
    time: int
    kind: str
    process_id: str | None = None


@dataclass(frozen=True)
class SimulationResult:
    results: tuple[ProcessResult, ...]
    gantt_slices: tuple[GanttSlice, ...]
    events: tuple[SimulationEvent, ...]
    average_turnaround_time: float
    average_waiting_time: float

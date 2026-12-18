from collections.abc import Sequence

from app.models import ProcessInput

MAX_PROCESS_COUNT = 20


def validate_process_count(value: str) -> int:
    process_count = _parse_integer(value, "Number of processes")
    if not 1 <= process_count <= MAX_PROCESS_COUNT:
        raise ValueError(
            f"Number of processes must be between 1 and {MAX_PROCESS_COUNT}."
        )
    return process_count


def validate_time_quantum(value: str) -> int:
    time_quantum = _parse_integer(value, "Time Quantum")
    if time_quantum <= 0:
        raise ValueError("Time Quantum must be greater than zero.")
    return time_quantum


def validate_process_rows(
    rows: Sequence[tuple[str, str]], expected_count: int
) -> tuple[ProcessInput, ...]:
    if len(rows) != expected_count:
        raise ValueError("Generate the process table before running the simulation.")

    processes = []
    for index, (arrival_text, burst_text) in enumerate(rows, start=1):
        process_id = f"P{index}"
        arrival_time = _parse_integer(arrival_text, f"Arrival Time for {process_id}")
        if arrival_time < 0:
            raise ValueError(
                f"Arrival Time for {process_id} cannot be negative."
            )

        burst_time = _parse_integer(burst_text, f"Burst Time for {process_id}")
        if burst_time <= 0:
            raise ValueError(
                f"Burst Time for {process_id} must be greater than zero."
            )

        processes.append(ProcessInput(process_id, arrival_time, burst_time))

    return tuple(processes)


def _parse_integer(value: str, field_name: str) -> int:
    try:
        return int(value.strip())
    except (AttributeError, ValueError):
        raise ValueError(f"{field_name} must be a whole number.") from None

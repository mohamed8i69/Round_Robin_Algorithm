import random

from app.models import ProcessInput
from app.validators import MAX_PROCESS_COUNT


def generate_random_data(
    process_count: int, rng: random.Random | None = None
) -> tuple[tuple[ProcessInput, ...], int]:
    if type(process_count) is not int or not 1 <= process_count <= MAX_PROCESS_COUNT:
        raise ValueError(
            f"Process count must be between 1 and {MAX_PROCESS_COUNT}."
        )

    generator = rng if rng is not None else random.Random()
    processes = tuple(
        ProcessInput(
            id=f"P{index}",
            arrival_time=generator.randint(0, 10),
            burst_time=generator.randint(1, 10),
        )
        for index in range(1, process_count + 1)
    )
    time_quantum = generator.randint(1, 5)
    return processes, time_quantum

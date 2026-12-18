import unittest

from app.models import ProcessInput
from app.scheduler import simulate_round_robin


class RoundRobinSchedulerTests(unittest.TestCase):
    def test_plan_example_matches_expected_slices_and_metrics(self) -> None:
        result = simulate_round_robin(
            [
                ProcessInput("P1", 0, 5),
                ProcessInput("P2", 1, 3),
                ProcessInput("P3", 2, 1),
            ],
            2,
        )

        self.assertEqual(
            [
                (item.process_id, item.start_time, item.end_time)
                for item in result.gantt_slices
            ],
            [
                ("P1", 0, 2),
                ("P2", 2, 4),
                ("P3", 4, 5),
                ("P1", 5, 7),
                ("P2", 7, 8),
                ("P1", 8, 9),
            ],
        )
        self.assertEqual(
            {
                item.id: (
                    item.completion_time,
                    item.turnaround_time,
                    item.waiting_time,
                )
                for item in result.results
            },
            {"P1": (9, 9, 4), "P2": (8, 7, 4), "P3": (5, 3, 2)},
        )
        self.assertAlmostEqual(result.average_turnaround_time, 19 / 3)
        self.assertAlmostEqual(result.average_waiting_time, 10 / 3)

    def test_single_process_finishes_within_one_quantum(self) -> None:
        result = simulate_round_robin([ProcessInput("P1", 0, 3)], 5)

        self.assertEqual(
            [(item.process_id, item.start_time, item.end_time) for item in result.gantt_slices],
            [("P1", 0, 3)],
        )
        self.assertEqual(
            (result.results[0].completion_time, result.results[0].waiting_time),
            (3, 0),
        )

    def test_equal_arrival_times_keep_input_order(self) -> None:
        result = simulate_round_robin(
            [
                ProcessInput("P1", 0, 2),
                ProcessInput("P2", 0, 1),
                ProcessInput("P3", 0, 1),
            ],
            1,
        )

        self.assertEqual(
            [item.process_id for item in result.gantt_slices],
            ["P1", "P2", "P3", "P1"],
        )

    def test_idle_periods_at_start_and_between_processes(self) -> None:
        result = simulate_round_robin(
            [ProcessInput("P1", 2, 1), ProcessInput("P2", 6, 1)],
            1,
        )

        self.assertEqual(
            [
                (item.process_id, item.start_time, item.end_time)
                for item in result.gantt_slices
            ],
            [(None, 0, 2), ("P1", 2, 3), (None, 3, 6), ("P2", 6, 7)],
        )

    def test_arrival_at_quantum_end_precedes_requeued_process(self) -> None:
        result = simulate_round_robin(
            [ProcessInput("P1", 0, 4), ProcessInput("P2", 2, 1)],
            2,
        )

        self.assertEqual(
            [
                (item.process_id, item.start_time, item.end_time)
                for item in result.gantt_slices
            ],
            [("P1", 0, 2), ("P2", 2, 3), ("P1", 3, 5)],
        )

    def test_quantum_of_one_and_event_recording(self) -> None:
        result = simulate_round_robin(
            [ProcessInput("P1", 0, 2), ProcessInput("P2", 1, 1)],
            1,
        )

        self.assertEqual(
            [item.process_id for item in result.gantt_slices],
            ["P1", "P2", "P1"],
        )
        self.assertIn("process_arrived", [event.kind for event in result.events])
        self.assertIn("process_finished", [event.kind for event in result.events])

    def test_arrival_events_use_actual_times_in_chronological_order(self) -> None:
        result = simulate_round_robin(
            [ProcessInput("P1", 0, 3), ProcessInput("P2", 1, 1)],
            2,
        )

        event_times = [event.time for event in result.events]
        self.assertEqual(event_times, sorted(event_times))
        p2_arrival = next(
            event
            for event in result.events
            if event.kind == "process_arrived" and event.process_id == "P2"
        )
        self.assertEqual(p2_arrival.time, 1)

    def test_rejects_empty_or_invalid_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_round_robin([], 1)
        with self.assertRaises(ValueError):
            simulate_round_robin([ProcessInput("P1", 0, 1)], 0)
        with self.assertRaises(ValueError):
            simulate_round_robin([ProcessInput("P1", -1, 1)], 1)
        with self.assertRaises(ValueError):
            simulate_round_robin([ProcessInput("P1", 0, 0)], 1)
        with self.assertRaises(ValueError):
            simulate_round_robin(
                [ProcessInput("P1", 0, 1), ProcessInput("P1", 1, 1)], 1
            )


if __name__ == "__main__":
    unittest.main()

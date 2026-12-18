import random
import unittest

from app.random_data import generate_random_data


class RandomDataTests(unittest.TestCase):
    def test_generates_requested_count_with_valid_values(self) -> None:
        processes, time_quantum = generate_random_data(5, random.Random(42))

        self.assertEqual(
            [process.id for process in processes],
            [f"P{i}" for i in range(1, 6)],
        )
        self.assertTrue(all(0 <= process.arrival_time <= 10 for process in processes))
        self.assertTrue(all(1 <= process.burst_time <= 10 for process in processes))
        self.assertTrue(1 <= time_quantum <= 5)

    def test_rejects_invalid_process_count(self) -> None:
        for process_count in (0, 21, True):
            with (
                self.subTest(process_count=process_count),
                self.assertRaises(ValueError),
            ):
                generate_random_data(process_count)


if __name__ == "__main__":
    unittest.main()

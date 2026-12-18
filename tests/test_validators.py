import unittest

from app.models import ProcessInput
from app.validators import (
    validate_process_count,
    validate_process_rows,
    validate_time_quantum,
)


class ValidatorTests(unittest.TestCase):
    def test_accepts_valid_configuration(self) -> None:
        self.assertEqual(validate_process_count(" 3 "), 3)
        self.assertEqual(validate_time_quantum("2"), 2)
        self.assertEqual(
            validate_process_rows([("0", "5"), ("2", "3")], 2),
            (
                ProcessInput("P1", 0, 5),
                ProcessInput("P2", 2, 3),
            ),
        )

    def test_rejects_out_of_range_counts_and_nonpositive_quantum(self) -> None:
        for count in ("0", "21", "many"):
            with self.subTest(count=count), self.assertRaises(ValueError):
                validate_process_count(count)
        for quantum in ("0", "-1", "2.5", ""):
            with self.subTest(quantum=quantum), self.assertRaises(ValueError):
                validate_time_quantum(quantum)

    def test_reports_specific_invalid_process_values(self) -> None:
        cases = [
            ([("", "1")], "Arrival Time for P1 must be a whole number."),
            ([("-1", "1")], "Arrival Time for P1 cannot be negative."),
            ([("0", "0")], "Burst Time for P1 must be greater than zero."),
            ([("0", "one")], "Burst Time for P1 must be a whole number."),
        ]
        for rows, message in cases:
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    validate_process_rows(rows, 1)

    def test_rejects_table_row_count_mismatch(self) -> None:
        with self.assertRaisesRegex(ValueError, "Generate the process table"):
            validate_process_rows([("0", "1")], 2)


if __name__ == "__main__":
    unittest.main()

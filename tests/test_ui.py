import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from app.ui.main_window import MainWindow


class MainWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.application = QApplication.instance() or QApplication([])

    def setUp(self) -> None:
        self.window = MainWindow()
        self.addCleanup(self.window.close)
        self.addCleanup(self.window._playback_timer.stop)

    def test_theme_button_switches_between_light_and_dark(self) -> None:
        self.window.theme_button.click()
        self.assertIn("#111827", self.application.styleSheet())
        self.assertEqual(self.window.theme_button.text(), "Light mode")

        self.window.theme_button.click()
        self.assertIn("#f8fafc", self.application.styleSheet())
        self.assertEqual(self.window.theme_button.text(), "Dark mode")

    def test_result_panels_are_hidden_until_simulation(self) -> None:
        self.assertTrue(self.window.results_group.isHidden())
        self.assertTrue(self.window.gantt_group.isHidden())
        self.assertTrue(self.window.playback_group.isHidden())

        self.window.run_button.click()

        self.assertFalse(self.window.results_group.isHidden())
        self.assertFalse(self.window.gantt_group.isHidden())
        self.assertFalse(self.window.playback_group.isHidden())

    def test_input_table_height_keeps_all_initial_rows_visible(self) -> None:
        last_row_bottom = (
            self.window.input_table.rowViewportPosition(2)
            + self.window.input_table.rowHeight(2)
        )
        self.assertLessEqual(
            last_row_bottom, self.window.input_table.viewport().height()
        )

    def test_simulation_results_and_playback_controls(self) -> None:
        self.window.process_count_input.setText("2")
        self.window.quantum_input.setText("2")
        self.window._set_table_values([("0", "3"), ("1", "1")])
        self.window.run_button.click()

        self.assertEqual(self.window.results_table.rowCount(), 2)
        self.assertTrue(self.window._playback_timer.isActive())
        self.window.pause_button.click()
        self.window.step_button.click()
        self.assertEqual(self.window._playback_index, 1)
        self.window.skip_button.click()

        self.assertFalse(self.window._has_pending_playback())
        self.assertEqual(
            self.window.event_status_label.text(),
            "Simulation playback complete.",
        )
        self.assertEqual(self.window.cpu_status_label.text(), "CPU: Idle")

    def test_invalid_quantum_displays_actionable_error(self) -> None:
        self.window.quantum_input.setText("0")
        self.window.run_button.click()

        self.assertIn("Time Quantum", self.window.status_label.text())

    def test_invalid_rerun_does_not_leave_stale_results_visible(self) -> None:
        self.window.run_button.click()
        self.window.pause_button.click()
        self.window.skip_button.click()
        self.window.quantum_input.setText("0")

        self.window.run_button.click()

        self.assertTrue(self.window.results_group.isHidden())
        self.assertEqual(self.window.results_table.rowCount(), 0)
        self.assertIn("Time Quantum", self.window.status_label.text())


if __name__ == "__main__":
    unittest.main()

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPaintEvent, QPainter, QPen
from PySide6.QtWidgets import QWidget

from app.models import GanttSlice


class GanttChart(QWidget):
    _LEFT_MARGIN = 24
    _MAX_PLOT_WIDTH = 60_000
    _PROCESS_COLORS = (
        "#4f46e5",
        "#0891b2",
        "#16a34a",
        "#d97706",
        "#db2777",
        "#7c3aed",
        "#0f766e",
        "#c2410c",
    )

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._slices: tuple[GanttSlice, ...] = ()
        self._current_time = 0
        self._scale = 48.0
        self.setMinimumHeight(120)
        self.setFixedHeight(120)
        self.setMinimumWidth(700)

    def set_timeline(
        self, slices: tuple[GanttSlice, ...], current_time: int = 0
    ) -> None:
        self._slices = slices
        self._current_time = current_time
        total_time = max((item.end_time for item in slices), default=0)
        available_width = self._MAX_PLOT_WIDTH - self._LEFT_MARGIN - 24
        self._scale = min(
            48.0,
            available_width / total_time if total_time > 0 else 48.0,
        )
        width = max(
            700,
            min(
                self._MAX_PLOT_WIDTH,
                self._LEFT_MARGIN + int(total_time * self._scale) + 24,
            ),
        )
        self.setMinimumWidth(width)
        self.update()

    def set_current_time(self, current_time: int) -> None:
        self._current_time = current_time
        self.update()

    def paintEvent(self, event: QPaintEvent) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        palette = {
            process_id: QColor(
                self._PROCESS_COLORS[index % len(self._PROCESS_COLORS)]
            )
            for index, process_id in enumerate(
                dict.fromkeys(
                    item.process_id
                    for item in self._slices
                    if item.process_id is not None
                )
            )
        }

        bar_top = 25
        bar_height = 38
        baseline = bar_top + bar_height
        painter.setPen(QPen(QColor("#94a3b8"), 1))
        painter.drawLine(
            self._LEFT_MARGIN, baseline, self.width() - 12, baseline
        )

        for item in self._slices:
            x = self._LEFT_MARGIN + int(item.start_time * self._scale)
            end_x = self._LEFT_MARGIN + int(item.end_time * self._scale)
            rect_width = max(1, end_x - x)
            if item.process_id is None:
                painter.fillRect(
                    x,
                    bar_top,
                    rect_width,
                    bar_height,
                    QColor("#e2e8f0"),
                )
                painter.setPen(QPen(QColor("#94a3b8"), 1, Qt.PenStyle.DotLine))
                painter.drawRect(x, bar_top, rect_width, bar_height)
                painter.setPen(QColor("#334155"))
                label = "Idle"
            else:
                painter.fillRect(
                    x,
                    bar_top,
                    rect_width,
                    bar_height,
                    palette[item.process_id],
                )
                painter.setPen(QColor("#ffffff"))
                label = item.process_id
            if rect_width >= 30:
                painter.drawText(
                    x,
                    bar_top,
                    rect_width,
                    bar_height,
                    Qt.AlignmentFlag.AlignCenter,
                    label,
                )
            painter.setPen(QColor("#475569"))
            painter.drawText(
                x - 8,
                baseline + 23,
                str(item.start_time),
            )
            painter.drawText(
                end_x - 8,
                baseline + 23,
                str(item.end_time),
            )

        marker_x = self._LEFT_MARGIN + int(self._current_time * self._scale)
        painter.setPen(QPen(QColor("#dc2626"), 2))
        painter.drawLine(marker_x, 15, marker_x, baseline + 5)
        painter.end()

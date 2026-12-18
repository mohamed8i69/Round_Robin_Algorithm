LIGHT_STYLESHEET = """
QMainWindow, QWidget {
    background-color: #f8fafc;
    color: #172033;
    font-family: "Segoe UI";
    font-size: 10pt;
}
QLabel#pageTitle {
    color: #111827;
    font-size: 22pt;
    font-weight: 700;
}
QGroupBox {
    background-color: #ffffff;
    border: 1px solid #dbe3ee;
    border-radius: 10px;
    margin-top: 12px;
    padding: 14px;
    font-weight: 600;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 5px;
}
QLineEdit {
    background-color: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 7px;
}
QLineEdit:focus {
    border: 2px solid #4f46e5;
}
QPushButton {
    background-color: #4f46e5;
    color: #ffffff;
    border: none;
    border-radius: 6px;
    padding: 8px 12px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #4338ca;
}
QPushButton:pressed {
    background-color: #3730a3;
}
QPushButton:disabled {
    background-color: #cbd5e1;
    color: #64748b;
}
QTableWidget {
    background-color: #ffffff;
    alternate-background-color: #f1f5f9;
    gridline-color: #e2e8f0;
    border: 1px solid #dbe3ee;
    border-radius: 6px;
}
QHeaderView::section {
    background-color: #eef2ff;
    color: #312e81;
    border: none;
    padding: 8px;
    font-weight: 700;
}
QScrollBar:horizontal, QScrollBar:vertical {
    background-color: #f1f5f9;
    border: none;
    margin: 0;
}
QScrollBar::handle:horizontal, QScrollBar::handle:vertical {
    background-color: #94a3b8;
    border-radius: 5px;
    min-width: 24px;
    min-height: 24px;
}
QSlider::groove:horizontal {
    background-color: #cbd5e1;
    height: 5px;
    border-radius: 2px;
}
QSlider::handle:horizontal {
    background-color: #4f46e5;
    width: 15px;
    margin: -5px 0;
    border-radius: 7px;
}
"""

DARK_STYLESHEET = """
QMainWindow, QWidget {
    background-color: #111827;
    color: #e5e7eb;
    font-family: "Segoe UI";
    font-size: 10pt;
}
QLabel#pageTitle {
    color: #f8fafc;
    font-size: 22pt;
    font-weight: 700;
}
QGroupBox {
    background-color: #1f2937;
    border: 1px solid #374151;
    border-radius: 10px;
    margin-top: 12px;
    padding: 14px;
    font-weight: 600;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 5px;
}
QLineEdit {
    background-color: #111827;
    color: #f3f4f6;
    border: 1px solid #4b5563;
    border-radius: 6px;
    padding: 7px;
}
QLineEdit:focus {
    border: 2px solid #818cf8;
}
QPushButton {
    background-color: #4f46e5;
    color: #ffffff;
    border: none;
    border-radius: 6px;
    padding: 8px 12px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #6366f1;
}
QPushButton:pressed {
    background-color: #4338ca;
}
QPushButton:disabled {
    background-color: #374151;
    color: #9ca3af;
}
QTableWidget {
    background-color: #1f2937;
    alternate-background-color: #273449;
    color: #e5e7eb;
    gridline-color: #374151;
    border: 1px solid #374151;
    border-radius: 6px;
}
QHeaderView::section {
    background-color: #312e81;
    color: #e0e7ff;
    border: none;
    padding: 8px;
    font-weight: 700;
}
QScrollBar:horizontal, QScrollBar:vertical {
    background-color: #1f2937;
    border: none;
    margin: 0;
}
QScrollBar::handle:horizontal, QScrollBar::handle:vertical {
    background-color: #6b7280;
    border-radius: 5px;
    min-width: 24px;
    min-height: 24px;
}
QSlider::groove:horizontal {
    background-color: #4b5563;
    height: 5px;
    border-radius: 2px;
}
QSlider::handle:horizontal {
    background-color: #818cf8;
    width: 15px;
    margin: -5px 0;
    border-radius: 7px;
}
"""


def stylesheet_for(dark_mode: bool) -> str:
    return DARK_STYLESHEET if dark_mode else LIGHT_STYLESHEET

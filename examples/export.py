"""A standalone utility using the same design tokens, without a sidebar."""

import sys

from PyQt6.QtCore import QSize
from PyQt6.QtWidgets import QApplication, QScrollArea, QVBoxLayout, QWidget

from .components import label
from .controls import ExportPreferences
from .theme import ThemeManager, heading, icon, install_font
from .tokens import GAP, LG


def utility():
    window = QWidget()
    window.setWindowTitle(window.tr("Export preferences"))
    window.setWindowIcon(icon("mark"))
    layout = QVBoxLayout(window)
    layout.setContentsMargins(*[LG] * 4)
    layout.setSpacing(GAP)
    layout.addWidget(heading(label(window.windowTitle()), "page"))
    scroll = QScrollArea()
    scroll.setFrameShape(QScrollArea.Shape.NoFrame)
    scroll.setWidgetResizable(True)
    scroll.setWidget(ExportPreferences())
    layout.addWidget(scroll)
    window.resize(QSize(880, 760).boundedTo(window.screen().availableGeometry().size()))
    return window


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    install_font(app)
    themes = ThemeManager(app)
    window = utility()
    window.show()
    sys.exit(app.exec())

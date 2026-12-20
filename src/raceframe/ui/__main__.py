"""Arranque de la ventana de escritorio."""

import sys

from PySide6.QtWidgets import QApplication

from raceframe import __version__
from raceframe.ui.culling_view import CullingDialog


def create_window():
    return CullingDialog()


def main():
    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName("Picframe Selección")
    app.setApplicationVersion(__version__)
    window = create_window()
    window.showMaximized()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())

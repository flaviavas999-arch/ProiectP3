import sys

from PyQt6.QtWidgets import QApplication

from crisisroute.main_window import CrisisRouteWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("CrisisRoute Manager")
    window = CrisisRouteWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())


# main.py

import sys

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont

from ui.login import LoginWindow


def main():

    app = QApplication(sys.argv)

    app.setApplicationName("Student Learning Portal")
    app.setOrganizationName("SLP")

    app.setFont(QFont("Arial", 10))

    window = LoginWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()

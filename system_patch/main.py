import sys

from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication
from ui.auth_window import AuthWindow


def main():
    app = QApplication(sys.argv)
    # Установка шрифта Times New Roman для всего приложения
    font = QFont("Times New Roman", 10)
    app.setFont(font)

    window = AuthWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
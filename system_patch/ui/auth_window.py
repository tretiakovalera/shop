from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLineEdit, QPushButton, QLabel, QMessageBox
from PyQt6.QtCore import Qt
from database import db
from ui.main_window import MainWindow


class AuthWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Авторизация")
        self.setFixedSize(320, 280)

        layout = QVBoxLayout()
        layout.setSpacing(12)

        # Заголовок окна
        title = QLabel("Магазин обуви")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Поле ввода логина
        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText("Логин")

        # Поле ввода пароля
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Пароль")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

        layout.addWidget(self.login_input)
        layout.addWidget(self.password_input)

        # Кнопка входа
        self.auth_button = QPushButton("Войти")
        self.auth_button.setStyleSheet("background-color: #4CAF50; color: white; padding: 8px;")
        self.auth_button.clicked.connect(self.check_login)

        # Кнопка входа как гость
        self.guest_button = QPushButton("Войти как гость")
        self.guest_button.setStyleSheet("background-color: #2196F3; color: white; padding: 8px;")
        self.guest_button.clicked.connect(self.guest_login)

        layout.addWidget(self.auth_button)
        layout.addWidget(self.guest_button)

        # Информационная подсказка для тестирования
        info = QLabel("Тестовые данные:\nadmin/admin123 | manager/manager123 | user/user123")
        info.setStyleSheet("color: gray; font-size: 9px;")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(info)

        self.setLayout(layout)

    # Проверка логина и пароля при входе
    def check_login(self):
        login = self.login_input.text().strip()
        password = self.password_input.text().strip()

        # Запрос к БД для получения пользователя с ролью
        query = """
            SELECT u.user_id, u.login, u.full_name, r.role_name as role 
            FROM users u 
            JOIN roles r ON u.role_id = r.role_id 
            WHERE u.login = %s AND u.password = %s
        """
        user = db.fetch_one(query, (login, password))

        if user:
            user_data = {
                'id': user['user_id'],
                'login': user['login'],
                'full_name': user['full_name'],
                'role': user['role']
            }
            QMessageBox.information(self, "Успех", f"Добро пожаловать, {user_data['full_name']}!")
            self.open_main_window(user_data)
        else:
            QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль")

    # Вход в гостевом режиме
    def guest_login(self):
        guest_data = {
            'id': 0,
            'login': 'guest',
            'role': 'Guest',
            'full_name': 'Гость'
        }
        self.open_main_window(guest_data)

    # Открытие главного окна и закрытие окна авторизации
    def open_main_window(self, user_data):
        self.main_win = MainWindow(user_data)
        self.main_win.show()
        self.close()
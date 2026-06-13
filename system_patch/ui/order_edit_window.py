from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QComboBox, QSpinBox, QDateEdit, QMessageBox)
from PyQt6.QtCore import QDate
from database import db
from datetime import date


class OrderEditWindow(QWidget):
    def __init__(self, order_id, refresh_callback):
        super().__init__()
        self.order_id = order_id
        self.refresh_callback = refresh_callback
        self.setWindowTitle("Добавление заказа")
        self.setFixedSize(400, 350)

        layout = QVBoxLayout()
        layout.setSpacing(15)

        # Выбор товара
        layout.addWidget(QLabel("Товар:"))
        self.product_combo = QComboBox()
        self.load_products()
        layout.addWidget(self.product_combo)

        # Выбор клиента
        layout.addWidget(QLabel("Клиент:"))
        self.user_combo = QComboBox()
        self.load_users()
        layout.addWidget(self.user_combo)

        # Количество
        layout.addWidget(QLabel("Количество:"))
        self.quantity_spin = QSpinBox()
        self.quantity_spin.setRange(1, 100)
        layout.addWidget(self.quantity_spin)

        # Дата выдачи
        layout.addWidget(QLabel("Дата выдачи:"))
        self.delivery_date = QDateEdit()
        self.delivery_date.setCalendarPopup(True)
        self.delivery_date.setDate(QDate.currentDate().addDays(7))
        layout.addWidget(self.delivery_date)

        # Статус заказа
        layout.addWidget(QLabel("Статус:"))
        self.status_combo = QComboBox()
        self.load_statuses()
        layout.addWidget(self.status_combo)

        # Кнопки
        btn_layout = QHBoxLayout()
        save_btn = QPushButton("Сохранить")
        save_btn.setStyleSheet("background-color: #4CAF50; color: white; padding: 8px;")
        save_btn.clicked.connect(self.save_order)
        cancel_btn = QPushButton("Отмена")
        cancel_btn.clicked.connect(self.close)

        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

    # Список товаров из БД
    def load_products(self):
        products = db.fetch_all("SELECT product_id, product_name FROM products")
        for p in products:
            self.product_combo.addItem(p['product_name'], p['product_id'])

    # Список клиентов из БД
    def load_users(self):
        users = db.fetch_all("SELECT user_id, full_name, login FROM users WHERE role_id = 3")
        for u in users:
            self.user_combo.addItem(f"{u['full_name']} ({u['login']})", u['user_id'])

    # ЗСтатусы заказов из БД
    def load_statuses(self):
        statuses = db.fetch_all("SELECT status_id, status_name FROM order_status")
        for s in statuses:
            self.status_combo.addItem(s['status_name'], s['status_id'])

    # Сохранение нового заказа
    def save_order(self):
        query = """
            INSERT INTO orders (product_id, user_id, quantity, order_date, delivery_date, status_id)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        db.execute(query, (
            self.product_combo.currentData(),
            self.user_combo.currentData(),
            self.quantity_spin.value(),
            date.today(),
            self.delivery_date.date().toPyDate(),
            self.status_combo.currentData()
        ))

        QMessageBox.information(self, "Успех", "Заказ добавлен")
        self.refresh_callback()
        self.close()
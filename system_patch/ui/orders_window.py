from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QHeaderView, QMessageBox, QComboBox)
from PyQt6.QtCore import pyqtSignal, Qt
from database import db


class OrdersWindow(QWidget):
    refresh_signal = pyqtSignal()

    def __init__(self, user, client_mode=False):
        super().__init__()
        self.user = user
        self.client_mode = client_mode

        if client_mode:
            self.setWindowTitle(f"Мои заказы - {user['full_name']}")
        else:
            self.setWindowTitle(f"Управление заказами - {user['full_name']} ({user['role']})")

        self.resize(700, 500)

        layout = QVBoxLayout()

        # Верхняя панель с кнопками
        btn_layout = QHBoxLayout()
        refresh_btn = QPushButton("Обновить")
        refresh_btn.clicked.connect(self.load_orders)
        btn_layout.addWidget(refresh_btn)

        # Фильтр по статусу
        if not client_mode and user['role'] in ['Admin', 'Manager']:
            btn_layout.addWidget(QLabel("Статус:"))
            self.status_filter = QComboBox()
            self.status_filter.addItem("Все")
            self.load_statuses()
            self.status_filter.currentTextChanged.connect(self.load_orders)
            btn_layout.addWidget(self.status_filter)

        btn_layout.addStretch()

        # Кнопка добавления заказа
        if not client_mode and user['role'] == 'Admin':
            add_btn = QPushButton("Добавить заказ")
            add_btn.clicked.connect(self.add_order)
            btn_layout.addWidget(add_btn)

        layout.addLayout(btn_layout)

        # Таблица заказов
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(
            ["ID", "Товар", "Кол-во", "Дата заказа", "Дата выдачи", "Статус", "Действия"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)

        self.setLayout(layout)
        self.load_orders()

    # Загрузка статусов заказов из БД
    def load_statuses(self):
        statuses = db.fetch_all("SELECT status_id, status_name FROM order_status")
        for s in statuses:
            self.status_filter.addItem(s['status_name'], s['status_id'])

    # Загрузка заказов
    def load_orders(self):
        self.table.setRowCount(0)

        query = """
            SELECT 
                o.order_id,
                p.product_name,
                o.quantity,
                o.order_date,
                o.delivery_date,
                s.status_name,
                o.status_id
            FROM orders o
            JOIN products p ON o.product_id = p.product_id
            JOIN order_status s ON o.status_id = s.status_id
        """
        params = []

        # Фильтр для клиента: только его заказы
        if self.client_mode:
            query += " WHERE o.user_id = %s"
            params.append(self.user['id'])
        # Фильтр по статусу
        elif hasattr(self, 'status_filter') and self.status_filter.currentText() != "Все":
            query += " WHERE s.status_name = %s"
            params.append(self.status_filter.currentText())

        query += " ORDER BY o.order_date DESC"

        orders = db.fetch_all(query, tuple(params))

        self.table.setRowCount(len(orders))

        for row, order in enumerate(orders):
            self.table.setItem(row, 0, QTableWidgetItem(str(order['order_id'])))
            self.table.setItem(row, 1, QTableWidgetItem(order['product_name']))
            self.table.setItem(row, 2, QTableWidgetItem(str(order['quantity'])))
            self.table.setItem(row, 3, QTableWidgetItem(str(order['order_date'])))
            self.table.setItem(row, 4, QTableWidgetItem(
                str(order['delivery_date']) if order['delivery_date'] else "Не указана"))
            self.table.setItem(row, 5, QTableWidgetItem(order['status_name']))

            btn_widget = QWidget()
            btn_layout = QHBoxLayout(btn_widget)
            btn_layout.setContentsMargins(2, 2, 2, 2)

            # Выбор статуса
            if not self.client_mode and self.user['role'] in ['Admin', 'Manager']:
                status_combo = QComboBox()
                statuses = db.fetch_all("SELECT status_id, status_name FROM order_status")
                current_idx = 0
                for i, s in enumerate(statuses):
                    status_combo.addItem(s['status_name'], s['status_id'])
                    if s['status_name'] == order['status_name']:
                        current_idx = i
                status_combo.setCurrentIndex(current_idx)
                status_combo.currentIndexChanged.connect(
                    lambda idx, oid=order['order_id']: self.change_status(oid, status_combo.currentData()))
                btn_layout.addWidget(status_combo)

            # Кнопка удаления
            if not self.client_mode and self.user['role'] == 'Admin':
                del_btn = QPushButton("Удалить")
                del_btn.setStyleSheet("background-color: #f44336; color: white;")
                del_btn.clicked.connect(lambda checked, oid=order['order_id']: self.delete_order(oid))
                btn_layout.addWidget(del_btn)

            self.table.setCellWidget(row, 6, btn_widget)

    # Изменение статуса заказа
    def change_status(self, order_id, status_id):
        db.execute("UPDATE orders SET status_id = %s WHERE order_id = %s", (status_id, order_id))
        self.load_orders()
        self.refresh_signal.emit()

    # Удаление заказа
    def delete_order(self, order_id):
        reply = QMessageBox.question(self, "Подтверждение", "Удалить заказ?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            db.execute("DELETE FROM orders WHERE order_id = %s", (order_id,))
            self.load_orders()
            self.refresh_signal.emit()

    # Открытие окна добавления заказа
    def add_order(self):
        from ui.order_edit_window import OrderEditWindow
        self.edit_window = OrderEditWindow(None, self.load_orders)
        self.edit_window.show()
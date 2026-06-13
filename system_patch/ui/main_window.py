from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QScrollArea,
                             QLineEdit, QHBoxLayout, QLabel, QPushButton,
                             QMessageBox, QComboBox)
from PyQt6.QtCore import Qt
from database import db
from ui.product_card import ProductCard


class MainWindow(QMainWindow):
    def __init__(self, user_data):
        super().__init__()
        self.user = user_data
        self.setWindowTitle(f"Магазин обуви - {self.user['full_name']} ({self.user['role']})")
        self.resize(550, 700)

        container = QWidget()
        self.main_layout = QVBoxLayout(container)

        # Верхняя панель с именем пользователя и кнопкой выхода
        top_panel = QHBoxLayout()
        top_panel.addWidget(QLabel(f"{self.user['full_name']} ({self.user['role']})"))
        top_panel.addStretch()

        self.logout_btn = QPushButton("Выйти")
        self.logout_btn.setStyleSheet("background-color: #f44336; color: white; padding: 5px 15px;")
        self.logout_btn.clicked.connect(self.logout)
        top_panel.addWidget(self.logout_btn)

        self.main_layout.addLayout(top_panel)

        # Панель поиска, сортировки и фильтрации
        if self.user['role'] in ['Admin', 'Manager']:
            # Строка поиска
            search_layout = QHBoxLayout()
            search_layout.addWidget(QLabel("Поиск:"))
            self.search_input = QLineEdit()
            self.search_input.setPlaceholderText("Поиск по названию...")
            self.search_input.textChanged.connect(self.load_products)
            search_layout.addWidget(self.search_input)
            self.main_layout.addLayout(search_layout)

            # Блок сортировки и фильтрации
            filter_layout = QHBoxLayout()

            filter_layout.addWidget(QLabel("Сортировка:"))
            self.sort_combo = QComboBox()
            self.sort_combo.addItems(
                ["По умолчанию", "По остатку (возр.)", "По остатку (убыв.)", "По цене (возр.)", "По цене (убыв.)"])
            self.sort_combo.currentTextChanged.connect(self.load_products)
            filter_layout.addWidget(self.sort_combo)

            filter_layout.addSpacing(20)

            filter_layout.addWidget(QLabel("Бренд:"))
            self.brand_filter = QComboBox()
            self.load_brands()
            self.brand_filter.currentTextChanged.connect(self.load_products)
            filter_layout.addWidget(self.brand_filter)

            filter_layout.addStretch()
            self.main_layout.addLayout(filter_layout)

        # Сообщение для гостя
        if self.user['role'] == 'Guest':
            guest_label = QLabel("Доступен только просмотр товаров")
            guest_label.setStyleSheet("color: gray; font-style: italic; padding: 5px;")
            self.main_layout.addWidget(guest_label)

        # Кнопка добавления товара
        if self.user['role'] == 'Admin':
            self.add_btn = QPushButton("Добавить товар")
            self.add_btn.setStyleSheet("background-color: #4CAF50; color: white; padding: 8px; margin: 5px;")
            self.add_btn.clicked.connect(self.open_add_product)
            self.main_layout.addWidget(self.add_btn)

        # Кнопка управления заказами
        if self.user['role'] in ['Admin', 'Manager']:
            self.orders_btn = QPushButton("Управление заказами")
            self.orders_btn.setStyleSheet("background-color: #FF9800; color: white; padding: 8px; margin: 5px;")
            self.orders_btn.clicked.connect(self.open_orders_window)
            self.main_layout.addWidget(self.orders_btn)

        # Область прокрутки для списка товаров
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll_content = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_content)
        self.scroll_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.scroll.setWidget(self.scroll_content)
        self.main_layout.addWidget(self.scroll)

        self.setCentralWidget(container)
        self.load_products()

    # Загрузка списка брендов для фильтрации
    def load_brands(self):
        brands = db.fetch_all("SELECT manufacture_id, manufacture_name FROM manufacturers ORDER BY manufacture_name")
        self.brand_filter.addItem("Все бренды")
        for b in brands:
            self.brand_filter.addItem(b['manufacture_name'], b['manufacture_id'])

    # Основной метод загрузки товаров с фильтрацией и сортировкой
    def load_products(self):
        # Очистка старых карточек
        for i in reversed(range(self.scroll_layout.count())):
            widget = self.scroll_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        query = """
            SELECT 
                p.product_id as id,
                p.product_name as model_name,
                m.manufacture_name as brand_name,
                c.category_name,
                p.price,
                p.quantity as stock_quantity,
                p.discount,
                p.image_path,
                p.description
            FROM products p
            JOIN manufacturers m ON p.manufacturer_id = m.manufacture_id
            JOIN categories c ON p.category_id = c.category_id
            WHERE 1=1
        """
        params = []

        # Поиск
        if self.user['role'] in ['Admin', 'Manager'] and hasattr(self, 'search_input'):
            search_text = self.search_input.text().strip()
            if search_text:
                query += " AND p.product_name LIKE %s"
                params.append(f"%{search_text}%")

        # Фильтр по бренду
        if self.user['role'] in ['Admin', 'Manager'] and hasattr(self, 'brand_filter'):
            brand = self.brand_filter.currentText()
            if brand != "Все бренды":
                query += " AND m.manufacture_name = %s"
                params.append(brand)

        # Сортировка
        if self.user['role'] in ['Admin', 'Manager'] and hasattr(self, 'sort_combo'):
            sort_option = self.sort_combo.currentText()
            if sort_option == "По остатку (возр.)":
                query += " ORDER BY p.quantity ASC"
            elif sort_option == "По остатку (убыв.)":
                query += " ORDER BY p.quantity DESC"
            elif sort_option == "По цене (возр.)":
                query += " ORDER BY p.price ASC"
            elif sort_option == "По цене (убыв.)":
                query += " ORDER BY p.price DESC"
            else:
                query += " ORDER BY p.product_id ASC"
        else:
            query += " ORDER BY p.product_id ASC"

        products = db.fetch_all(query, tuple(params))

        # Отображение карточек товаров
        if products:
            for p in products:
                card = ProductCard(p, self.user['role'])
                # Подключение сигналов для администратора
                if self.user['role'] == 'Admin':
                    card.edit_clicked.connect(self.open_edit_product)
                    card.delete_clicked.connect(self.delete_product)
                self.scroll_layout.addWidget(card)
        else:
            self.scroll_layout.addWidget(QLabel("Товары не найдены"))

    # Открытие окна добавления товара
    def open_add_product(self):
        from ui.product_edit_window import ProductEditWindow
        self.edit_window = ProductEditWindow(None, self.load_products)
        self.edit_window.show()

    # Открытие окна редактирования товара
    def open_edit_product(self, product_id):
        from ui.product_edit_window import ProductEditWindow
        self.edit_window = ProductEditWindow(product_id, self.load_products)
        self.edit_window.show()

    # Удаление товара с проверкой наличия в заказах
    def delete_product(self, product_id):
        check = db.fetch_one("SELECT order_id FROM orders WHERE product_id = %s LIMIT 1", (product_id,))
        if check:
            QMessageBox.warning(self, "Ошибка", "Нельзя удалить товар, который есть в заказах!")
            return

        reply = QMessageBox.question(self, "Подтверждение", "Удалить товар?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            db.execute("DELETE FROM products WHERE product_id = %s", (product_id,))
            QMessageBox.information(self, "Успех", "Товар удален")
            self.load_products()

    # Открытие окна управления заказами
    def open_orders_window(self):
        from ui.orders_window import OrdersWindow
        self.orders_win = OrdersWindow(self.user)
        self.orders_win.refresh_signal.connect(self.load_products)
        self.orders_win.show()

    # Выход из учетной записи
    def logout(self):
        reply = QMessageBox.question(self, "Выход", "Вы уверены?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.close()
            from ui.auth_window import AuthWindow
            self.auth_win = AuthWindow()
            self.auth_win.show()
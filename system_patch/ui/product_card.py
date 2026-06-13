import os
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap


class ProductCard(QFrame):
    # Сигналы для передачи событий в главное окно
    edit_clicked = pyqtSignal(int)
    delete_clicked = pyqtSignal(int)

    def __init__(self, product, user_role):
        super().__init__()
        self.product = product
        self.user_role = user_role
        self.product_id = product['id']

        discount = product.get('discount', 0)
        stock = product.get('stock_quantity', 0)

        # Подсветка карточки
        if discount > 15:
            bg_color = "#2E8B57"
            text_color = "#FFFFFF"
        elif stock == 0:
            bg_color = "#ADD8E6"
            text_color = "#333333"
        else:
            bg_color = "#FFFFFF"
            text_color = "#333333"

        self.setStyleSheet(f"""
            QFrame {{
                border: 1px solid #ccc;
                border-radius: 8px;
                padding: 8px;
                margin: 5px;
                background-color: {bg_color};
            }}
        """)

        layout = QHBoxLayout()

        # Блок с изображением товара
        image_label = QLabel()
        image_label.setFixedSize(80, 80)
        image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        image_path = product.get('image_path')
        if image_path and os.path.exists(f"products_foto/{image_path}"):
            pixmap = QPixmap(f"products_foto/{image_path}")
            image_label.setPixmap(pixmap.scaled(80, 80, Qt.AspectRatioMode.KeepAspectRatio))
        else:
            image_label.setText("Нет фото")
            image_label.setStyleSheet("background-color: #eee; border: 1px solid #ccc;")

        layout.addWidget(image_label)

        # Блок с информацией о товаре
        info = QVBoxLayout()

        name = QLabel(product['model_name'])
        name.setStyleSheet(f"font-weight: bold; font-size: 13px; color: {text_color};")
        info.addWidget(name)

        details = QLabel(f"{product['brand_name']} | {product['category_name']}")
        details.setStyleSheet(f"color: {text_color}; font-size: 11px;")
        info.addWidget(details)

        # Отображение цены со скидкой
        price_layout = QHBoxLayout()
        original_price = float(product['price'])

        if discount > 0:
            new_price = original_price * (100 - discount) / 100
            old = QLabel(f"{original_price:,.0f} руб.")
            old.setStyleSheet("text-decoration: line-through; color: #d32f2f; font-size: 11px;")
            new = QLabel(f"{new_price:,.0f} руб.")
            new.setStyleSheet("color: #d32f2f; font-weight: bold; font-size: 14px;")
            price_layout.addWidget(old)
            price_layout.addWidget(new)
        else:
            price = QLabel(f"{original_price:,.0f} руб.")
            price.setStyleSheet("color: #d32f2f; font-weight: bold; font-size: 14px;")
            price_layout.addWidget(price)

        price_layout.addStretch()

        stock_label = QLabel(f"В наличии: {product['stock_quantity']} шт.")
        stock_label.setStyleSheet(f"color: {text_color}; font-size: 11px;")
        price_layout.addWidget(stock_label)

        info.addLayout(price_layout)
        layout.addLayout(info, 1)

        # Кнопки управления
        if user_role == 'Admin':
            btn_layout = QVBoxLayout()
            btn_layout.setSpacing(5)

            edit_btn = QPushButton("Ред.")
            edit_btn.setFixedSize(50, 30)
            edit_btn.setStyleSheet("background-color: #FF9800; color: white;")
            edit_btn.clicked.connect(lambda: self.edit_clicked.emit(self.product_id))

            delete_btn = QPushButton("Удал.")
            delete_btn.setFixedSize(50, 30)
            delete_btn.setStyleSheet("background-color: #f44336; color: white;")
            delete_btn.clicked.connect(lambda: self.delete_clicked.emit(self.product_id))

            btn_layout.addWidget(edit_btn)
            btn_layout.addWidget(delete_btn)
            layout.addLayout(btn_layout)

        self.setLayout(layout)
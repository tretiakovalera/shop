import os
import shutil
from datetime import datetime
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
                             QPushButton, QLabel, QComboBox, QSpinBox,
                             QFileDialog, QMessageBox, QTextEdit, QScrollArea)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from database import db


class ProductEditWindow(QWidget):
    def __init__(self, product_id, refresh_callback):
        super().__init__()
        self.product_id = product_id
        self.refresh_callback = refresh_callback
        self.new_image_file = None
        self.existing_image = None

        is_edit = product_id is not None
        self.setWindowTitle("Редактирование товара" if is_edit else "Добавление товара")
        self.setFixedSize(450, 650)

        main_layout = QVBoxLayout()

        # Прокрутка для формы
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setSpacing(12)
        layout.setContentsMargins(15, 15, 15, 15)

        # Блок выбора фото товара
        photo_label = QLabel("Фото товара:")
        photo_label.setStyleSheet("font-weight: bold; margin-top: 5px;")
        layout.addWidget(photo_label)

        photo_layout = QHBoxLayout()

        self.image_label = QLabel()
        self.image_label.setFixedSize(150, 150)
        self.image_label.setStyleSheet("""
            border: 2px dashed #ccc;
            background-color: #f8f9fa;
            border-radius: 8px;
        """)
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setText("Нет фото\n\nНажмите для выбора")
        self.image_label.mousePressEvent = self.select_image
        photo_layout.addWidget(self.image_label)

        self.select_photo_btn = QPushButton("Выбрать фото...")
        self.select_photo_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                padding: 5px 10px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #0b7dda;
            }
        """)
        self.select_photo_btn.clicked.connect(self.select_image)
        photo_layout.addWidget(self.select_photo_btn)
        photo_layout.addStretch()

        layout.addLayout(photo_layout)

        # Название товара
        layout.addWidget(QLabel("Название товара:"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Введите название товара...")
        self.name_input.setMinimumHeight(30)
        layout.addWidget(self.name_input)

        # Категория, производитель и поставщик
        two_cols = QHBoxLayout()

        left_col = QVBoxLayout()
        left_col.addWidget(QLabel("Категория:"))
        self.category_combo = QComboBox()
        self.load_categories()
        left_col.addWidget(self.category_combo)

        left_col.addWidget(QLabel("Производитель:"))
        self.manufacturer_combo = QComboBox()
        self.load_manufacturers()
        left_col.addWidget(self.manufacturer_combo)

        right_col = QVBoxLayout()
        right_col.addWidget(QLabel("Поставщик:"))
        self.supplier_combo = QComboBox()
        self.load_suppliers()
        right_col.addWidget(self.supplier_combo)

        two_cols.addLayout(left_col)
        two_cols.addLayout(right_col)
        layout.addLayout(two_cols)

        # Цена и скидка
        price_layout = QHBoxLayout()
        price_layout.addWidget(QLabel("Цена (₽):"))
        self.price_input = QSpinBox()
        self.price_input.setRange(0, 1000000)
        self.price_input.setSingleStep(100)
        self.price_input.setSuffix(" ₽")
        price_layout.addWidget(self.price_input)

        price_layout.addSpacing(20)
        price_layout.addWidget(QLabel("Скидка (%):"))
        self.discount_input = QSpinBox()
        self.discount_input.setRange(0, 100)
        self.discount_input.setSuffix(" %")
        price_layout.addWidget(self.discount_input)
        price_layout.addStretch()
        layout.addLayout(price_layout)

        # Количество на складе
        layout.addWidget(QLabel("Количество на складе:"))
        self.quantity_input = QSpinBox()
        self.quantity_input.setRange(0, 10000)
        self.quantity_input.setSuffix(" шт.")
        layout.addWidget(self.quantity_input)

        # Описание товара
        layout.addWidget(QLabel("Описание:"))
        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(100)
        self.desc_input.setPlaceholderText("Введите описание товара...")
        layout.addWidget(self.desc_input)

        # Кнопки сохранения и отмены
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        self.save_btn = QPushButton("Сохранить")
        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.save_btn.clicked.connect(self.save_product)

        self.cancel_btn = QPushButton("Отмена")
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #d32f2f;
            }
        """)
        self.cancel_btn.clicked.connect(self.close)

        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)

        scroll.setWidget(container)
        main_layout.addWidget(scroll)
        self.setLayout(main_layout)

        # Если редактирование - загружаем данные товара
        if self.product_id:
            self.load_product_data()

    # Загрузка категорий из БД
    def load_categories(self):
        cats = db.fetch_all("SELECT category_id, category_name FROM categories")
        for c in cats:
            self.category_combo.addItem(c['category_name'], c['category_id'])

    # Загрузка производителей из БД
    def load_manufacturers(self):
        mans = db.fetch_all("SELECT manufacture_id, manufacture_name FROM manufacturers")
        for m in mans:
            self.manufacturer_combo.addItem(m['manufacture_name'], m['manufacture_id'])

    # Загрузка поставщиков из БД
    def load_suppliers(self):
        supps = db.fetch_all("SELECT supplier_id, supplier_name FROM suppliers")
        for s in supps:
            self.supplier_combo.addItem(s['supplier_name'], s['supplier_id'])

    # Загрузка данных товара при редактировании
    def load_product_data(self):
        product = db.fetch_one("SELECT * FROM products WHERE product_id = %s", (self.product_id,))
        if product:
            self.name_input.setText(product['product_name'])
            self.price_input.setValue(product['price'])
            self.discount_input.setValue(product['discount'])
            self.quantity_input.setValue(product['quantity'])
            self.desc_input.setText(product['description'] or "")
            self.existing_image = product.get('image_path')

            # Установка выбранной категории
            for i in range(self.category_combo.count()):
                if self.category_combo.itemData(i) == product['category_id']:
                    self.category_combo.setCurrentIndex(i)
                    break

            # Установка выбранного производителя
            for i in range(self.manufacturer_combo.count()):
                if self.manufacturer_combo.itemData(i) == product['manufacturer_id']:
                    self.manufacturer_combo.setCurrentIndex(i)
                    break

            # Установка выбранного поставщика
            for i in range(self.supplier_combo.count()):
                if self.supplier_combo.itemData(i) == product['supplier_id']:
                    self.supplier_combo.setCurrentIndex(i)
                    break

            # Загрузка фото товара
            if self.existing_image:
                img_path = os.path.join("products_foto", self.existing_image)
                if os.path.exists(img_path):
                    pixmap = QPixmap(img_path)
                    if not pixmap.isNull():
                        scaled = pixmap.scaled(150, 150, Qt.AspectRatioMode.KeepAspectRatio,
                                               Qt.TransformationMode.SmoothTransformation)
                        self.image_label.setPixmap(scaled)
                        self.image_label.setText("")
                    else:
                        self.image_label.setText("Ошибка фото")
                else:
                    self.image_label.setText("Файл не найден")
            else:
                self.image_label.setText("Нет фото\n\nНажмите для выбора")

    # Выбор изображения
    def select_image(self, event):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите фото товара",
            "",
            "Изображения (*.png *.jpg *.jpeg *.bmp);;Все файлы (*.*)"
        )
        if file_path:
            self.new_image_file = file_path
            pixmap = QPixmap(file_path)
            if not pixmap.isNull():
                scaled = pixmap.scaled(150, 150, Qt.AspectRatioMode.KeepAspectRatio,
                                       Qt.TransformationMode.SmoothTransformation)
                self.image_label.setPixmap(scaled)
                self.image_label.setText("")
            else:
                self.image_label.setText("Не удалось загрузить")
                self.new_image_file = None

    # Сохранение товара в БД
    def save_product(self):
        # Проверка обязательных полей
        if not self.name_input.text().strip():
            QMessageBox.warning(self, "Ошибка", "Введите название товара!")
            self.name_input.setFocus()
            return

        if self.price_input.value() <= 0:
            QMessageBox.warning(self, "Ошибка", "Цена должна быть больше 0!")
            self.price_input.setFocus()
            return

        # Сохранение фото в папку products_foto
        saved_image_name = self.existing_image
        if self.new_image_file:
            os.makedirs("products_foto", exist_ok=True)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            ext = os.path.splitext(self.new_image_file)[1]
            new_filename = f"product_{timestamp}{ext}"
            dest_path = os.path.join("products_foto", new_filename)

            try:
                shutil.copy2(self.new_image_file, dest_path)
                saved_image_name = new_filename
            except Exception as e:
                QMessageBox.warning(self, "Ошибка", f"Не удалось сохранить фото: {e}")

        # Обновление существующего товара
        if self.product_id:
            query = """
                UPDATE products SET 
                    product_name = %s,
                    category_id = %s,
                    manufacturer_id = %s,
                    supplier_id = %s,
                    price = %s,
                    discount = %s,
                    quantity = %s,
                    description = %s,
                    image_path = %s
                WHERE product_id = %s
            """
            success = db.execute(query, (
                self.name_input.text().strip(),
                self.category_combo.currentData(),
                self.manufacturer_combo.currentData(),
                self.supplier_combo.currentData(),
                self.price_input.value(),
                self.discount_input.value(),
                self.quantity_input.value(),
                self.desc_input.toPlainText().strip(),
                saved_image_name,
                self.product_id
            ))
        # Добавление товара
        else:
            query = """
                INSERT INTO products 
                (product_name, category_id, manufacturer_id, supplier_id, 
                 price, discount, quantity, description, image_path, article, unit_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 1)
            """
            article = f"ART_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

            success = db.execute(query, (
                self.name_input.text().strip(),
                self.category_combo.currentData(),
                self.manufacturer_combo.currentData(),
                self.supplier_combo.currentData(),
                self.price_input.value(),
                self.discount_input.value(),
                self.quantity_input.value(),
                self.desc_input.toPlainText().strip(),
                saved_image_name,
                article
            ))

        if success:
            QMessageBox.information(self, "Успех", "Товар успешно сохранен!")
            self.refresh_callback()
            self.close()
        else:
            QMessageBox.critical(self, "Ошибка", "Не удалось сохранить товар. Проверьте подключение к БД.")
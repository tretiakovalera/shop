import pymysql
import pymysql.cursors


class Database:
    def __init__(self):
        self.config = {
            'host': 'localhost',
            'user': 'root',
            'password': '',
            'database': 'demka',
            'cursorclass': pymysql.cursors.DictCursor
        }

    # Получение всех записей из БД
    def fetch_all(self, query, params=None):
        connection = pymysql.connect(**self.config)
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, params or ())
                return cursor.fetchall()
        finally:
            connection.close()

    # Получение одной записи из БД
    def fetch_one(self, query, params=None):
        connection = pymysql.connect(**self.config)
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, params or ())
                return cursor.fetchone()
        finally:
            connection.close()

    # Выполнение запросов INSERT, UPDATE, DELETE
    def execute(self, query, params=None):
        connection = pymysql.connect(**self.config)
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, params or ())
                connection.commit()
                return True
        except Exception as e:
            print(f"Ошибка: {e}")
            connection.rollback()
            return False
        finally:
            connection.close()


db = Database()
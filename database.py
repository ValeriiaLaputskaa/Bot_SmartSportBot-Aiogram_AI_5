import sqlite3
import logging
from cryptography.fernet import Fernet
from config import ENCRYPTION_KEY

# Ініціалізація шифрувальника
cipher = Fernet(ENCRYPTION_KEY)


def encrypt_data(data: str) -> bytes:
    """Шифрує рядок"""
    return cipher.encrypt(data.encode())


def decrypt_data(data: bytes) -> str:
    """Розшифровує байти назад у рядок"""
    return cipher.decrypt(data).decode()


def init_db():
    with sqlite3.connect("sport_shop.db") as conn:
        cursor = conn.cursor()
        cursor.execute("""
                       CREATE TABLE IF NOT EXISTS users
                       (
                           id
                           INTEGER
                           PRIMARY
                           KEY,
                           telegram_id
                           INTEGER
                           UNIQUE,
                           full_name
                           BLOB, -- Змінили тип на BLOB для зашифрованих байтів
                           balance
                           REAL
                           DEFAULT
                           0.0,
                           join_date
                           TIMESTAMP
                           DEFAULT
                           CURRENT_TIMESTAMP
                       )
                       """)
        conn.commit()


def db_register_user(telegram_id, full_name):
    try:
        # шифрування ім'я перед записом
        encrypted_name = encrypt_data(full_name)

        with sqlite3.connect("sport_shop.db") as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT OR IGNORE INTO users (telegram_id, full_name, balance) VALUES (?, ?, 0.0)",
                           (telegram_id, encrypted_name))
            conn.commit()
            return cursor.rowcount > 0
    except Exception as e:
        logging.error(f"Помилка БД: {e}")
        return False


def db_get_balance(telegram_id):
    with sqlite3.connect("sport_shop.db") as conn:
        cursor = conn.cursor()
        # Авторизація: шукаємо дані тільки конкретного telegram_id
        cursor.execute("SELECT balance FROM users WHERE telegram_id = ?", (telegram_id,))
        result = cursor.fetchone()
        return result[0] if result else 0.0


def db_topup_balance(telegram_id, amount):
    with sqlite3.connect("sport_shop.db") as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET balance = balance + ? WHERE telegram_id = ?", (amount, telegram_id))
        conn.commit()


# для отримання розшифровки імені
def db_get_user_info(telegram_id):
    with sqlite3.connect("sport_shop.db") as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT full_name, balance FROM users WHERE telegram_id = ?", (telegram_id,))
        result = cursor.fetchone()
        if result:
            encrypted_name = result[0]
            balance = result[1]
            try:
                # розшифровка при читанні
                real_name = decrypt_data(encrypted_name)
                return real_name, balance
            except:
                return "Помилка розшифрування", balance
        return None
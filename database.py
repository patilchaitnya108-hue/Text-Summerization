import mysql.connector
from mysql.connector import Error

from config import DB_CONFIG


def get_connection():
    try:
        connection = mysql.connector.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            database=DB_CONFIG["database"],
            autocommit=DB_CONFIG.get("autocommit", True),
        )
        return connection
    except Error as exc:
        print(f"MySQL connection error: {exc}")
        return None


def initialize_database():
    try:
        connection = mysql.connector.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            autocommit=True,
        )
        if connection is None:
            return False

        cursor = connection.cursor()
        cursor.execute("CREATE DATABASE IF NOT EXISTS text_summarizer_db")
        cursor.execute(f"USE {DB_CONFIG['database']}")
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS summaries (
                id INT AUTO_INCREMENT PRIMARY KEY,
                title VARCHAR(255) NOT NULL,
                source_text LONGTEXT NOT NULL,
                summary_text LONGTEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.close()
        return True
    except Error as exc:
        print(f"Database initialization failed: {exc}")
        return False


def save_summary(title, source_text, summary_text):
    connection = get_connection()
    if connection is None:
        return False

    try:
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO summaries (title, source_text, summary_text) VALUES (%s, %s, %s)",
            (title, source_text, summary_text),
        )
        connection.commit()
        return True
    except Error as exc:
        print(f"Error saving summary: {exc}")
        return False
    finally:
        connection.close()

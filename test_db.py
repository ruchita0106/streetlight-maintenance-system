import mysql.connector

from backend.db import get_connection


def test_connection():
    connection = None
    try:
        connection = get_connection()
        if connection.is_connected():
            print("MySQL Connected Successfully!")
    except mysql.connector.Error as error:
        print("Database connection error:", error)
    finally:
        if connection is not None and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    test_connection()

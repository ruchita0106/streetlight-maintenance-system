import os

import mysql.connector

# ---------------------------------------------------------------
# EDIT THE PASSWORD BELOW (or set the DB_PASSWORD environment variable).
# Never publish your real password in a public GitHub repository.
# ---------------------------------------------------------------
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "Root")
DB_NAME = os.getenv("DB_NAME", "streetlight_db")


def get_connection():
    connection = mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
    )
    return connection

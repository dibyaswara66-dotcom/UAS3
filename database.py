import mysql.connector
from mysql.connector import Error

def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            port=3306,
            user="root",
            password="",
            database="db_pemesan_tiket_pesawat"
        )
        return connection
    except Error as e:
        print(f"--- ERROR KONEKSI MYSQL: {e} ---")
        return None
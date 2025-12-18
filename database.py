import mysql.connector


class Database:
    print("Database connection established")
    print("=== MEARL CHENE NG LIN ===")
    print("IT5 - 2780")

    @staticmethod
    def connect():
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="meditrack"
        )
        return conn

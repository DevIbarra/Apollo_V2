import os
import psycopg2
from dotenv import load_dotenv


class DataBase:
    def __init__(self):
        load_dotenv()

        self.connection = psycopg2.connect(
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME")
        )
    
    def connect(self):
        try:
            self.connection = psycopg2.connect(
                host=os.getenv("DB_HOST"),
                port=os.getenv("DB_PORT"),
                user=os.getenv("DB_USER"),
                password=os.getenv("DB_PASSWORD"),
                database=os.getenv("DB_NAME")
            )

            self.cursor = self.connection.cursor()
            print("Database conectado com sucesso.")
            

        except Exception as e:
            print(f"Error ao conectar no banco de dados: {e}")
                   
    def close(self):
        if self.cursor:
            self.cursor.close()

        if self.connection:
            self.connection.close()

        print("Database connection closed.")

db = DataBase()

if __name__ == "__main__":
    db.connect()
    # Perform database operations here
    db.close()
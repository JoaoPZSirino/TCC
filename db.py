import mysql.connector
from mysql.connector import Error
import mariadb

def get_connection():
    try:
        conn = mariadb.connect(
            user="dbeaver",          # seu usuário MariaDB
            password="123", # sua senha
            host="localhost",
            port=3306,
            database="openalex"
        )
        return conn
    except mariadb.Error as e:
        print(f"Erro ao conectar ao MariaDB: {e}")
        return None

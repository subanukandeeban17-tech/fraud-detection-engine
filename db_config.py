#connects python with db
import mysql.connector

def get_db_connection():#create function named get_db_connect
    return mysql.connector.connect( # create and returns db connections
        host="localhost",
        user="root",
        password="Suunu@18",
        database="fraud_db"
    )
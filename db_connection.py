
import mysql.connector

def get_connection():

    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="root",
            database="travel_expense_manager",
            port=3306
        )

        if conn.is_connected():
            print("MySQL Connected Successfully!")

        return conn

    except mysql.connector.Error as e:
        print("Database Connection Error:", e)
        return None


if __name__ == "__main__":

    connection = get_connection()

    if connection:
        cursor = connection.cursor()

        cursor.execute("SELECT DATABASE()")

        result = cursor.fetchone()

        print("Connected Database:", result[0])

        cursor.close()
        connection.close()

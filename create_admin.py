
from getpass import getpass
from db import get_db_connection
from werkzeug.security import generate_password_hash

connection = None
cursor = None

try:
    username = input("Enter admin username: ").strip()
    password = getpass("Enter admin password: ")
    confirm_password = getpass("Confirm admin password: ")

    if not username or not password:
        print("Username and password cannot be empty.")

    elif password != confirm_password:
        print("Passwords do not match.")

    else:
        password_hash = generate_password_hash(password)

        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
        INSERT INTO admins (username, password_hash)
        VALUES (%s, %s)
        """

        cursor.execute(query, (username, password_hash))
        connection.commit()

        print("Admin account created successfully!")

except Exception as e:
    if connection:
        connection.rollback()
    print("Error:", e)

finally:
    if cursor:
        cursor.close()
    if connection and connection.is_connected():
        connection.close()

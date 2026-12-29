
from database import get_connection
from werkzeug.security import generate_password_hash
from getpass import getpass

print("===== Create Admin Account =====")

username = input("Enter admin username: ")
password = input("Enter admin password: ")

connection = get_connection()

if connection is None:
    print("Database connection failed.")
else:
    cursor = connection.cursor()

    try:
        hashed_password = generate_password_hash(password)

        cursor.execute(
            """
            INSERT INTO admins (username, password)
            VALUES (%s, %s)
            """,
            (username, hashed_password)
        )

        connection.commit()

        print("Admin account created successfully!")

    except Exception as error:
        connection.rollback()
        print("Error:", error)

    finally:
        cursor.close()
        connection.close()


import psycopg2


def connect_to_database():
    try:
        connection = psycopg2.connect(
            host="localhost",
            database="Student_learning_portal",
            user="postgres",
            password="Kalamata23",
            port="5432"
        )

        print("Successfully connected to PostgreSQL!")
        return connection

    except psycopg2.Error as error:
        print("Database connection failed:", error)
        return None


def get_all_courses():
    connection = connect_to_database()

    if connection is None:
        return

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT course_code, course_name
            FROM courses
            ORDER BY course_code;
        """)

        courses = cursor.fetchall()

        print("\nCOURSES IN STUDENT LEARNING PORTAL")

        for course in courses:
            print(f"{course[0]} - {course[1]}")

        cursor.close()

    except psycopg2.Error as error:
        print("Error retrieving courses:", error)

    finally:
        connection.close()


if __name__ == "__main__":
    get_all_courses()

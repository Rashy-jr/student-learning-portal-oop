
# services/dashboard_service.py

from database import connect_to_database


def get_student_statistics(user_id):

    connection = connect_to_database()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT student_id
            FROM students
            WHERE user_id = %s;
        """, (user_id,))

        student = cursor.fetchone()

        if student is None:
            return None

        student_id = student[0]

        cursor.execute("""
                       SELECT COUNT(*)
                       FROM enrollments
                       WHERE student_id = %s;
                       """, (student_id,))

        enrolled_courses = cursor.fetchone()[0]

        cursor.execute("""
                       SELECT COUNT(DISTINCT a.assignment_id)
                       FROM assignments a
                                JOIN enrollments e
                                     ON e.course_id = a.course_id
                       WHERE e.student_id = %s
                         AND e.status = 'Enrolled'
                         AND a.status = 'Published';
                       """, (student_id,))

        assignments = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM submissions
            WHERE student_id = %s;
        """, (student_id,))

        submissions = cursor.fetchone()[0]

        cursor.execute("""
            SELECT ROUND(AVG(r.marks_obtained), 2)
            FROM results r
            JOIN submissions s
                ON s.submission_id = r.submission_id
            WHERE s.student_id = %s;
        """, (student_id,))

        average_score = cursor.fetchone()[0]

        return {
            "enrolled_courses": enrolled_courses,
            "assignments": assignments,
            "submissions": submissions,
            "average_score": (
                float(average_score)
                if average_score is not None
                else None
            )
        }

    except Exception as error:
        print("Student statistics error:", error)
        return None

    finally:
        connection.close()


def get_lecturer_statistics(user_id):

    connection = connect_to_database()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT lecturer_id
            FROM lecturers
            WHERE user_id = %s;
        """, (user_id,))

        lecturer = cursor.fetchone()

        if lecturer is None:
            return None

        lecturer_id = lecturer[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM courses
            WHERE lecturer_id = %s;
        """, (lecturer_id,))

        courses = cursor.fetchone()[0]

        cursor.execute("""
                       SELECT COUNT(DISTINCT e.student_id)
                       FROM enrollments e
                                JOIN courses c
                                     ON c.course_id = e.course_id
                       WHERE c.lecturer_id = %s
                         AND e.status = 'Enrolled';
                       """, (lecturer_id,))
        students = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM assignments
            WHERE lecturer_id = %s;
        """, (lecturer_id,))

        assignments = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM submissions s
            JOIN assignments a
                ON a.assignment_id = s.assignment_id
            LEFT JOIN results r
                ON r.submission_id = s.submission_id
            WHERE a.lecturer_id = %s
              AND r.result_id IS NULL;
        """, (lecturer_id,))

        pending_submissions = cursor.fetchone()[0]

        return {
            "courses": courses,
            "students": students,
            "assignments": assignments,
            "pending_submissions": pending_submissions
        }

    except Exception as error:
        print("Lecturer statistics error:", error)
        return None

    finally:
        connection.close()


def get_admin_statistics():

    connection = connect_to_database()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM students;
        """)
        students = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM lecturers;
        """)
        lecturers = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM departments;
        """)
        departments = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM courses;
        """)
        courses = cursor.fetchone()[0]

        return {
            "students": students,
            "lecturers": lecturers,
            "departments": departments,
            "courses": courses
        }

    except Exception as error:
        print("Administrator statistics error:", error)
        return None

    finally:
        connection.close()

def get_student_courses(user_id):

        connection = connect_to_database()

        if connection is None:
            return None

        try:
            cursor = connection.cursor()

            cursor.execute("""
                           SELECT c.course_code,
                                  c.course_name,
                                  c.description,
                                  d.department_name,
                                  u.first_name || ' ' || u.last_name AS lecturer_name,
                                  c.credit_hours,
                                  e.status
                           FROM students s
                                    JOIN enrollments e
                                         ON e.student_id = s.student_id
                                    JOIN courses c
                                         ON c.course_id = e.course_id
                                    JOIN departments d
                                         ON d.department_id = c.department_id
                                    JOIN lecturers l
                                         ON l.lecturer_id = c.lecturer_id
                                    JOIN users u
                                         ON u.user_id = l.user_id
                           WHERE s.user_id = %s
                           ORDER BY c.course_code;
                           """, (user_id,))

            courses = cursor.fetchall()

            return [
                {
                    "course_code": row[0],
                    "course_name": row[1],
                    "description": row[2],
                    "department": row[3],
                    "lecturer": row[4],
                    "credit_hours": row[5],
                    "status": row[6]
                }
                for row in courses
            ]

        except Exception as error:
            print("Student courses error:", error)
            return None

        finally:
            connection.close()

def get_student_learning_materials(user_id):

    connection = connect_to_database()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                lm.material_id,
                lm.title,
                lm.description,
                lm.file_name,
                lm.file_path,
                lm.file_type,
                lm.uploaded_at,
                c.course_code,
                c.course_name,
                u.first_name || ' ' || u.last_name AS lecturer_name
            FROM students s
            JOIN enrollments e
                ON e.student_id = s.student_id
            JOIN courses c
                ON c.course_id = e.course_id
            JOIN learning_materials lm
                ON lm.course_id = c.course_id
            JOIN lecturers l
                ON l.lecturer_id = lm.lecturer_id
            JOIN users u
                ON u.user_id = l.user_id
            WHERE s.user_id = %s
              AND e.status = 'Enrolled'
            ORDER BY lm.uploaded_at DESC;
        """, (user_id,))

        materials = cursor.fetchall()

        return [
            {
                "material_id": row[0],
                "title": row[1],
                "description": row[2],
                "file_name": row[3],
                "file_path": row[4],
                "file_type": row[5],
                "uploaded_at": row[6],
                "course_code": row[7],
                "course_name": row[8],
                "lecturer": row[9]
            }
            for row in materials
        ]

    except Exception as error:
        print("Student learning materials error:", error)
        return None

    finally:
        connection.close()

# ==========================================================
# STUDENT ASSIGNMENTS
# ==========================================================

def get_student_assignments(user_id):

    connection = connect_to_database()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                a.assignment_id,
                a.title,
                a.description,
                a.total_marks,
                a.due_date,
                a.status,
                c.course_code,
                c.course_name,
                u.first_name || ' ' || u.last_name AS lecturer_name,
                s.submission_id,
                s.status AS submission_status
            FROM students st
            JOIN enrollments e ON e.student_id = st.student_id
            JOIN courses c ON c.course_id = e.course_id
            JOIN assignments a ON a.course_id = c.course_id
            JOIN lecturers l ON l.lecturer_id = a.lecturer_id
            JOIN users u ON u.user_id = l.user_id
            LEFT JOIN submissions s
                ON s.assignment_id = a.assignment_id
                AND s.student_id = st.student_id
                AND s.attempt_number = (
                    SELECT MAX(s2.attempt_number)
                    FROM submissions s2
                    WHERE s2.assignment_id = a.assignment_id
                    AND s2.student_id = st.student_id
                )
            WHERE st.user_id = %s
              AND e.status = 'Enrolled'
              AND a.status = 'Published'
            ORDER BY a.due_date ASC;
        """, (user_id,))

        rows = cursor.fetchall()

        return [
            {
                "assignment_id": row[0],
                "title": row[1],
                "description": row[2],
                "total_marks": row[3],
                "due_date": row[4],
                "status": row[5],
                "course_code": row[6],
                "course_name": row[7],
                "lecturer": row[8],
                "submission_id": row[9],
                "submission_status": row[10]
            }
            for row in rows
        ]

    except Exception as error:
        print("Student assignments error:", error)
        return None

    finally:
        connection.close()


# ==========================================================
# STUDENT SUBMISSION HISTORY
# ==========================================================

def get_student_submissions(user_id):

    connection = connect_to_database()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                s.submission_id,
                a.title,
                c.course_code,
                s.attempt_number,
                s.submission_text,
                s.file_name,
                s.submitted_at,
                s.status,
                a.total_marks
            FROM students st
            JOIN submissions s ON s.student_id = st.student_id
            JOIN assignments a ON a.assignment_id = s.assignment_id
            JOIN courses c ON c.course_id = a.course_id
            WHERE st.user_id = %s
            ORDER BY s.submitted_at DESC;
        """, (user_id,))

        rows = cursor.fetchall()

        return [
            {
                "submission_id": row[0],
                "assignment": row[1],
                "course_code": row[2],
                "attempt_number": row[3],
                "submission_text": row[4],
                "file_name": row[5],
                "submitted_at": row[6],
                "status": row[7],
                "total_marks": row[8]
            }
            for row in rows
        ]

    except Exception as error:
        print("Student submissions error:", error)
        return None

    finally:
        connection.close()


# ==========================================================
# SUBMIT AN ASSIGNMENT
# ==========================================================

def submit_student_assignment(
    user_id,
    assignment_id,
    submission_text=None,
    file_name=None,
    file_path=None
):

    connection = connect_to_database()

    if connection is None:
        return False, "Database connection failed."

    try:
        cursor = connection.cursor()

        # Identify the student
        cursor.execute("""
            SELECT student_id
            FROM students
            WHERE user_id = %s;
        """, (user_id,))

        student = cursor.fetchone()

        if not student:
            return False, "Student account was not found."

        student_id = student[0]

        # Confirm assignment belongs to an enrolled course
        cursor.execute("""
            SELECT a.assignment_id
            FROM assignments a
            JOIN enrollments e ON e.course_id = a.course_id
            WHERE a.assignment_id = %s
              AND e.student_id = %s
              AND e.status = 'Enrolled'
              AND a.status = 'Published';
        """, (assignment_id, student_id))

        if not cursor.fetchone():
            return False, "Assignment not found or you are not enrolled in its course."

        # Require text or a file
        if not submission_text and not file_path:
            return False, "Please provide written work or attach a file."

        # Determine the next attempt number
        cursor.execute("""
            SELECT COALESCE(MAX(attempt_number), 0) + 1
            FROM submissions
            WHERE assignment_id = %s
              AND student_id = %s;
        """, (assignment_id, student_id))

        attempt_number = cursor.fetchone()[0]

        # Save submission
        cursor.execute("""
            INSERT INTO submissions (
                assignment_id,
                student_id,
                attempt_number,
                submission_text,
                file_name,
                file_path,
                submitted_at,
                status
            )
            VALUES (%s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP, 'Submitted');
        """, (
            assignment_id,
            student_id,
            attempt_number,
            submission_text,
            file_name,
            file_path
        ))

        connection.commit()

        return True, "Assignment submitted successfully."

    except Exception as error:
        connection.rollback()
        print("Assignment submission error:", error)
        return False, "Submission failed. Please try again."

    finally:
        connection.close()


# ==========================================================
# STUDENT RESULTS
# ==========================================================

def get_student_results(user_id):

    connection = connect_to_database()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                r.result_id,
                a.title,
                c.course_code,
                r.marks_obtained,
                a.total_marks,
                r.feedback,
                r.graded_at,
                u.first_name || ' ' || u.last_name AS lecturer_name
            FROM students st
            JOIN submissions s ON s.student_id = st.student_id
            JOIN results r ON r.submission_id = s.submission_id
            JOIN assignments a ON a.assignment_id = s.assignment_id
            JOIN courses c ON c.course_id = a.course_id
            JOIN lecturers l ON l.lecturer_id = r.lecturer_id
            JOIN users u ON u.user_id = l.user_id
            WHERE st.user_id = %s
            ORDER BY r.graded_at DESC;
        """, (user_id,))

        rows = cursor.fetchall()

        results = []

        for row in rows:

            percentage = (
                float(row[3]) / float(row[4]) * 100
                if row[4] else 0
            )

            results.append({
                "result_id": row[0],
                "assignment": row[1],
                "course_code": row[2],
                "marks_obtained": row[3],
                "total_marks": row[4],
                "percentage": round(percentage, 2),
                "feedback": row[5],
                "graded_at": row[6],
                "lecturer": row[7]
            })

        return results

    except Exception as error:
        print("Student results error:", error)
        return None

    finally:
        connection.close()


# ==========================================================
# STUDENT NOTIFICATIONS
# ==========================================================

def get_student_notifications(user_id):

    connection = connect_to_database()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                notification_id,
                title,
                message,
                notification_type,
                is_read,
                created_at
            FROM notifications
            WHERE user_id = %s
            ORDER BY created_at DESC;
        """, (user_id,))

        rows = cursor.fetchall()

        return [
            {
                "notification_id": row[0],
                "title": row[1],
                "message": row[2],
                "notification_type": row[3],
                "is_read": row[4],
                "created_at": row[5]
            }
            for row in rows
        ]

    except Exception as error:
        print("Student notifications error:", error)
        return None

    finally:
        connection.close()


# ==========================================================
# MARK NOTIFICATION AS READ
# ==========================================================

def mark_notification_as_read(user_id, notification_id):

    connection = connect_to_database()

    if connection is None:
        return False

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE notifications
            SET is_read = TRUE,
                read_at = CURRENT_TIMESTAMP
            WHERE notification_id = %s
              AND user_id = %s;
        """, (notification_id, user_id))

        connection.commit()

        return cursor.rowcount > 0

    except Exception as error:
        connection.rollback()
        print("Mark notification error:", error)
        return False

    finally:
        connection.close()



# ==========================================================
# LECTURER DASHBOARD SERVICES
# ==========================================================

def get_lecturer_profile(user_id):
    connection = connect_to_database()
    if connection is None:
        return None

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                l.lecturer_id,
                l.staff_number,
                l.qualification,
                l.specialization,
                l.phone_number,
                l.hire_date,
                d.department_name,
                u.first_name,
                u.last_name,
                u.email
            FROM lecturers l
            JOIN users u ON u.user_id = l.user_id
            LEFT JOIN departments d
                ON d.department_id = l.department_id
            WHERE l.user_id = %s;
        """, (user_id,))

        row = cursor.fetchone()
        if row is None:
            return None

        return {
            "lecturer_id": row[0],
            "staff_number": row[1],
            "qualification": row[2],
            "specialization": row[3],
            "phone_number": row[4],
            "hire_date": row[5],
            "department": row[6],
            "first_name": row[7],
            "last_name": row[8],
            "email": row[9]
        }

    except Exception as error:
        print("Lecturer profile error:", error)
        return None
    finally:
        connection.close()


def get_lecturer_courses(user_id):
    connection = connect_to_database()
    if connection is None:
        return None

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                c.course_id,
                c.course_code,
                c.course_name,
                c.description,
                d.department_name,
                c.credit_hours,
                t.term_name,
                t.academic_year,
                COUNT(DISTINCT e.student_id)
            FROM lecturers l
            JOIN courses c ON c.lecturer_id = l.lecturer_id
            LEFT JOIN departments d
                ON d.department_id = c.department_id
            LEFT JOIN academic_terms t
                ON t.term_id = c.term_id
            LEFT JOIN enrollments e
                ON e.course_id = c.course_id
                AND e.status = 'Enrolled'
            WHERE l.user_id = %s
            GROUP BY
                c.course_id,
                c.course_code,
                c.course_name,
                c.description,
                d.department_name,
                c.credit_hours,
                t.term_name,
                t.academic_year
            ORDER BY c.course_code;
        """, (user_id,))

        rows = cursor.fetchall()

        return [
            {
                "course_id": row[0],
                "course_code": row[1],
                "course_name": row[2],
                "description": row[3],
                "department": row[4],
                "credit_hours": row[5],
                "term": row[6],
                "academic_year": row[7],
                "student_count": row[8]
            }
            for row in rows
        ]

    except Exception as error:
        print("Lecturer courses error:", error)
        return None
    finally:
        connection.close()


def get_lecturer_course_students(user_id, course_id):
    connection = connect_to_database()
    if connection is None:
        return None

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                s.student_id,
                s.student_number,
                u.first_name,
                u.last_name,
                u.email,
                e.enrollment_date,
                e.status
            FROM lecturers l
            JOIN courses c ON c.lecturer_id = l.lecturer_id
            JOIN enrollments e ON e.course_id = c.course_id
            JOIN students s ON s.student_id = e.student_id
            JOIN users u ON u.user_id = s.user_id
            WHERE l.user_id = %s
              AND c.course_id = %s
            ORDER BY u.last_name, u.first_name;
        """, (user_id, course_id))

        rows = cursor.fetchall()

        return [
            {
                "student_id": row[0],
                "student_number": row[1],
                "name": f"{row[2]} {row[3]}",
                "email": row[4],
                "enrollment_date": row[5],
                "status": row[6]
            }
            for row in rows
        ]

    except Exception as error:
        print("Course students error:", error)
        return None
    finally:
        connection.close()


def get_lecturer_materials(user_id):
    connection = connect_to_database()
    if connection is None:
        return None

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                lm.material_id,
                lm.title,
                lm.description,
                lm.file_name,
                lm.file_path,
                lm.file_type,
                lm.uploaded_at,
                c.course_code,
                c.course_name
            FROM learning_materials lm
            JOIN lecturers l
                ON l.lecturer_id = lm.lecturer_id
            JOIN courses c
                ON c.course_id = lm.course_id
            WHERE l.user_id = %s
            ORDER BY lm.uploaded_at DESC;
        """, (user_id,))

        rows = cursor.fetchall()

        return [
            {
                "material_id": row[0],
                "title": row[1],
                "description": row[2],
                "file_name": row[3],
                "file_path": row[4],
                "file_type": row[5],
                "uploaded_at": row[6],
                "course_code": row[7],
                "course_name": row[8]
            }
            for row in rows
        ]

    except Exception as error:
        print("Lecturer materials error:", error)
        return None
    finally:
        connection.close()


def add_lecturer_material(
    user_id,
    course_id,
    title,
    description,
    file_name,
    file_path,
    file_type
):
    connection = connect_to_database()
    if connection is None:
        return False, "Database connection failed."

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT lecturer_id
            FROM lecturers
            WHERE user_id = %s;
        """, (user_id,))

        lecturer = cursor.fetchone()
        if lecturer is None:
            return False, "Lecturer account was not found."

        lecturer_id = lecturer[0]

        cursor.execute("""
            INSERT INTO learning_materials (
                course_id,
                lecturer_id,
                title,
                description,
                file_name,
                file_path,
                file_type,
                uploaded_at
            )
            SELECT
                c.course_id,
                %s, %s, %s, %s, %s, %s,
                CURRENT_TIMESTAMP
            FROM courses c
            WHERE c.course_id = %s
              AND c.lecturer_id = %s;
        """, (
            lecturer_id,
            title,
            description,
            file_name,
            file_path,
            file_type,
            course_id,
            lecturer_id
        ))

        if cursor.rowcount == 0:
            connection.rollback()
            return False, "You are not assigned to this course."

        connection.commit()
        return True, "Learning material uploaded successfully."

    except Exception as error:
        connection.rollback()
        print("Add material error:", error)
        return False, "Could not upload the learning material."
    finally:
        connection.close()


def delete_lecturer_material(user_id, material_id):
    connection = connect_to_database()
    if connection is None:
        return False, "Database connection failed."

    try:
        cursor = connection.cursor()
        cursor.execute("""
            DELETE FROM learning_materials lm
            USING lecturers l
            WHERE lm.lecturer_id = l.lecturer_id
              AND l.user_id = %s
              AND lm.material_id = %s;
        """, (user_id, material_id))

        if cursor.rowcount == 0:
            connection.rollback()
            return False, "Material not found or access denied."

        connection.commit()
        return True, "Learning material deleted successfully."

    except Exception as error:
        connection.rollback()
        print("Delete material error:", error)
        return False, "Could not delete the learning material."
    finally:
        connection.close()


def get_lecturer_assignments(user_id):
    connection = connect_to_database()
    if connection is None:
        return None

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                a.assignment_id,
                a.title,
                a.description,
                a.total_marks,
                a.due_date,
                a.attachment_path,
                a.created_at,
                a.status,
                c.course_id,
                c.course_code,
                c.course_name,
                COUNT(DISTINCT s.submission_id)
            FROM assignments a
            JOIN lecturers l
                ON l.lecturer_id = a.lecturer_id
            JOIN courses c
                ON c.course_id = a.course_id
            LEFT JOIN submissions s
                ON s.assignment_id = a.assignment_id
            WHERE l.user_id = %s
            GROUP BY
                a.assignment_id,
                c.course_id,
                c.course_code,
                c.course_name
            ORDER BY a.created_at DESC;
        """, (user_id,))

        rows = cursor.fetchall()

        return [
            {
                "assignment_id": row[0],
                "title": row[1],
                "description": row[2],
                "total_marks": row[3],
                "due_date": row[4],
                "attachment_path": row[5],
                "created_at": row[6],
                "status": row[7],
                "course_id": row[8],
                "course_code": row[9],
                "course_name": row[10],
                "submission_count": row[11]
            }
            for row in rows
        ]

    except Exception as error:
        print("Lecturer assignments error:", error)
        return None
    finally:
        connection.close()


def create_lecturer_assignment(
    user_id,
    course_id,
    title,
    description,
    total_marks,
    due_date,
    attachment_path=None,
    status="Published"
):
    connection = connect_to_database()
    if connection is None:
        return False, "Database connection failed."

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT lecturer_id
            FROM lecturers
            WHERE user_id = %s;
        """, (user_id,))

        lecturer = cursor.fetchone()
        if lecturer is None:
            return False, "Lecturer account was not found."

        lecturer_id = lecturer[0]

        cursor.execute("""
            INSERT INTO assignments (
                course_id,
                lecturer_id,
                title,
                description,
                total_marks,
                due_date,
                attachment_path,
                created_at,
                status
            )
            SELECT
                course_id,
                %s, %s, %s, %s, %s, %s,
                CURRENT_TIMESTAMP,
                %s
            FROM courses
            WHERE course_id = %s
              AND lecturer_id = %s;
        """, (
            lecturer_id,
            title,
            description,
            total_marks,
            due_date,
            attachment_path,
            status,
            course_id,
            lecturer_id
        ))

        if cursor.rowcount == 0:
            connection.rollback()
            return False, "You are not assigned to this course."

        connection.commit()
        return True, "Assignment created successfully."

    except Exception as error:
        connection.rollback()
        print("Create assignment error:", error)
        return False, "Could not create the assignment."
    finally:
        connection.close()


def update_lecturer_assignment(
    user_id,
    assignment_id,
    course_id,
    title,
    description,
    total_marks,
    due_date,
    attachment_path,
    status
):
    connection = connect_to_database()
    if connection is None:
        return False, "Database connection failed."

    try:
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE assignments a
            SET course_id = %s,
                title = %s,
                description = %s,
                total_marks = %s,
                due_date = %s,
                attachment_path = %s,
                status = %s
            FROM lecturers l
            WHERE a.lecturer_id = l.lecturer_id
              AND l.user_id = %s
              AND a.assignment_id = %s
              AND EXISTS (
                  SELECT 1
                  FROM courses c
                  WHERE c.course_id = %s
                    AND c.lecturer_id = l.lecturer_id
              );
        """, (
            course_id,
            title,
            description,
            total_marks,
            due_date,
            attachment_path,
            status,
            user_id,
            assignment_id,
            course_id
        ))

        if cursor.rowcount == 0:
            connection.rollback()
            return False, "Assignment not found or course access denied."

        connection.commit()
        return True, "Assignment updated successfully."

    except Exception as error:
        connection.rollback()
        print("Update assignment error:", error)
        return False, "Could not update the assignment."
    finally:
        connection.close()


def delete_lecturer_assignment(user_id, assignment_id):
    connection = connect_to_database()
    if connection is None:
        return False, "Database connection failed."

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT a.assignment_id
            FROM assignments a
            JOIN lecturers l
                ON l.lecturer_id = a.lecturer_id
            WHERE l.user_id = %s
              AND a.assignment_id = %s
              AND NOT EXISTS (
                  SELECT 1
                  FROM submissions s
                  WHERE s.assignment_id = a.assignment_id
              );
        """, (user_id, assignment_id))

        if cursor.fetchone() is None:
            return False, (
                "This assignment cannot be deleted. "
                "It may have submissions or may not belong to you."
            )

        cursor.execute("""
            DELETE FROM assignments a
            USING lecturers l
            WHERE a.lecturer_id = l.lecturer_id
              AND l.user_id = %s
              AND a.assignment_id = %s;
        """, (user_id, assignment_id))

        connection.commit()
        return True, "Assignment deleted successfully."

    except Exception as error:
        connection.rollback()
        print("Delete assignment error:", error)
        return False, "Could not delete the assignment."
    finally:
        connection.close()


def get_lecturer_submissions(user_id):
    connection = connect_to_database()
    if connection is None:
        return None

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                s.submission_id,
                s.assignment_id,
                a.title,
                c.course_code,
                st.student_number,
                u.first_name || ' ' || u.last_name,
                u.email,
                s.attempt_number,
                s.submission_text,
                s.file_name,
                s.file_path,
                s.submitted_at,
                s.status,
                a.total_marks,
                r.marks_obtained,
                r.feedback,
                r.graded_at
            FROM submissions s
            JOIN assignments a
                ON a.assignment_id = s.assignment_id
            JOIN lecturers l
                ON l.lecturer_id = a.lecturer_id
            JOIN courses c
                ON c.course_id = a.course_id
            JOIN students st
                ON st.student_id = s.student_id
            JOIN users u
                ON u.user_id = st.user_id
            LEFT JOIN results r
                ON r.submission_id = s.submission_id
            WHERE l.user_id = %s
            ORDER BY s.submitted_at DESC;
        """, (user_id,))

        rows = cursor.fetchall()

        return [
            {
                "submission_id": row[0],
                "assignment_id": row[1],
                "assignment": row[2],
                "course_code": row[3],
                "student_number": row[4],
                "student_name": row[5],
                "student_email": row[6],
                "attempt_number": row[7],
                "submission_text": row[8],
                "file_name": row[9],
                "file_path": row[10],
                "submitted_at": row[11],
                "status": row[12],
                "total_marks": row[13],
                "marks_obtained": row[14],
                "feedback": row[15],
                "graded_at": row[16]
            }
            for row in rows
        ]

    except Exception as error:
        print("Lecturer submissions error:", error)
        return None
    finally:
        connection.close()


def record_lecturer_result(
    user_id,
    submission_id,
    marks_obtained,
    feedback
):
    connection = connect_to_database()
    if connection is None:
        return False, "Database connection failed."

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT lecturer_id
            FROM lecturers
            WHERE user_id = %s;
        """, (user_id,))

        lecturer = cursor.fetchone()
        if lecturer is None:
            return False, "Lecturer account was not found."

        lecturer_id = lecturer[0]

        cursor.execute("""
            CALL sp_record_result(%s, %s, %s, %s);
        """, (
            submission_id,
            lecturer_id,
            marks_obtained,
            feedback
        ))

        connection.commit()
        return True, "Result recorded successfully."

    except Exception as error:
        connection.rollback()
        print("Record result error:", error)
        return False, str(error)


    finally:
        connection.close()


def get_lecturer_notifications(user_id):
    return get_student_notifications(user_id)

# ==========================================================
# ADMINISTRATOR PROFILE
# ==========================================================

def get_admin_profile(user_id):
    connection = connect_to_database()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                a.admin_id,
                a.admin_number,
                a.admin_level,
                a.appointment_date,
                d.department_name,
                u.first_name,
                u.last_name,
                u.email
            FROM administrators a
            JOIN users u ON u.user_id = a.user_id
            LEFT JOIN departments d
                ON d.department_id = a.department_id
            WHERE a.user_id = %s;
        """, (user_id,))

        row = cursor.fetchone()

        if row is None:
            return None

        return {
            "admin_id": row[0],
            "admin_number": row[1],
            "admin_level": row[2],
            "appointment_date": row[3],
            "department": row[4],
            "first_name": row[5],
            "last_name": row[6],
            "email": row[7]
        }

    except Exception as error:
        print("Administrator profile error:", error)
        return None

    finally:
        connection.close()


# ==========================================================
# ADMIN: VIEW ALL STUDENTS
# ==========================================================

def get_admin_students():
    connection = connect_to_database()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                s.student_id,
                s.user_id,
                s.student_number,
                u.first_name,
                u.last_name,
                u.email,
                d.department_name,
                s.date_of_birth,
                s.gender,
                s.phone_number,
                s.address,
                s.enrollment_date,
                u.is_active
            FROM students s
            JOIN users u ON u.user_id = s.user_id
            LEFT JOIN departments d
                ON d.department_id = s.department_id
            ORDER BY u.last_name, u.first_name;
        """)

        rows = cursor.fetchall()

        return [
            {
                "student_id": row[0],
                "user_id": row[1],
                "student_number": row[2],
                "first_name": row[3],
                "last_name": row[4],
                "email": row[5],
                "department": row[6],
                "date_of_birth": row[7],
                "gender": row[8],
                "phone_number": row[9],
                "address": row[10],
                "enrollment_date": row[11],
                "is_active": row[12]
            }
            for row in rows
        ]

    except Exception as error:
        print("Administrator student records error:", error)
        return None

    finally:
        connection.close()


# ==========================================================
# ADMIN: REGISTER A STUDENT
# ==========================================================

def create_admin_student(
    first_name,
    last_name,
    email,
    password,
    student_number,
    department_id,
    date_of_birth=None,
    gender=None,
    phone_number=None,
    address=None
):
    connection = connect_to_database()

    if connection is None:
        return False, "Database connection failed."

    try:
        from services.auth_services import hash_password

        cursor = connection.cursor()

        cursor.execute("""
            SELECT user_id
            FROM users
            WHERE LOWER(email) = LOWER(%s);
        """, (email.strip(),))

        if cursor.fetchone():
            return False, "An account with this email already exists."

        cursor.execute("""
            SELECT student_id
            FROM students
            WHERE student_number = %s;
        """, (student_number.strip(),))

        if cursor.fetchone():
            return False, "This student number is already registered."

        cursor.execute("""
            INSERT INTO users (
                first_name,
                last_name,
                email,
                password_hash,
                role,
                is_active
            )
            VALUES (%s, %s, %s, %s, 'student', TRUE)
            RETURNING user_id;
        """, (
            first_name.strip(),
            last_name.strip(),
            email.strip().lower(),
            hash_password(password)
        ))

        user_id = cursor.fetchone()[0]

        cursor.execute("""
            INSERT INTO students (
                user_id,
                student_number,
                department_id,
                date_of_birth,
                gender,
                phone_number,
                address,
                enrollment_date
            )
            VALUES (
                %s, %s, %s, %s, %s, %s, %s,
                CURRENT_DATE
            );
        """, (
            user_id,
            student_number.strip(),
            department_id,
            date_of_birth,
            gender,
            phone_number,
            address
        ))

        connection.commit()

        return True, "Student registered successfully."

    except Exception as error:
        connection.rollback()
        print("Register student error:", error)
        return False, "Could not register the student. Check the information."

    finally:
        connection.close()


# ==========================================================
# ADMIN: UPDATE STUDENT INFORMATION
# ==========================================================

def update_admin_student(
    student_id,
    first_name,
    last_name,
    email,
    student_number,
    department_id,
    date_of_birth=None,
    gender=None,
    phone_number=None,
    address=None
):
    connection = connect_to_database()

    if connection is None:
        return False, "Database connection failed."

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT user_id
            FROM students
            WHERE student_id = %s;
        """, (student_id,))

        student = cursor.fetchone()

        if student is None:
            return False, "Student record was not found."

        user_id = student[0]

        cursor.execute("""
            SELECT user_id
            FROM users
            WHERE LOWER(email) = LOWER(%s)
              AND user_id <> %s;
        """, (email.strip(), user_id))

        if cursor.fetchone():
            return False, "This email address is already in use."

        cursor.execute("""
            SELECT student_id
            FROM students
            WHERE student_number = %s
              AND student_id <> %s;
        """, (student_number.strip(), student_id))

        if cursor.fetchone():
            return False, "This student number is already in use."

        cursor.execute("""
            UPDATE users
            SET first_name = %s,
                last_name = %s,
                email = %s
            WHERE user_id = %s;
        """, (
            first_name.strip(),
            last_name.strip(),
            email.strip().lower(),
            user_id
        ))

        cursor.execute("""
            UPDATE students
            SET student_number = %s,
                department_id = %s,
                date_of_birth = %s,
                gender = %s,
                phone_number = %s,
                address = %s
            WHERE student_id = %s;
        """, (
            student_number.strip(),
            department_id,
            date_of_birth,
            gender,
            phone_number,
            address,
            student_id
        ))

        connection.commit()

        return True, "Student information updated successfully."

    except Exception as error:
        connection.rollback()
        print("Update student error:", error)
        return False, "Could not update the student record."

    finally:
        connection.close()


# ==========================================================
# ADMIN: ACTIVATE OR DEACTIVATE A STUDENT ACCOUNT
# ==========================================================

def set_admin_student_status(user_id, is_active):
    connection = connect_to_database()

    if connection is None:
        return False

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE users
            SET is_active = %s
            WHERE user_id = %s
              AND role = 'student';
        """, (is_active, user_id))

        connection.commit()

        return cursor.rowcount > 0

    except Exception as error:
        connection.rollback()
        print("Student account status error:", error)
        return False

    finally:
        connection.close()

# ==========================================================
# ADMIN: VIEW ALL LECTURERS
# ==========================================================

def get_admin_lecturers():
    connection = connect_to_database()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                l.lecturer_id,
                l.user_id,
                l.staff_number,
                u.first_name,
                u.last_name,
                u.email,
                d.department_name,
                l.qualification,
                l.specialization,
                l.phone_number,
                l.hire_date,
                u.is_active
            FROM lecturers l
            JOIN users u ON u.user_id = l.user_id
            LEFT JOIN departments d
                ON d.department_id = l.department_id
            ORDER BY u.last_name, u.first_name;
        """)

        rows = cursor.fetchall()

        return [
            {
                "lecturer_id": row[0],
                "user_id": row[1],
                "staff_number": row[2],
                "first_name": row[3],
                "last_name": row[4],
                "email": row[5],
                "department": row[6],
                "qualification": row[7],
                "specialization": row[8],
                "phone_number": row[9],
                "hire_date": row[10],
                "is_active": row[11]
            }
            for row in rows
        ]

    except Exception as error:
        print("Administrator lecturer records error:", error)
        return None

    finally:
        connection.close()


# ==========================================================
# ADMIN: REGISTER A LECTURER
# ==========================================================

def create_admin_lecturer(
    first_name,
    last_name,
    email,
    password,
    staff_number,
    department_id,
    qualification=None,
    specialization=None,
    phone_number=None
):
    connection = connect_to_database()

    if connection is None:
        return False, "Database connection failed."

    try:
        from services.auth_services import hash_password

        cursor = connection.cursor()

        cursor.execute("""
            SELECT user_id
            FROM users
            WHERE LOWER(email) = LOWER(%s);
        """, (email.strip(),))

        if cursor.fetchone():
            return False, "An account with this email already exists."

        cursor.execute("""
            SELECT lecturer_id
            FROM lecturers
            WHERE staff_number = %s;
        """, (staff_number.strip(),))

        if cursor.fetchone():
            return False, "This staff number is already registered."

        cursor.execute("""
            INSERT INTO users (
                first_name,
                last_name,
                email,
                password_hash,
                role,
                is_active
            )
            VALUES (%s, %s, %s, %s, 'lecturer', TRUE)
            RETURNING user_id;
        """, (
            first_name.strip(),
            last_name.strip(),
            email.strip().lower(),
            hash_password(password)
        ))

        user_id = cursor.fetchone()[0]

        cursor.execute("""
            INSERT INTO lecturers (
                user_id,
                staff_number,
                department_id,
                qualification,
                specialization,
                phone_number,
                hire_date
            )
            VALUES (
                %s, %s, %s, %s, %s, %s,
                CURRENT_DATE
            );
        """, (
            user_id,
            staff_number.strip(),
            department_id,
            qualification,
            specialization,
            phone_number
        ))

        connection.commit()

        return True, "Lecturer registered successfully."

    except Exception as error:
        connection.rollback()
        print("Register lecturer error:", error)
        return False, "Could not register the lecturer. Check the information."

    finally:
        connection.close()


# ==========================================================
# ADMIN: UPDATE LECTURER INFORMATION
# ==========================================================

def update_admin_lecturer(
    lecturer_id,
    first_name,
    last_name,
    email,
    staff_number,
    department_id,
    qualification=None,
    specialization=None,
    phone_number=None
):
    connection = connect_to_database()

    if connection is None:
        return False, "Database connection failed."

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT user_id
            FROM lecturers
            WHERE lecturer_id = %s;
        """, (lecturer_id,))

        lecturer = cursor.fetchone()

        if lecturer is None:
            return False, "Lecturer record was not found."

        user_id = lecturer[0]

        cursor.execute("""
            SELECT user_id
            FROM users
            WHERE LOWER(email) = LOWER(%s)
              AND user_id <> %s;
        """, (email.strip(), user_id))

        if cursor.fetchone():
            return False, "This email address is already in use."

        cursor.execute("""
            SELECT lecturer_id
            FROM lecturers
            WHERE staff_number = %s
              AND lecturer_id <> %s;
        """, (staff_number.strip(), lecturer_id))

        if cursor.fetchone():
            return False, "This staff number is already in use."

        cursor.execute("""
            UPDATE users
            SET first_name = %s,
                last_name = %s,
                email = %s
            WHERE user_id = %s;
        """, (
            first_name.strip(),
            last_name.strip(),
            email.strip().lower(),
            user_id
        ))

        cursor.execute("""
            UPDATE lecturers
            SET staff_number = %s,
                department_id = %s,
                qualification = %s,
                specialization = %s,
                phone_number = %s
            WHERE lecturer_id = %s;
        """, (
            staff_number.strip(),
            department_id,
            qualification,
            specialization,
            phone_number,
            lecturer_id
        ))

        connection.commit()

        return True, "Lecturer information updated successfully."

    except Exception as error:
        connection.rollback()
        print("Update lecturer error:", error)
        return False, "Could not update the lecturer record."

    finally:
        connection.close()


# ==========================================================
# ADMIN: ACTIVATE OR DEACTIVATE A LECTURER ACCOUNT
# ==========================================================

def set_admin_lecturer_status(user_id, is_active):
    connection = connect_to_database()

    if connection is None:
        return False

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE users
            SET is_active = %s
            WHERE user_id = %s
              AND role = 'lecturer';
        """, (is_active, user_id))

        connection.commit()

        return cursor.rowcount > 0

    except Exception as error:
        connection.rollback()
        print("Lecturer account status error:", error)
        return False

    finally:
        connection.close()

# ==========================================================
# ADMIN: VIEW ALL DEPARTMENTS
# ==========================================================

def get_admin_departments():
    connection = connect_to_database()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                d.department_id,
                d.department_name,
                d.department_code,
                d.description,
                COUNT(DISTINCT s.student_id),
                COUNT(DISTINCT l.lecturer_id),
                COUNT(DISTINCT c.course_id)
            FROM departments d
            LEFT JOIN students s
                ON s.department_id = d.department_id
            LEFT JOIN lecturers l
                ON l.department_id = d.department_id
            LEFT JOIN courses c
                ON c.department_id = d.department_id
            GROUP BY
                d.department_id,
                d.department_name,
                d.department_code,
                d.description
            ORDER BY d.department_name;
        """)

        rows = cursor.fetchall()

        return [
            {
                "department_id": row[0],
                "department_name": row[1],
                "department_code": row[2],
                "description": row[3],
                "student_count": row[4],
                "lecturer_count": row[5],
                "course_count": row[6]
            }
            for row in rows
        ]

    except Exception as error:
        print("Department records error:", error)
        return None

    finally:
        connection.close()


# ==========================================================
# ADMIN: CREATE A DEPARTMENT
# ==========================================================

def create_admin_department(
    department_name,
    department_code,
    description=None
):
    connection = connect_to_database()

    if connection is None:
        return False, "Database connection failed."

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO departments (
                department_name,
                department_code,
                description
            )
            VALUES (%s, %s, %s);
        """, (
            department_name.strip(),
            department_code.strip().upper(),
            description
        ))

        connection.commit()

        return True, "Department created successfully."

    except Exception as error:
        connection.rollback()
        print("Create department error:", error)
        return False, "Could not create department. Check the name and code."

    finally:
        connection.close()


# ==========================================================
# ADMIN: UPDATE A DEPARTMENT
# ==========================================================

def update_admin_department(
    department_id,
    department_name,
    department_code,
    description=None
):
    connection = connect_to_database()

    if connection is None:
        return False, "Database connection failed."

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE departments
            SET department_name = %s,
                department_code = %s,
                description = %s
            WHERE department_id = %s;
        """, (
            department_name.strip(),
            department_code.strip().upper(),
            description,
            department_id
        ))

        if cursor.rowcount == 0:
            connection.rollback()
            return False, "Department was not found."

        connection.commit()

        return True, "Department updated successfully."

    except Exception as error:
        connection.rollback()
        print("Update department error:", error)
        return False, "Could not update the department. Check the information."

    finally:
        connection.close()

# ==========================================================
# ADMIN: VIEW ALL COURSES
# ==========================================================

def get_admin_courses():
    connection = connect_to_database()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                c.course_id,
                c.course_code,
                c.course_name,
                c.description,
                c.department_id,
                d.department_name,
                c.lecturer_id,
                lu.first_name || ' ' || lu.last_name,
                c.term_id,
                t.term_name,
                t.academic_year,
                c.credit_hours
            FROM courses c
            LEFT JOIN departments d
                ON d.department_id = c.department_id
            LEFT JOIN lecturers l
                ON l.lecturer_id = c.lecturer_id
            LEFT JOIN users lu
                ON lu.user_id = l.user_id
            LEFT JOIN academic_terms t
                ON t.term_id = c.term_id
            ORDER BY c.course_code;
        """)

        rows = cursor.fetchall()

        return [
            {
                "course_id": row[0],
                "course_code": row[1],
                "course_name": row[2],
                "description": row[3],
                "department_id": row[4],
                "department": row[5],
                "lecturer_id": row[6],
                "lecturer": row[7],
                "term_id": row[8],
                "term": row[9],
                "academic_year": row[10],
                "credit_hours": row[11]
            }
            for row in rows
        ]

    except Exception as error:
        print("Administrator courses error:", error)
        return None

    finally:
        connection.close()


# ==========================================================
# ADMIN: CREATE A COURSE
# ==========================================================

def create_admin_course(
    course_code,
    course_name,
    description,
    department_id,
    lecturer_id,
    term_id,
    credit_hours
):
    connection = connect_to_database()

    if connection is None:
        return False, "Database connection failed."

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO courses (
                course_code,
                course_name,
                description,
                department_id,
                lecturer_id,
                term_id,
                credit_hours
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s);
        """, (
            course_code.strip().upper(),
            course_name.strip(),
            description,
            department_id,
            lecturer_id,
            term_id,
            credit_hours
        ))

        connection.commit()

        return True, "Course created successfully."

    except Exception as error:
        connection.rollback()
        print("Create course error:", error)
        return False, "Could not create the course. Check the course details."

    finally:
        connection.close()


# ==========================================================
# ADMIN: UPDATE A COURSE
# ==========================================================

def update_admin_course(
    course_id,
    course_code,
    course_name,
    description,
    department_id,
    lecturer_id,
    term_id,
    credit_hours
):
    connection = connect_to_database()

    if connection is None:
        return False, "Database connection failed."

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE courses
            SET course_code = %s,
                course_name = %s,
                description = %s,
                department_id = %s,
                lecturer_id = %s,
                term_id = %s,
                credit_hours = %s
            WHERE course_id = %s;
        """, (
            course_code.strip().upper(),
            course_name.strip(),
            description,
            department_id,
            lecturer_id,
            term_id,
            credit_hours,
            course_id
        ))

        if cursor.rowcount == 0:
            connection.rollback()
            return False, "Course was not found."

        connection.commit()

        return True, "Course updated successfully."

    except Exception as error:
        connection.rollback()
        print("Update course error:", error)
        return False, "Could not update the course. Check the information."

    finally:
        connection.close()


# ==========================================================
# ADMIN: GET LECTURERS FOR COURSE ASSIGNMENT
# ==========================================================


def get_admin_lecturer_options():
    connection = connect_to_database()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                l.lecturer_id,
                u.first_name || ' ' || u.last_name,
                l.staff_number,
                d.department_name
            FROM lecturers l
            JOIN users u ON u.user_id = l.user_id
            LEFT JOIN departments d
                ON d.department_id = l.department_id
            WHERE u.is_active = TRUE
            ORDER BY u.last_name, u.first_name;
        """)

        rows = cursor.fetchall()

        return [
            {
                "lecturer_id": row[0],
                "lecturer_name": row[1],
                "staff_number": row[2],
                "department": row[3]
            }
            for row in rows
        ]

    except Exception as error:
        print("Lecturer options error:", error)
        return None

    finally:
        connection.close()



# ==========================================================
# ADMIN: GET DEPARTMENT OPTIONS
# ==========================================================

def get_admin_department_options():
    connection = connect_to_database()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT department_id, department_name
            FROM departments
            ORDER BY department_name;
        """)

        rows = cursor.fetchall()

        return [
            {
                "department_id": row[0],
                "department_name": row[1]
            }
            for row in rows
        ]

    except Exception as error:
        print("Department options error:", error)
        return None

    finally:
        connection.close()


# ==========================================================
# ADMIN: GET ACADEMIC TERM OPTIONS
# ==========================================================

def get_admin_term_options():
    connection = connect_to_database()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT term_id, term_name, academic_year
            FROM academic_terms
            ORDER BY start_date DESC;
        """)

        rows = cursor.fetchall()

        return [
            {
                "term_id": row[0],
                "term_name": row[1],
                "academic_year": row[2]
            }
            for row in rows
        ]

    except Exception as error:
        print("Academic term options error:", error)
        return None

    finally:
        connection.close()

# ==========================================================
# ADMIN: VIEW ALL ACADEMIC TERMS
# ==========================================================

def get_admin_terms():
    connection = connect_to_database()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                term_id,
                term_name,
                academic_year,
                start_date,
                end_date,
                status
            FROM academic_terms
            ORDER BY start_date DESC;
        """)

        rows = cursor.fetchall()

        return [
            {
                "term_id": row[0],
                "term_name": row[1],
                "academic_year": row[2],
                "start_date": row[3],
                "end_date": row[4],
                "status": row[5]
            }
            for row in rows
        ]

    except Exception as error:
        print("Academic terms error:", error)
        return None

    finally:
        connection.close()


# ==========================================================
# ADMIN: CREATE AN ACADEMIC TERM
# ==========================================================

def create_admin_term(
    term_name,
    academic_year,
    start_date,
    end_date,
    status="Upcoming"
):
    connection = connect_to_database()

    if connection is None:
        return False, "Database connection failed."

    try:
        cursor = connection.cursor()

        if start_date >= end_date:
            return False, "The end date must be after the start date."

        cursor.execute("""
            INSERT INTO academic_terms (
                term_name,
                academic_year,
                start_date,
                end_date,
                status
            )
            VALUES (%s, %s, %s, %s, %s);
        """, (
            term_name.strip(),
            academic_year.strip(),
            start_date,
            end_date,
            status
        ))

        connection.commit()

        return True, "Academic term created successfully."

    except Exception as error:
        connection.rollback()
        print("Create academic term error:", error)
        return False, "Could not create the academic term. Check the details."

    finally:
        connection.close()


# ==========================================================
# ADMIN: UPDATE AN ACADEMIC TERM
# ==========================================================

def update_admin_term(
    term_id,
    term_name,
    academic_year,
    start_date,
    end_date,
    status
):
    connection = connect_to_database()

    if connection is None:
        return False, "Database connection failed."

    try:
        cursor = connection.cursor()

        if start_date >= end_date:
            return False, "The end date must be after the start date."

        cursor.execute("""
            UPDATE academic_terms
            SET term_name = %s,
                academic_year = %s,
                start_date = %s,
                end_date = %s,
                status = %s
            WHERE term_id = %s;
        """, (
            term_name.strip(),
            academic_year.strip(),
            start_date,
            end_date,
            status,
            term_id
        ))

        if cursor.rowcount == 0:
            connection.rollback()
            return False, "Academic term was not found."

        connection.commit()

        return True, "Academic term updated successfully."

    except Exception as error:
        connection.rollback()
        print("Update academic term error:", error)
        return False, "Could not update the academic term."

    finally:
        connection.close()


# ==========================================================
# ADMIN: UPDATE ACADEMIC TERM STATUS
# ==========================================================

def set_admin_term_status(term_id, status):
    connection = connect_to_database()

    if connection is None:
        return False

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE academic_terms
            SET status = %s
            WHERE term_id = %s;
        """, (status, term_id))

        if cursor.rowcount == 0:
            connection.rollback()
            return False

        connection.commit()
        return True

    except Exception as error:
        connection.rollback()
        print("Academic term status error:", error)
        return False

    finally:
        connection.close()

# ==========================================================
# ADMIN: VIEW ALL STUDENT ENROLLMENTS
# ==========================================================

def get_admin_enrollments():
    connection = connect_to_database()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                e.enrollment_id,
                s.student_id,
                s.student_number,
                su.first_name || ' ' || su.last_name,
                c.course_id,
                c.course_code,
                c.course_name,
                e.enrollment_date,
                e.status
            FROM enrollments e
            JOIN students s
                ON s.student_id = e.student_id
            JOIN users su
                ON su.user_id = s.user_id
            JOIN courses c
                ON c.course_id = e.course_id
            ORDER BY e.enrollment_date DESC;
        """)

        rows = cursor.fetchall()

        return [
            {
                "enrollment_id": row[0],
                "student_id": row[1],
                "student_number": row[2],
                "student_name": row[3],
                "course_id": row[4],
                "course_code": row[5],
                "course_name": row[6],
                "enrollment_date": row[7],
                "status": row[8]
            }
            for row in rows
        ]

    except Exception as error:
        print("Administrator enrollments error:", error)
        return None

    finally:
        connection.close()


# ==========================================================
# ADMIN: GET STUDENT OPTIONS
# ==========================================================


def get_admin_student_options():
    connection = connect_to_database()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                s.student_id,
                s.student_number,
                u.first_name || ' ' || u.last_name
            FROM students s
            JOIN users u ON u.user_id = s.user_id
            WHERE u.is_active = TRUE
            ORDER BY u.last_name, u.first_name;
        """)

        rows = cursor.fetchall()

        return [
            {
                "student_id": row[0],
                "student_number": row[1],
                "student_name": row[2]
            }
            for row in rows
        ]

    except Exception as error:
        print("Student enrollment options error:", error)
        return None

    finally:
        connection.close()


# ==========================================================
# ADMIN: ENROL A STUDENT IN A COURSE
# ==========================================================

def create_admin_enrollment(student_id, course_id):
    connection = connect_to_database()

    if connection is None:
        return False, "Database connection failed."

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT enrollment_id
            FROM enrollments
            WHERE student_id = %s
              AND course_id = %s;
        """, (student_id, course_id))

        existing = cursor.fetchone()

        if existing:
            return False, "This student already has an enrollment record for this course."

        cursor.execute("""
            INSERT INTO enrollments (
                student_id,
                course_id,
                enrollment_date,
                status
            )
            VALUES (
                %s,
                %s,
                CURRENT_DATE,
                'Enrolled'
            );
        """, (student_id, course_id))

        connection.commit()

        return True, "Student enrolled successfully."

    except Exception as error:
        connection.rollback()
        print("Create enrollment error:", error)
        return False, "Could not enrol the student. Check the information."

    finally:
        connection.close()


# ==========================================================
# ADMIN: UPDATE ENROLLMENT STATUS
# ==========================================================

def update_admin_enrollment_status(enrollment_id, status):
    connection = connect_to_database()

    if connection is None:
        return False, "Database connection failed."

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE enrollments
            SET status = %s
            WHERE enrollment_id = %s;
        """, (status, enrollment_id))

        if cursor.rowcount == 0:
            connection.rollback()
            return False, "Enrollment record was not found."

        connection.commit()

        return True, "Enrollment status updated successfully."

    except Exception as error:
        connection.rollback()
        print("Update enrollment status error:", error)
        return False, "Could not update enrollment status."

    finally:
        connection.close()


# ==========================================================
# ADMIN: VIEW ALL ANNOUNCEMENTS
# ==========================================================


def get_admin_announcements():
    connection = connect_to_database()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                a.announcement_id,
                a.title,
                a.message,
                a.target_audience,
                a.course_id,
                c.course_code,
                c.course_name,
                a.published_at,
                a.status,
                u.first_name || ' ' || u.last_name
            FROM announcements a
            LEFT JOIN courses c
                ON c.course_id = a.course_id
            JOIN users u
                ON u.user_id = a.user_id
            ORDER BY a.published_at DESC;
        """)

        rows = cursor.fetchall()

        return [
            {
                "announcement_id": row[0],
                "title": row[1],
                "message": row[2],
                "target_audience": row[3],
                "course_id": row[4],
                "course_code": row[5],
                "course_name": row[6] or "Institutional",
                "published_at": row[7],
                "status": row[8],
                "author": row[9]
            }
            for row in rows
        ]

    except Exception as error:
        print("Administrator announcements error:", error)
        return None

    finally:
        connection.close()



# ==========================================================
# ADMIN: CREATE AN ANNOUNCEMENT
# ==========================================================


def create_admin_announcement(
    author_id,
    title,
    message,
    target_audience,
    course_id=None,
    status="Published"
):
    connection = connect_to_database()

    if connection is None:
        return False, "Database connection failed."

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO announcements (
                user_id,
                course_id,
                title,
                message,
                target_audience,
                published_at,
                status
            )
            VALUES (
                %s, %s, %s, %s, %s,
                CURRENT_TIMESTAMP, %s
            );
        """, (
            author_id,
            course_id,
            title.strip(),
            message.strip(),
            target_audience,
            status
        ))

        connection.commit()

        return True, "Announcement published successfully."

    except Exception as error:
        connection.rollback()
        print("CREATE ANNOUNCEMENT ERROR:", repr(error))
        return False, f"Could not publish announcement: {error}"

    finally:
        connection.close()

# ==========================================================
# ADMIN: UPDATE AN ANNOUNCEMENT
# ==========================================================

def update_admin_announcement(
    announcement_id,
    title,
    message,
    target_audience,
    course_id,
    status
):
    connection = connect_to_database()

    if connection is None:
        return False, "Database connection failed."

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE announcements
            SET title = %s,
                message = %s,
                target_audience = %s,
                course_id = %s,
                status = %s
            WHERE announcement_id = %s;
        """, (
            title.strip(),
            message.strip(),
            target_audience,
            course_id,
            status,
            announcement_id
        ))

        if cursor.rowcount == 0:
            connection.rollback()
            return False, "Announcement was not found."

        connection.commit()

        return True, "Announcement updated successfully."

    except Exception as error:
        connection.rollback()
        print("Update announcement error:", error)
        return False, "Could not update the announcement."

    finally:
        connection.close()


# ==========================================================
# ADMIN: DELETE AN ANNOUNCEMENT
# ==========================================================

def delete_admin_announcement(announcement_id):
    connection = connect_to_database()

    if connection is None:
        return False

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM announcements
            WHERE announcement_id = %s;
        """, (announcement_id,))

        if cursor.rowcount == 0:
            connection.rollback()
            return False

        connection.commit()
        return True

    except Exception as error:
        connection.rollback()
        print("Delete announcement error:", error)
        return False

    finally:
        connection.close()


# ==========================================================
# ADMIN: VIEW ALL SYSTEM NOTIFICATIONS
# ==========================================================

def get_admin_notifications():
    connection = connect_to_database()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                n.notification_id,
                n.user_id,
                u.first_name || ' ' || u.last_name,
                u.email,
                n.title,
                n.message,
                n.notification_type,
                n.is_read,
                n.created_at,
                n.read_at
            FROM notifications n
            JOIN users u
                ON u.user_id = n.user_id
            ORDER BY n.created_at DESC;
        """)

        rows = cursor.fetchall()

        return [
            {
                "notification_id": row[0],
                "user_id": row[1],
                "user_name": row[2],
                "email": row[3],
                "title": row[4],
                "message": row[5],
                "notification_type": row[6],
                "is_read": row[7],
                "created_at": row[8],
                "read_at": row[9]
            }
            for row in rows
        ]

    except Exception as error:
        print("Administrator notifications error:", error)
        return None

    finally:
        connection.close()


# ==========================================================
# ADMIN: MARK A SYSTEM NOTIFICATION AS READ
# ==========================================================

def mark_admin_notification_as_read(notification_id):
    connection = connect_to_database()

    if connection is None:
        return False

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE notifications
            SET is_read = TRUE,
                read_at = CURRENT_TIMESTAMP
            WHERE notification_id = %s;
        """, (notification_id,))

        if cursor.rowcount == 0:
            connection.rollback()
            return False

        connection.commit()
        return True

    except Exception as error:
        connection.rollback()
        print("Administrator notification update error:", error)
        return False

    finally:
        connection.close()

# ==========================================================
# ADMIN: VIEW ALL USER ACCOUNTS
# ==========================================================

def get_admin_user_accounts():
    connection = connect_to_database()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                user_id,
                first_name,
                last_name,
                email,
                role,
                is_active,
                created_at
            FROM users
            ORDER BY created_at DESC;
        """)

        rows = cursor.fetchall()

        return [
            {
                "user_id": row[0],
                "first_name": row[1],
                "last_name": row[2],
                "email": row[3],
                "role": row[4],
                "is_active": row[5],
                "created_at": row[6]
            }
            for row in rows
        ]

    except Exception as error:
        print("Administrator user accounts error:", error)
        return None

    finally:
        connection.close()


# ==========================================================
# ADMIN: ACTIVATE OR DEACTIVATE A USER ACCOUNT
# ==========================================================

def set_admin_user_account_status(
    user_id,
    is_active,
    acting_admin_id
):
    connection = connect_to_database()

    if connection is None:
        return False, "Database connection failed."

    try:
        cursor = connection.cursor()

        # Prevent an administrator from disabling their own account.
        if int(user_id) == int(acting_admin_id) and not is_active:
            return False, "You cannot deactivate your own account."

        cursor.execute("""
            SELECT user_id
            FROM users
            WHERE user_id = %s;
        """, (user_id,))

        if cursor.fetchone() is None:
            return False, "User account was not found."

        cursor.execute("""
            UPDATE users
            SET is_active = %s
            WHERE user_id = %s;
        """, (is_active, user_id))

        connection.commit()

        action = "activated" if is_active else "deactivated"

        return True, f"User account {action} successfully."

    except Exception as error:
        connection.rollback()
        print("User account status error:", error)
        return False, "Could not update the user account."

    finally:
        connection.close()

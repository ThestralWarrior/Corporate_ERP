from database.connection import get_connection


def insert_student(
    roll_no,
    full_name,
    email,
    programme_id,
    department_id,
    batch_year,
    current_semester,
    campus_id,
    date_of_admission,
    advisor_id,
):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO students
        (
            roll_no,
            full_name,
            email,
            programme_id,
            department_id,
            batch_year,
            current_semester,
            campus_id,
            date_of_admission,
            advisor_id
        )
        VALUES
        (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
        """,
        (
            roll_no,
            full_name,
            email,
            programme_id,
            department_id,
            batch_year,
            current_semester,
            campus_id,
            date_of_admission,
            advisor_id,
        ),
    )

    connection.commit()

    cursor.close()
    connection.close()


def get_all_students():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            s.roll_no,
            s.full_name,
            s.email,
            p.programme_name,
            d.department_name,
            s.batch_year,
            s.current_semester,
            c.campus_name,
            s.date_of_admission,
            COALESCE(f.full_name, '—') AS advisor

        FROM students s

        INNER JOIN programmes p
            ON s.programme_id = p.programme_id

        INNER JOIN departments d
            ON s.department_id = d.department_id

        INNER JOIN campuses c
            ON s.campus_id = c.campus_id

        LEFT JOIN faculty f
            ON s.advisor_id = f.faculty_id

        ORDER BY s.roll_no;
        """
    )

    students = cursor.fetchall()

    cursor.close()
    connection.close()

    return students


def delete_student(roll_no):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM students WHERE roll_no = %s;",
        (roll_no,),
    )

    connection.commit()

    cursor.close()
    connection.close()

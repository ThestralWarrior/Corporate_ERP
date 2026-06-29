from database.connection import get_connection


def insert_faculty(
    faculty_code,
    full_name,
    email,
    phone_no,
    department_id,
    designation_id,
    specialization_id,
    campus_id,
    date_of_joining,
):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO faculty
        (
            faculty_code,
            full_name,
            email,
            phone_no,
            department_id,
            designation_id,
            specialization_id,
            campus_id,
            date_of_joining
        )
        VALUES
        (%s, %s, %s, %s, %s, %s, %s, %s, %s);
        """,
        (
            faculty_code,
            full_name,
            email,
            phone_no,
            department_id,
            designation_id,
            specialization_id,
            campus_id,
            date_of_joining,
        ),
    )

    connection.commit()

    cursor.close()
    connection.close()


def get_faculty_by_department_and_campus(department_id, campus_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT faculty_id,
               faculty_code,
               full_name
        FROM faculty
        WHERE department_id = %s
          AND campus_id = %s
        ORDER BY full_name;
        """,
        (department_id, campus_id),
    )

    rows = cursor.fetchall()

    cursor.close()
    connection.close()

    return rows


def get_faculty_names():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT faculty_id,
               faculty_code,
               full_name
        FROM faculty
        ORDER BY full_name;
        """
    )

    rows = cursor.fetchall()

    cursor.close()
    connection.close()

    return rows


def get_all_faculty():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            f.faculty_id,
            f.faculty_code,
            f.full_name,
            f.email,
            f.phone_no,
            d.department_name,
            des.designation_name,
            sp.specialization_name,
            c.campus_name,
            f.date_of_joining

        FROM faculty f

        INNER JOIN departments d
            ON f.department_id = d.department_id

        INNER JOIN designations des
            ON f.designation_id = des.designation_id

        INNER JOIN specializations sp
            ON f.specialization_id = sp.specialization_id

        INNER JOIN campuses c
            ON f.campus_id = c.campus_id

        ORDER BY f.faculty_code;
        """
    )

    faculty = cursor.fetchall()

    cursor.close()
    connection.close()

    return faculty


def delete_faculty(faculty_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM students WHERE advisor_id = %s;",
        (faculty_id,),
    )
    count = cursor.fetchone()[0]

    if count > 0:
        cursor.close()
        connection.close()
        raise ValueError(
            f"Cannot delete: {count} student(s) are assigned to this faculty member. "
            "Please reassign them first."
        )

    cursor.execute(
        "DELETE FROM faculty WHERE faculty_id = %s;",
        (faculty_id,),
    )

    connection.commit()

    cursor.close()
    connection.close()

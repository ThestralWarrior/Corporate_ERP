from database.connection import get_connection


def get_specializations(department_id):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT specialization_id,
               specialization_name
        FROM specializations
        WHERE department_id = %s
        ORDER BY specialization_name;
        """,
        (department_id,),
    )

    rows = cursor.fetchall()

    cursor.close()
    connection.close()

    return rows

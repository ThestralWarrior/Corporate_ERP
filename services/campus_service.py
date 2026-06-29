from database.connection import get_connection


def get_campuses():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT campus_id,
               campus_name
        FROM campuses
        ORDER BY campus_name;
        """
    )

    campuses = cursor.fetchall()

    cursor.close()
    connection.close()

    return campuses

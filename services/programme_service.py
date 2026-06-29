from database.connection import get_connection


def get_programmes():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT programme_id,
               programme_name,
               duration_years,
               max_semester
        FROM programmes
        ORDER BY programme_name;
        """
    )

    programmes = cursor.fetchall()

    cursor.close()
    connection.close()

    return programmes

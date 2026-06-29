from database.connection import get_connection


def get_designations():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT designation_id,
               designation_name
        FROM designations
        ORDER BY rank_order;
        """
    )

    rows = cursor.fetchall()

    cursor.close()
    connection.close()

    return rows
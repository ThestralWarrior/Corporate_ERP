import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

connection = psycopg.connect(
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
)

cursor = connection.cursor()

cursor.execute(
    """
    ALTER TABLE students
    ADD COLUMN IF NOT EXISTS advisor_id INTEGER REFERENCES faculty(faculty_id);
    """
)

connection.commit()
cursor.close()
connection.close()

print("Migration complete: advisor_id column added to students.")

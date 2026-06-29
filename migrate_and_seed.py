"""
Migration + seed script:
  - Adds faculty_code (NOT NULL UNIQUE) to faculty table
  - Makes advisor_id NOT NULL on students table
  - Clears existing faculty and student records
  - Inserts realistic seed data
"""
import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

conn = psycopg.connect(
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
)
cur = conn.cursor()

# ── 1. Clear existing transactional data ────────────────────────────────────
cur.execute("DELETE FROM students;")
cur.execute("DELETE FROM faculty;")
conn.commit()
print("Cleared existing students and faculty.")

# ── 2. Add faculty_code column ───────────────────────────────────────────────
cur.execute(
    "ALTER TABLE faculty ADD COLUMN IF NOT EXISTS faculty_code VARCHAR(20) UNIQUE;"
)
conn.commit()
print("faculty_code column ready.")

# ── 3. Insert faculty seed data ──────────────────────────────────────────────
#  IDs from DB:
#   Dept:  CSE=2, ECE=4, ME=7, Math=6, IT=5, Physics=8, Civil=1, EE=3
#   Desig: Professor=1, Assoc Prof=2, Asst Prof=3, Sr Lecturer=4, Lecturer=5
#   Spec:  ML&AI=4, VLSI=8, Thermodynamics=11, Algebra=14, Info Security=18, Quantum=16
#   Campus: Main=2, North=3, South=4, Extended=1

faculty_rows = [
    ("FAC001", "Dr. Rajesh Kumar",         "rajesh.kumar@college.edu",         "9876543210", 2, 1, 4,  2, "2015-07-15"),
    ("FAC002", "Dr. Anita Krishnamurthy",  "anita.krishnamurthy@college.edu",  "8765432109", 4, 2, 8,  2, "2018-01-10"),
    ("FAC003", "Dr. Subramaniam Iyer",     "subramaniam.iyer@college.edu",     "7654321098", 7, 1, 11, 3, "2012-06-01"),
    ("FAC004", "Dr. Priya Mehta",          "priya.mehta@college.edu",          "6543210987", 6, 3, 14, 2, "2021-08-02"),
    ("FAC005", "Dr. Vikram Balasubramanian","vikram.bala@college.edu",         "9988776655", 5, 2, 18, 4, "2017-03-20"),
    ("FAC006", "Dr. Kavitha Rajan",        "kavitha.rajan@college.edu",        "8877665544", 8, 4, 16, 2, "2019-11-05"),
]

cur.executemany(
    """
    INSERT INTO faculty
        (faculty_code, full_name, email, phone_no,
         department_id, designation_id, specialization_id,
         campus_id, date_of_joining)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s);
    """,
    faculty_rows,
)
conn.commit()
print(f"Inserted {len(faculty_rows)} faculty members.")

# ── 4. Make faculty_code NOT NULL now that data is in ────────────────────────
cur.execute("ALTER TABLE faculty ALTER COLUMN faculty_code SET NOT NULL;")
conn.commit()
print("faculty_code set NOT NULL.")

# ── 5. Fetch faculty IDs by code for advisor assignment ─────────────────────
cur.execute("SELECT faculty_id, faculty_code FROM faculty;")
fac_id = {code: fid for fid, code in cur.fetchall()}

# ── 6. Insert student seed data ──────────────────────────────────────────────
#  Prog: B.Tech=2, M.Tech=5, BCA=3, M.Sc=4
#  Dept: CSE=2, ECE=4, IT=5, Math=6, ME=7
#  Campus: Main=2, South=4, North=3

student_rows = [
    ("CS2024001", "Arjun Menon",          "arjun.menon@student.college.edu",     2, 2, 2024, 1, 2, "2024-08-01", fac_id["FAC001"]),
    ("CS2023045", "Sneha Pillai",         "sneha.pillai@student.college.edu",    2, 2, 2023, 3, 2, "2023-08-05", fac_id["FAC001"]),
    ("EC2022012", "Rohit Nambiar",        "rohit.nambiar@student.college.edu",   5, 4, 2022, 4, 2, "2022-08-01", fac_id["FAC002"]),
    ("IT2024003", "Deepika Rao",          "deepika.rao@student.college.edu",     3, 5, 2024, 1, 4, "2024-08-03", fac_id["FAC005"]),
    ("MA2023007", "Karan Verma",          "karan.verma@student.college.edu",     4, 6, 2023, 2, 2, "2023-08-10", fac_id["FAC004"]),
    ("ME2022034", "Preethi Subramaniam",  "preethi.sub@student.college.edu",     2, 7, 2022, 5, 3, "2022-08-01", fac_id["FAC003"]),
]

cur.executemany(
    """
    INSERT INTO students
        (roll_no, full_name, email,
         programme_id, department_id, batch_year, current_semester,
         campus_id, date_of_admission, advisor_id)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
    """,
    student_rows,
)
conn.commit()
print(f"Inserted {len(student_rows)} students.")

# ── 7. Make advisor_id NOT NULL now that all students have one ───────────────
cur.execute("ALTER TABLE students ALTER COLUMN advisor_id SET NOT NULL;")
conn.commit()
print("advisor_id set NOT NULL.")

cur.close()
conn.close()
print("\nDone. Database is ready.")

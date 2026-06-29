"""
Full database setup — run via setup.sh.
Creates the PostgreSQL user and database, builds all tables,
and seeds all reference and sample data from scratch.
Safe to re-run: every insert uses ON CONFLICT DO NOTHING.
"""
import os
import sys
import psycopg


# ── Credentials from environment (set by setup.sh) ───────────────────────────

DB_HOST     = os.environ["DB_HOST"]
DB_PORT     = os.environ["DB_PORT"]
DB_NAME     = os.environ["DB_NAME"]
DB_USER     = os.environ["DB_USER"]
DB_PASSWORD = os.environ["DB_PASSWORD"]
PG_PASSWORD = os.environ["PG_PASSWORD"]


# ── Step 1: Create app user and database as postgres superuser ───────────────

print("  Connecting as postgres superuser...")

try:
    conn = psycopg.connect(
        dbname="postgres",
        user="postgres",
        password=PG_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
    )
    conn.autocommit = True
    cur = conn.cursor()

    cur.execute("SELECT 1 FROM pg_roles WHERE rolname = %s;", (DB_USER,))
    if not cur.fetchone():
        cur.execute(f"CREATE USER {DB_USER} WITH PASSWORD '{DB_PASSWORD}';")  # DDL doesn't accept params
        print(f"  Created user: {DB_USER}")
    else:
        print(f"  User '{DB_USER}' already exists — skipped.")

    cur.execute("SELECT 1 FROM pg_database WHERE datname = %s;", (DB_NAME,))
    if not cur.fetchone():
        cur.execute(f"CREATE DATABASE {DB_NAME} OWNER {DB_USER};")
        print(f"  Created database: {DB_NAME}")
    else:
        print(f"  Database '{DB_NAME}' already exists — skipped.")

    cur.close()
    conn.close()

except psycopg.OperationalError as e:
    print(f"\n  ERROR: Could not connect as postgres superuser.\n  {e}")
    print("  Make sure PostgreSQL is running and the superuser password is correct.")
    sys.exit(1)


# ── Step 2: Connect as app user and create all tables ────────────────────────

print("  Creating tables...")

conn = psycopg.connect(
    dbname=DB_NAME,
    user=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
)
cur = conn.cursor()

cur.execute("""
    CREATE TABLE IF NOT EXISTS departments (
        department_id   SERIAL PRIMARY KEY,
        department_name VARCHAR(100) NOT NULL UNIQUE
    );
""")

cur.execute("""
    CREATE TABLE IF NOT EXISTS designations (
        designation_id   SERIAL PRIMARY KEY,
        designation_name VARCHAR(100) NOT NULL UNIQUE,
        rank_order       INTEGER NOT NULL
    );
""")

cur.execute("""
    CREATE TABLE IF NOT EXISTS campuses (
        campus_id   SERIAL PRIMARY KEY,
        campus_name VARCHAR(100) NOT NULL UNIQUE
    );
""")

cur.execute("""
    CREATE TABLE IF NOT EXISTS programmes (
        programme_id   SERIAL PRIMARY KEY,
        programme_name VARCHAR(100) NOT NULL UNIQUE,
        duration_years INTEGER NOT NULL,
        max_semester   INTEGER NOT NULL
    );
""")

cur.execute("""
    CREATE TABLE IF NOT EXISTS specializations (
        specialization_id   SERIAL PRIMARY KEY,
        specialization_name VARCHAR(150) NOT NULL UNIQUE,
        department_id       INTEGER REFERENCES departments(department_id)
    );
""")

cur.execute("""
    CREATE TABLE IF NOT EXISTS faculty (
        faculty_id        SERIAL PRIMARY KEY,
        faculty_code      VARCHAR(20)  NOT NULL UNIQUE,
        full_name         VARCHAR(150) NOT NULL,
        email             VARCHAR(255) NOT NULL UNIQUE,
        phone_no          VARCHAR(15)  NOT NULL,
        department_id     INTEGER NOT NULL REFERENCES departments(department_id),
        designation_id    INTEGER NOT NULL REFERENCES designations(designation_id),
        specialization_id INTEGER NOT NULL REFERENCES specializations(specialization_id),
        campus_id         INTEGER NOT NULL REFERENCES campuses(campus_id),
        date_of_joining   DATE NOT NULL
    );
""")

cur.execute("""
    CREATE TABLE IF NOT EXISTS students (
        student_id        SERIAL PRIMARY KEY,
        roll_no           VARCHAR(20)  NOT NULL UNIQUE,
        full_name         VARCHAR(150) NOT NULL,
        email             VARCHAR(255) NOT NULL UNIQUE,
        programme_id      INTEGER NOT NULL REFERENCES programmes(programme_id),
        department_id     INTEGER NOT NULL REFERENCES departments(department_id),
        batch_year        INTEGER NOT NULL,
        current_semester  INTEGER NOT NULL,
        campus_id         INTEGER NOT NULL REFERENCES campuses(campus_id),
        date_of_admission DATE NOT NULL,
        advisor_id        INTEGER NOT NULL REFERENCES faculty(faculty_id)
    );
""")

conn.commit()
print("  Tables ready.")


# ── Step 3: Seed reference tables ────────────────────────────────────────────

print("  Seeding reference data...")

cur.executemany(
    "INSERT INTO departments (department_name) VALUES (%s) ON CONFLICT DO NOTHING;",
    [
        ("Civil Engineering",),
        ("Computer Science & Engineering",),
        ("Electrical Engineering",),
        ("Electronics & Communication Engineering",),
        ("Information Technology",),
        ("Mathematics",),
        ("Mechanical Engineering",),
        ("Physics",),
    ],
)

cur.executemany(
    "INSERT INTO designations (designation_name, rank_order) VALUES (%s, %s) ON CONFLICT DO NOTHING;",
    [
        ("Professor",           1),
        ("Associate Professor", 2),
        ("Assistant Professor", 3),
        ("Senior Lecturer",     4),
        ("Lecturer",            5),
    ],
)

cur.executemany(
    "INSERT INTO campuses (campus_name) VALUES (%s) ON CONFLICT DO NOTHING;",
    [
        ("Extended Campus",),
        ("Main Campus",),
        ("North Campus",),
        ("South Campus",),
    ],
)

cur.executemany(
    "INSERT INTO programmes (programme_name, duration_years, max_semester) VALUES (%s, %s, %s) ON CONFLICT DO NOTHING;",
    [
        ("B.Sc",   3, 6),
        ("B.Tech", 4, 8),
        ("BCA",    3, 6),
        ("M.Sc",   2, 4),
        ("M.Tech", 2, 4),
        ("MBA",    2, 4),
        ("MCA",    2, 4),
        ("Ph.D.",  0, 0),
    ],
)

conn.commit()

# Fetch department IDs by name so specializations can reference them correctly
cur.execute("SELECT department_id, department_name FROM departments;")
dept = {name: did for did, name in cur.fetchall()}

cur.executemany(
    "INSERT INTO specializations (specialization_name, department_id) VALUES (%s, %s) ON CONFLICT DO NOTHING;",
    [
        ("Machine Learning & AI",         dept["Computer Science & Engineering"]),
        ("Computer Networks",             dept["Computer Science & Engineering"]),
        ("Cyber Security",                dept["Computer Science & Engineering"]),
        ("Database Systems",              dept["Computer Science & Engineering"]),
        ("Software Engineering",          dept["Computer Science & Engineering"]),
        ("VLSI Design",                   dept["Electronics & Communication Engineering"]),
        ("Signal Processing",             dept["Electronics & Communication Engineering"]),
        ("Embedded Systems",              dept["Electronics & Communication Engineering"]),
        ("Wireless Communication",        dept["Electronics & Communication Engineering"]),
        ("Thermodynamics",                dept["Mechanical Engineering"]),
        ("Fluid Mechanics",               dept["Mechanical Engineering"]),
        ("Structural Engineering",        dept["Civil Engineering"]),
        ("Power Systems",                 dept["Electrical Engineering"]),
        ("Algebra & Number Theory",       dept["Mathematics"]),
        ("Numerical Methods",             dept["Mathematics"]),
        ("Cloud Computing",               dept["Information Technology"]),
        ("Information Security",          dept["Information Technology"]),
        ("Quantum Mechanics",             dept["Physics"]),
    ],
)

conn.commit()
print("  Reference data seeded.")


# ── Step 4: Seed faculty ──────────────────────────────────────────────────────

print("  Seeding faculty...")

cur.execute("SELECT specialization_id, specialization_name FROM specializations;")
spec = {name: sid for sid, name in cur.fetchall()}

cur.execute("SELECT designation_id, designation_name FROM designations;")
desig = {name: did for did, name in cur.fetchall()}

cur.execute("SELECT campus_id, campus_name FROM campuses;")
camp = {name: cid for cid, name in cur.fetchall()}

cur.executemany(
    """
    INSERT INTO faculty
        (faculty_code, full_name, email, phone_no,
         department_id, designation_id, specialization_id, campus_id, date_of_joining)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    ON CONFLICT DO NOTHING;
    """,
    [
        (
            "FAC001", "Dr. Rajesh Kumar", "rajesh.kumar@college.edu", "9876543210",
            dept["Computer Science & Engineering"], desig["Professor"],
            spec["Machine Learning & AI"], camp["Main Campus"], "2015-07-15",
        ),
        (
            "FAC002", "Dr. Anita Krishnamurthy", "anita.krishnamurthy@college.edu", "8765432109",
            dept["Electronics & Communication Engineering"], desig["Associate Professor"],
            spec["VLSI Design"], camp["Main Campus"], "2018-01-10",
        ),
        (
            "FAC003", "Dr. Subramaniam Iyer", "subramaniam.iyer@college.edu", "7654321098",
            dept["Mechanical Engineering"], desig["Professor"],
            spec["Thermodynamics"], camp["North Campus"], "2012-06-01",
        ),
        (
            "FAC004", "Dr. Priya Mehta", "priya.mehta@college.edu", "6543210987",
            dept["Mathematics"], desig["Assistant Professor"],
            spec["Algebra & Number Theory"], camp["Main Campus"], "2021-08-02",
        ),
        (
            "FAC005", "Dr. Vikram Balasubramanian", "vikram.bala@college.edu", "9988776655",
            dept["Information Technology"], desig["Associate Professor"],
            spec["Information Security"], camp["South Campus"], "2017-03-20",
        ),
        (
            "FAC006", "Dr. Kavitha Rajan", "kavitha.rajan@college.edu", "8877665544",
            dept["Physics"], desig["Senior Lecturer"],
            spec["Quantum Mechanics"], camp["Main Campus"], "2019-11-05",
        ),
    ],
)

conn.commit()


# ── Step 5: Seed students ─────────────────────────────────────────────────────

print("  Seeding students...")

cur.execute("SELECT faculty_id, faculty_code FROM faculty;")
fac = {code: fid for fid, code in cur.fetchall()}

cur.execute("SELECT programme_id, programme_name FROM programmes;")
prog = {name: pid for pid, name in cur.fetchall()}

cur.executemany(
    """
    INSERT INTO students
        (roll_no, full_name, email,
         programme_id, department_id, batch_year, current_semester,
         campus_id, date_of_admission, advisor_id)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    ON CONFLICT DO NOTHING;
    """,
    [
        (
            "CS2024001", "Arjun Menon", "arjun.menon@student.college.edu",
            prog["B.Tech"], dept["Computer Science & Engineering"],
            2024, 1, camp["Main Campus"], "2024-08-01", fac["FAC001"],
        ),
        (
            "CS2023045", "Sneha Pillai", "sneha.pillai@student.college.edu",
            prog["B.Tech"], dept["Computer Science & Engineering"],
            2023, 3, camp["Main Campus"], "2023-08-05", fac["FAC001"],
        ),
        (
            "EC2022012", "Rohit Nambiar", "rohit.nambiar@student.college.edu",
            prog["M.Tech"], dept["Electronics & Communication Engineering"],
            2022, 4, camp["Main Campus"], "2022-08-01", fac["FAC002"],
        ),
        (
            "IT2024003", "Deepika Rao", "deepika.rao@student.college.edu",
            prog["BCA"], dept["Information Technology"],
            2024, 1, camp["South Campus"], "2024-08-03", fac["FAC005"],
        ),
        (
            "MA2023007", "Karan Verma", "karan.verma@student.college.edu",
            prog["M.Sc"], dept["Mathematics"],
            2023, 2, camp["Main Campus"], "2023-08-10", fac["FAC004"],
        ),
        (
            "ME2022034", "Preethi Subramaniam", "preethi.sub@student.college.edu",
            prog["B.Tech"], dept["Mechanical Engineering"],
            2022, 5, camp["North Campus"], "2022-08-01", fac["FAC003"],
        ),
    ],
)

conn.commit()

cur.close()
conn.close()

print("  All data seeded.")
print("  Database setup complete.")

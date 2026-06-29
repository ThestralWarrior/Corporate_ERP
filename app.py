import datetime

import pandas as pd
import streamlit as st

from services.campus_service import get_campuses
from services.department_service import get_departments
from services.designation_service import get_designations
from services.faculty_service import delete_faculty, get_all_faculty, get_faculty_by_department_and_campus, insert_faculty
from services.programme_service import get_programmes
from services.specialization_service import get_specializations
from services.student_service import delete_student, get_all_students, insert_student

st.set_page_config(
    page_title="College Faculty & Student Management",
    page_icon="🎓",
)

st.title("🎓 College Faculty & Student Management")

tab_faculty, tab_students = st.tabs(["Faculty", "Students"])

# ── Faculty Tab ──────────────────────────────────────────────────────────────

with tab_faculty:

    st.header("Register Faculty")

    departments = get_departments()
    designations = get_designations()
    campuses = get_campuses()

    fac_code = st.text_input(
        "Faculty ID",
        key="fac_code",
        placeholder="e.g. FAC007",
    )

    fac_full_name = st.text_input("Full Name", key="fac_full_name")

    fac_email = st.text_input("Email", key="fac_email")

    fac_phone = st.text_input(
        "Phone No.",
        key="fac_phone",
        placeholder="10-digit mobile number",
    )

    fac_department = st.selectbox(
        "Department",
        options=departments,
        format_func=lambda d: d[1],
        key="fac_department",
    )

    fac_department_id = fac_department[0]

    fac_designation = st.selectbox(
        "Designation",
        options=designations,
        format_func=lambda d: d[1],
        key="fac_designation",
    )

    specializations = get_specializations(fac_department_id)

    fac_specialization = st.selectbox(
        "Specialization",
        options=specializations,
        format_func=lambda s: s[1],
        key="fac_specialization",
    )

    fac_campus = st.selectbox(
        "Campus",
        options=campuses,
        format_func=lambda c: c[1],
        key="fac_campus",
    )

    fac_date_of_joining = st.date_input(
        "Date of Joining",
        key="fac_date_of_joining",
    )

    fac_col_submit, fac_col_clear = st.columns([1, 1])

    with fac_col_submit:
        fac_submitted = st.button("Register Faculty")

    with fac_col_clear:
        if st.button("Clear", key="fac_clear"):
            for k in [
                "fac_code", "fac_full_name", "fac_email", "fac_phone",
                "fac_department", "fac_designation", "fac_specialization",
                "fac_campus", "fac_date_of_joining",
            ]:
                st.session_state.pop(k, None)
            st.rerun()

    if fac_submitted:

        code_clean = fac_code.strip().upper()
        phone_clean = fac_phone.strip()

        if code_clean == "" or not code_clean.isalnum():
            st.error("Please enter a valid Faculty ID (alphanumeric, e.g. FAC007).")

        elif fac_full_name.strip() == "":
            st.error("Please enter the faculty member's full name.")

        elif fac_email.strip() == "" or "@" not in fac_email:
            st.error("Please enter a valid email address.")

        elif not phone_clean.isdigit() or len(phone_clean) != 10:
            st.error("Please enter a valid 10-digit phone number.")

        elif fac_date_of_joining > datetime.date.today():
            st.error("Date of joining cannot be a future date.")

        else:

            try:
                insert_faculty(
                    code_clean,
                    fac_full_name.strip(),
                    fac_email.strip(),
                    phone_clean,
                    fac_department[0],
                    fac_designation[0],
                    fac_specialization[0],
                    fac_campus[0],
                    fac_date_of_joining,
                )
                st.success("Faculty registered successfully!")
                st.rerun()

            except Exception as e:
                st.error(f"Registration failed: {e}")

    st.divider()

    st.header("Faculty Records")

    faculty = get_all_faculty()

    if faculty:

        # faculty tuple: (faculty_id, faculty_code, full_name, email, phone_no,
        #                 department, designation, specialization, campus, date_of_joining)
        # Skip faculty_id (index 0) — not meaningful to display
        df = pd.DataFrame(
            [f[1:] for f in faculty],
            columns=[
                "Faculty ID",
                "Full Name",
                "Email",
                "Phone No.",
                "Department",
                "Designation",
                "Specialization",
                "Campus",
                "Date of Joining",
            ],
        )

        st.dataframe(df, use_container_width=True, hide_index=True)

        st.subheader("Delete Faculty")

        fac_to_delete = st.selectbox(
            "Select faculty member to remove",
            options=faculty,
            format_func=lambda f: f"{f[1]}  —  {f[2]}",
            key="fac_to_delete",
        )

        if st.button("Delete Faculty", type="primary", key="fac_delete_btn"):
            try:
                delete_faculty(fac_to_delete[0])
                st.success(f"{fac_to_delete[2]} removed from records.")
                st.rerun()
            except ValueError as e:
                st.error(str(e))

    else:

        st.info("No faculty records found.")

# ── Students Tab ─────────────────────────────────────────────────────────────

with tab_students:

    st.header("Register Student")

    programmes = get_programmes()
    stu_departments = get_departments()
    stu_campuses = get_campuses()

    stu_roll_no = st.text_input(
        "Roll No.",
        key="stu_roll_no",
        placeholder="e.g. CS2024001",
    )

    stu_full_name = st.text_input("Full Name", key="stu_full_name")

    stu_email = st.text_input("Email", key="stu_email")

    stu_programme = st.selectbox(
        "Programme",
        options=programmes,
        format_func=lambda p: p[1],
        key="stu_programme",
    )

    # programmes tuple: (id, name, duration_years, max_semester)
    max_semester = stu_programme[3]

    stu_department = st.selectbox(
        "Department / Branch",
        options=stu_departments,
        format_func=lambda d: d[1],
        key="stu_department",
    )

    stu_batch_year = st.number_input(
        "Batch Year",
        min_value=2000,
        max_value=datetime.date.today().year,
        value=datetime.date.today().year,
        step=1,
        key="stu_batch_year",
    )

    if max_semester > 0:
        stu_semester = st.selectbox(
            "Current Semester",
            options=list(range(1, max_semester + 1)),
            key="stu_semester",
        )
    else:
        st.info("Semester tracking is not applicable for Ph.D. programme.")
        stu_semester = 0

    stu_campus = st.selectbox(
        "Campus",
        options=stu_campuses,
        format_func=lambda c: c[1],
        key="stu_campus",
    )

    stu_date_of_admission = st.date_input(
        "Date of Admission",
        key="stu_date_of_admission",
    )

    dept_faculty = get_faculty_by_department_and_campus(stu_department[0], stu_campus[0])

    if dept_faculty:
        stu_advisor = st.selectbox(
            "Faculty Advisor",
            options=dept_faculty,
            format_func=lambda f: f"{f[1]}  —  {f[2]}",
            key="stu_advisor",
        )
        advisor_id = stu_advisor[0]
        advisor_available = True
    else:
        st.info(
            f"No faculty registered in {stu_department[1]} at {stu_campus[1]}. "
            "Add a faculty member to this department and campus before registering students here."
        )
        advisor_id = None
        advisor_available = False

    stu_col_submit, stu_col_clear = st.columns([1, 1])

    with stu_col_submit:
        stu_submitted = st.button("Register Student", disabled=(not advisor_available))

    with stu_col_clear:
        if st.button("Clear", key="stu_clear"):
            for k in [
                "stu_roll_no", "stu_full_name", "stu_email",
                "stu_programme", "stu_department", "stu_batch_year",
                "stu_semester", "stu_campus", "stu_date_of_admission",
                "stu_advisor",
            ]:
                st.session_state.pop(k, None)
            st.rerun()

    if stu_submitted:

        roll_clean = stu_roll_no.strip()

        if roll_clean == "" or not roll_clean.isalnum():
            st.error("Please enter a valid Roll No. (alphanumeric, e.g. CS2024001).")

        elif stu_full_name.strip() == "":
            st.error("Please enter the student's full name.")

        elif stu_email.strip() == "" or "@" not in stu_email:
            st.error("Please enter a valid email address.")

        elif stu_date_of_admission > datetime.date.today():
            st.error("Date of admission cannot be a future date.")

        else:

            try:
                insert_student(
                    roll_clean,
                    stu_full_name.strip(),
                    stu_email.strip(),
                    stu_programme[0],
                    stu_department[0],
                    int(stu_batch_year),
                    stu_semester,
                    stu_campus[0],
                    stu_date_of_admission,
                    advisor_id,
                )
                st.success("Student registered successfully!")
                st.rerun()

            except Exception as e:
                st.error(f"Registration failed: {e}")

    st.divider()

    st.header("Student Records")

    students = get_all_students()

    if students:

        df = pd.DataFrame(
            students,
            columns=[
                "Roll No.",
                "Full Name",
                "Email",
                "Programme",
                "Department",
                "Batch",
                "Semester",
                "Campus",
                "Date of Admission",
                "Advisor",
            ],
        )

        st.dataframe(df, use_container_width=True, hide_index=True)

        st.subheader("Delete Student")

        stu_to_delete = st.selectbox(
            "Select student to remove",
            options=students,
            format_func=lambda s: f"{s[0]}  —  {s[1]}",
            key="stu_to_delete",
        )

        if st.button("Delete Student", type="primary", key="stu_delete_btn"):
            delete_student(stu_to_delete[0])
            st.success(f"{stu_to_delete[1]} ({stu_to_delete[0]}) removed from records.")
            st.rerun()

    else:

        st.info("No student records found.")

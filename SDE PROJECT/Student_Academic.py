import streamlit as st
import pandas as pd
import numpy as np
import os

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Student Management System",
    page_icon="🎓",
    layout="wide"
)

FILE = "students.csv"

# ---------------- LOAD DATA ----------------

columns = [
    "Student ID",
    "Name",
    "Email",
    "Department",
    "Semester",
    "Subject",
    "Marks",
    "Attendance"
]

if os.path.exists(FILE):
    df = pd.read_csv(FILE)
else:
    df = pd.DataFrame(columns=columns)


def save_data(data):
    data.to_csv(FILE, index=False)


# ---------------- CUSTOM UI ----------------

st.title("🎓 Student Academic Record Management")
st.write("Manage student academic information easily.")

st.sidebar.title("📚 Student Portal")

menu = st.sidebar.radio(
    "Select Operation",
    [
        "Dashboard",
        "Create Student",
        "View Students",
        "Update Student",
        "Delete Student"
    ]
)

# ---------------- DASHBOARD ----------------

if menu == "Dashboard":

    st.header("📊 Dashboard")

    total = len(df)

    if total > 0:
        avg_marks = np.mean(df["Marks"].values)
        avg_attendance = np.mean(df["Attendance"].values)
        highest = np.max(df["Marks"].values)
    else:
        avg_marks = 0
        avg_attendance = 0
        highest = 0

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Records", total)
    c2.metric("Average Marks", f"{avg_marks:.2f}")
    c3.metric("Highest Marks", highest)

    c4, c5 = st.columns(2)

    c4.metric("Average Attendance", f"{avg_attendance:.2f}%")
    c5.metric(
        "Total Departments",
        df["Department"].nunique() if total > 0 else 0
    )

    st.subheader("Recent Student Records")
    st.dataframe(df, use_container_width=True)


# ---------------- CREATE STUDENT ----------------

elif menu == "Create Student":

    st.header("➕ Add New Student")

    with st.form("create_form"):

        student_id = st.text_input("Student ID")
        name = st.text_input("Student Name")
        email = st.text_input("Email")

        department = st.selectbox(
            "Department",
            ["CSE", "AI & ML", "IT", "ECE", "Mechanical"]
        )

        semester = st.selectbox(
            "Semester",
            [1, 2, 3, 4, 5, 6, 7, 8]
        )

        subject = st.text_input("Subject")

        marks = st.number_input(
            "Marks",
            min_value=0,
            max_value=100
        )

        attendance = st.number_input(
            "Attendance (%)",
            min_value=0,
            max_value=100
        )

        submit = st.form_submit_button("Add Student")

    if submit:

        if not student_id.strip() or not name.strip() or not subject.strip():
            st.error("Please fill Student ID, Name and Subject.")

        elif df["Student ID"].astype(str).str.lower().eq(student_id.strip().lower()).any():
            st.error("Student ID already exists!")

        else:

            new_student = pd.DataFrame([{
                "Student ID": student_id.strip(),
                "Name": name.strip(),
                "Email": email.strip(),
                "Department": department,
                "Semester": semester,
                "Subject": subject.strip(),
                "Marks": marks,
                "Attendance": attendance
            }])

            df = pd.concat(
                [df, new_student],
                ignore_index=True
            )

            save_data(df)

            st.success("Student Added Successfully! 🎉")
            st.rerun()


# ---------------- READ STUDENTS ----------------

elif menu == "View Students":

    st.header("📖 All Student Records")

    if len(df) > 0:

        search = st.text_input("Search Student by ID or Name")

        filtered_df = df.copy()

        if search:
            filtered_df = filtered_df[
                filtered_df["Student ID"].astype(str).str.contains(
                    search, case=False, na=False
                )
                |
                filtered_df["Name"].astype(str).str.contains(
                    search, case=False, na=False
                )
            ]

        st.dataframe(
            filtered_df,
            use_container_width=True,
            hide_index=True
        )

        csv = filtered_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Student Records",
            csv,
            "students.csv",
            "text/csv"
        )

    else:
        st.info("No student records found.")


# ---------------- UPDATE STUDENT ----------------

elif menu == "Update Student":

    st.header("✏️ Update Student Record")

    if len(df) > 0:

        student_ids = df["Student ID"].astype(str).tolist()

        selected_id = st.selectbox(
            "Select Student ID",
            student_ids
        )

        index = df.index[
            df["Student ID"].astype(str) == selected_id
        ][0]

        student = df.loc[index]

        with st.form("update_form"):

            name = st.text_input(
                "Name",
                value=str(student["Name"])
            )

            email = st.text_input(
                "Email",
                value=str(student["Email"])
            )

            department = st.selectbox(
                "Department",
                ["CSE", "AI & ML", "IT", "ECE", "Mechanical"],
                index=(
                    ["CSE", "AI & ML", "IT", "ECE", "Mechanical"].index(
                        student["Department"]
                    )
                    if student["Department"] in
                    ["CSE", "AI & ML", "IT", "ECE", "Mechanical"]
                    else 0
                )
            )

            semester = st.selectbox(
                "Semester",
                [1, 2, 3, 4, 5, 6, 7, 8],
                index=int(student["Semester"]) - 1
            )

            subject = st.text_input(
                "Subject",
                value=str(student["Subject"])
            )

            marks = st.number_input(
                "Marks",
                min_value=0,
                max_value=100,
                value=int(student["Marks"])
            )

            attendance = st.number_input(
                "Attendance",
                min_value=0,
                max_value=100,
                value=int(student["Attendance"])
            )

            update = st.form_submit_button("Update Record")

        if update:

            if not name.strip() or not subject.strip():
                st.error("Name and Subject cannot be empty.")

            else:
                df.loc[index, [
                    "Name",
                    "Email",
                    "Department",
                    "Semester",
                    "Subject",
                    "Marks",
                    "Attendance"
                ]] = [
                    name,
                    email,
                    department,
                    semester,
                    subject,
                    marks,
                    attendance
                ]

                save_data(df)

                st.success("Student Record Updated Successfully!")
                st.rerun()

    else:
        st.info("No records available to update.")


# ---------------- DELETE STUDENT ----------------

elif menu == "Delete Student":

    st.header("🗑️ Delete Student Record")

    if len(df) > 0:

        student_ids = df["Student ID"].astype(str).tolist()

        selected_id = st.selectbox(
            "Select Student ID",
            student_ids
        )

        student = df[
            df["Student ID"].astype(str) == selected_id
        ].iloc[0]

        st.warning(
            f"Student Name: {student['Name']}"
        )

        confirm = st.checkbox(
            "I confirm that I want to delete this record."
        )

        if st.button("Delete Student", disabled=not confirm):

            df = df[
                df["Student ID"].astype(str) != selected_id
            ].reset_index(drop=True)

            save_data(df)

            st.success("Student Deleted Successfully!")
            st.rerun()

    else:
        st.info("No records available to delete.")
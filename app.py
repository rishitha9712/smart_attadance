import streamlit as st
import sqlite3
import pandas as pd

st.title("📸 Smart Attendance System")
st.subheader("Level-3 Dashboard (Reports, Filters & Analytics)")

# Connect database
conn = sqlite3.connect("attendance.db", check_same_thread=False)

# Create table if not exists
conn.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    timestamp TEXT
)
""")

# Load attendance data
def load_data():
    df = pd.read_sql_query("SELECT * FROM attendance", conn)
    return df

df = load_data()

if df.empty:
    st.warning("⚠ No attendance records found.")
else:
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["date"] = df["timestamp"].dt.date

    st.write("### 📋 All Attendance Records")
    st.dataframe(df)

    # -------------------------
    # Student Filter
    # -------------------------
    st.write("### 👤 Student Filter")
    students = df["name"].unique()
    selected_student = st.selectbox("Select Student", students)

    student_df = df[df["name"] == selected_student]
    st.write(student_df)

    # -------------------------
    # Date Filter
    # -------------------------
    st.write("### 📅 Date Filter")
    selected_date = st.date_input("Select Date")

    date_df = df[df["date"] == selected_date]

    if not date_df.empty:
        st.dataframe(date_df)
    else:
        st.info("No attendance for this date")

    # -------------------------
    # Attendance Count
    # -------------------------
    st.write("### 📊 Attendance Count Per Student")

    count_df = df["name"].value_counts().reset_index()
    count_df.columns = ["Student", "Days Present"]

    st.dataframe(count_df)
    st.bar_chart(count_df.set_index("Student"))

    # -------------------------
    # Attendance Percentage
    # -------------------------
    st.write("### 📈 Attendance Percentage")

    total_days = df["date"].nunique()

    percentage_list = []

    for student in students:
        present_days = df[df["name"] == student]["date"].nunique()
        percentage = (present_days / total_days) * 100
        percentage_list.append([student, present_days, percentage])

    percent_df = pd.DataFrame(
        percentage_list,
        columns=["Student", "Days Present", "Attendance %"]
    )

    st.dataframe(percent_df)

    # -------------------------
    # Monthly Analytics
    # -------------------------
    st.write("### 📅 Monthly Attendance Analytics")

    df["month"] = df["timestamp"].dt.month
    month_df = df.groupby("month")["name"].count()

    st.line_chart(month_df)

    # -------------------------
    # Download CSV Report
    # -------------------------
    st.write("### ⬇ Download Attendance Report")

    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download CSV",
        data=csv,
        file_name="attendance_report.csv",
        mime="text/csv",
    )
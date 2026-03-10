import sqlite3
import pandas as pd

# Connect to database
conn = sqlite3.connect("attendance.db")

# Read attendance table
df = pd.read_sql_query("SELECT * FROM attendance", conn)

conn.close()

# Convert timestamp to datetime
df["timestamp"] = pd.to_datetime(df["timestamp"])

# Extract date and time
df["Date"] = df["timestamp"].dt.date
df["Time"] = df["timestamp"].dt.time

# Total working days
total_days = df["Date"].nunique()

# Days present per student
present_days = df.groupby("name")["Date"].nunique().reset_index()
present_days.columns = ["Student Name", "Days Present"]

# Attendance percentage
present_days["Attendance %"] = (
    present_days["Days Present"] / total_days * 100
).round(2)

# Add Student ID
present_days.insert(0, "Student ID", range(1, len(present_days) + 1))

# Merge date/time info
report = df.merge(present_days, left_on="name", right_on="Student Name")

# Select final columns
report = report[
    ["Student ID", "Student Name", "Date", "Time", "Days Present", "Attendance %"]
]

# Save to Excel
report.to_excel("attendance_report.xlsx", index=False)

# Number of students
num_students = report["Student Name"].nunique()

print("Excel report created successfully")
print("Total students:", num_students)
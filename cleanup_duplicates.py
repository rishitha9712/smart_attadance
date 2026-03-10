import sqlite3

conn = sqlite3.connect("attendance.db")
cur = conn.cursor()

# Delete duplicate entries (same name on same day, keep earliest)
cur.execute("""
DELETE FROM attendance
WHERE id NOT IN (
    SELECT MIN(id)
    FROM attendance
    GROUP BY name, DATE(timestamp)
)
""")

conn.commit()
conn.close()

print("✅ Duplicate attendance records deleted successfully")

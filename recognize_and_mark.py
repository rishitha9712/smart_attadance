import cv2
import sqlite3
import pickle
from datetime import datetime
import time

# Load face detector
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

# Load trained model
recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read("lbph_model.xml")

# Load labels
with open("labels.pkl", "rb") as f:
    labels = pickle.load(f)

# labels will look like {0:'rishitha'}

# Database connection
conn = sqlite3.connect("attendance.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS attendance(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    timestamp TEXT
)
""")
conn.commit()

cap = cv2.VideoCapture(0)

print("Camera started")

while True:

    ret, frame = cap.read()
    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.2,
        minNeighbors=6,
        minSize=(100,100)
    )

    for (x,y,w,h) in faces:

        face = gray[y:y+h, x:x+w]

        id_, confidence = recognizer.predict(face)

        print("Confidence:", confidence)

        # Recognition threshold
        if confidence < 65:
            name = labels[id_]
        else:
            name = "Unknown"

        color = (0,255,0) if name != "Unknown" else (0,0,255)

        cv2.rectangle(frame,(x,y),(x+w,y+h),color,2)
        cv2.putText(frame,name,(x,y-10),
                    cv2.FONT_HERSHEY_SIMPLEX,1,color,2)

        if name != "Unknown":

            today = datetime.now().date()

            cur.execute(
                "SELECT * FROM attendance WHERE name=? AND DATE(timestamp)=?",
                (name, today)
            )

            result = cur.fetchone()

            if result is None:

                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                cur.execute(
                    "INSERT INTO attendance (name,timestamp) VALUES (?,?)",
                    (name,timestamp)
                )

                conn.commit()

                message = f"Attendance marked for {name}"
                print(message)

                cv2.putText(frame, message, (50,50),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            1, (0,255,0), 2)

                cv2.imshow("Attendance", frame)

                time.sleep(3)

                cap.release()
                cv2.destroyAllWindows()
                conn.close()

                exit()

            else:
                print("Attendance already marked today")

    cv2.imshow("Smart Attendance System", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
conn.close()
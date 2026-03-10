import cv2
import os
import time

# Load face detector
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

name = input("Enter person name: ").strip().lower()

dataset_path = "dataset"
person_path = os.path.join(dataset_path, name)

os.makedirs(person_path, exist_ok=True)

cap = cv2.VideoCapture(0)

count = 0
max_images = 40

print("📸 Capturing images... Move your face slightly.")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.2,
        minNeighbors=6,
        minSize=(100, 100)
    )

    for (x, y, w, h) in faces:

        face = gray[y:y+h, x:x+w]
        face = cv2.resize(face, (200, 200))

        count += 1

        file_path = os.path.join(person_path, f"{count}.jpg")
        cv2.imwrite(file_path, face)

        cv2.rectangle(frame, (x,y), (x+w,y+h), (0,255,0), 2)

        cv2.putText(frame,
                    f"Images: {count}/{max_images}",
                    (10,30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0,255,0),
                    2)

        time.sleep(0.2)  # delay so images are not identical

        if count >= max_images:
            break

    cv2.imshow("Enroll Face", frame)

    if cv2.waitKey(1) & 0xFF == ord("q") or count >= max_images:
        break

cap.release()
cv2.destroyAllWindows()

print(f"✅ {count} images captured for {name}")
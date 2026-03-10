import cv2
import os
import numpy as np
import pickle

dataset_path = "dataset"

faces = []
labels = []

label_map = {}
current_label = 0

for person_name in os.listdir(dataset_path):

    person_path = os.path.join(dataset_path, person_name)

    if not os.path.isdir(person_path):
        continue

    label_map[current_label] = person_name

    for image_name in os.listdir(person_path):

        image_path = os.path.join(person_path, image_name)

        img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)

        if img is None:
            continue

        img = cv2.resize(img, (200,200))

        faces.append(img)
        labels.append(current_label)

    current_label += 1


recognizer = cv2.face.LBPHFaceRecognizer_create(
    radius=1,
    neighbors=8,
    grid_x=8,
    grid_y=8
)

recognizer.train(faces, np.array(labels))

recognizer.save("lbph_model.xml")

with open("labels.pkl", "wb") as f:
    pickle.dump(label_map, f)

print("Model trained successfully")
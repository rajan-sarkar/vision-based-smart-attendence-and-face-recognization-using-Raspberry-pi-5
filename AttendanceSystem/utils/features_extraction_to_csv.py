"""
feature_extraction_to_csv.py
----------------------------

This script:
1. Loads face images stored under dataset/{user_id}/img_x.jpg
2. Extracts 128-dimensional face embeddings using face_recognition library
3. Computes an average embedding for the user
4. Saves (user_id, embedding_1 ... embedding_128) inside face_features.csv

Run this after collecting images with get_faces_from_camera_tkinter.py.
"""

import os
import csv
import numpy as np
import face_recognition

# Directory where captured images are stored
DATASET_DIR = "dataset"

# File where all user face features are saved
FEATURES_CSV = "face_features.csv"


def extract_user_feature_vector(user_folder_path):
    """
    Reads all face images in a user's folder, extracts embeddings, 
    and returns the averaged 128-dimensional vector.

    user_folder_path: dataset/<user_id>
    """
    embeddings = []

    # Loop through images inside that folder
    for img_name in os.listdir(user_folder_path):
        if img_name.lower().endswith((".jpg", ".jpeg", ".png")):
            img_path = os.path.join(user_folder_path, img_name)

            # Load image
            image = face_recognition.load_image_file(img_path)

            # Detect face encodings
            encodings = face_recognition.face_encodings(image)

            if len(encodings) > 0:
                embeddings.append(encodings[0])  # Take first detected face

    # If no valid images found
    if len(embeddings) == 0:
        print(f"[WARNING] No valid face encodings found in {user_folder_path}")
        return None

    # Average embedding (more stable than per-image embeddings)
    avg_embedding = np.mean(embeddings, axis=0)

    return avg_embedding


def save_feature_to_csv(user_id, feature_vector):
    """
    Saves a new user row into face_features.csv.
    Columns = user_id, f1, f2, ..., f128
    """

    header = ["user_id"] + [f"f{i}" for i in range(1, 129)]
    file_exists = os.path.isfile(FEATURES_CSV)

    # Open CSV in append mode
    with open(FEATURES_CSV, "a", newline="") as f:
        writer = csv.writer(f)

        # Write header only once
        if not file_exists:
            writer.writerow(header)

        # Row = user_id + 128 vector values
        row = [user_id] + feature_vector.tolist()
        writer.writerow(row)


def main():
    """
    Reads each user folder inside dataset/
    Example structure:
        dataset/101/
        dataset/102/
        dataset/103/
    Extracts and stores user features.
    """

    if not os.path.isdir(DATASET_DIR):
        print("[ERROR] dataset/ folder not found.")
        return

    # Loop through each user folder
    for user_id in os.listdir(DATASET_DIR):
        user_folder_path = os.path.join(DATASET_DIR, user_id)

        # Ignore non-folder entries
        if not os.path.isdir(user_folder_path):
            continue

        print(f"[INFO] Processing user: {user_id}")

        feature_vec = extract_user_feature_vector(user_folder_path)

        if feature_vec is not None:
            save_feature_to_csv(user_id, feature_vec)
            print(f"[SUCCESS] Features saved for user {user_id}")
        else:
            print(f"[FAILED] Could not extract features for user {user_id}")


if __name__ == "__main__":
    main()

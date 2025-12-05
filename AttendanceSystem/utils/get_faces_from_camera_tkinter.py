# get_faces_from_camera_tkinter.py
# GUI for capturing face images from camera, storing them in folders named as "userID_userName"

import dlib
import numpy as np
import cv2
import os
import shutil
import time
import logging
import tkinter as tk
from tkinter import font as tkFont
from PIL import Image, ImageTk

# Dlib face detector
detector = dlib.get_frontal_face_detector()


class FaceRegister:
    def __init__(self):
        # Counters
        self.current_frame_faces_cnt = 0
        self.existing_faces_cnt = 0
        self.ss_cnt = 0  # screenshot counter

        # Tkinter GUI setup
        self.win = tk.Tk()
        self.win.title("Face Register")
        self.win.geometry("1000x500")

        # Left frame: camera feed
        self.frame_left_camera = tk.Frame(self.win)
        self.label = tk.Label(self.win)
        self.label.pack(side=tk.LEFT)
        self.frame_left_camera.pack()

        # Right frame: controls and info
        self.frame_right_info = tk.Frame(self.win)
        self.label_cnt_face_in_database = tk.Label(self.frame_right_info, text=str(self.existing_faces_cnt))
        self.label_fps_info = tk.Label(self.frame_right_info, text="")
        self.input_user_id = tk.Entry(self.frame_right_info)  # Input for user ID
        self.input_user_name = tk.Entry(self.frame_right_info)  # Input for user Name
        self.label_warning = tk.Label(self.frame_right_info)
        self.label_face_cnt = tk.Label(self.frame_right_info, text="Faces in current frame: ")
        self.log_all = tk.Label(self.frame_right_info)

        # Fonts
        self.font_title = tkFont.Font(family='Helvetica', size=20, weight='bold')
        self.font_step_title = tkFont.Font(family='Helvetica', size=15, weight='bold')
        self.font_warning = tkFont.Font(family='Helvetica', size=15, weight='bold')

        # Paths
        self.path_photos_from_camera = "data/data_faces_from_camera/"
        self.current_face_dir = ""

        # Frame and ROI variables
        self.current_frame = np.ndarray
        self.face_ROI_image = np.ndarray
        self.face_ROI_width_start = 0
        self.face_ROI_height_start = 0
        self.face_ROI_width = 0
        self.face_ROI_height = 0
        self.ww = 0
        self.hh = 0

        self.out_of_range_flag = False
        self.face_folder_created_flag = False

        # FPS variables
        self.frame_time = 0
        self.frame_start_time = 0
        self.fps = 0
        self.fps_show = 0
        self.start_time = time.time()

        # Video capture
        self.cap = cv2.VideoCapture(0)

    # --- GUI functions ---
    def GUI_clear_data(self):
        """Delete all face images and features CSV."""
        folders_rd = os.listdir(self.path_photos_from_camera)
        for folder in folders_rd:
            shutil.rmtree(os.path.join(self.path_photos_from_camera, folder))
        csv_path = "data/features_all.csv"
        if os.path.isfile(csv_path):
            os.remove(csv_path)
        self.existing_faces_cnt = 0
        self.label_cnt_face_in_database['text'] = "0"
        self.log_all['text'] = "Face images and features CSV removed!"
        logging.info("Cleared all existing face data.")

    def GUI_get_input_user(self):
        """Get user ID and Name input from GUI and create folder."""
        self.user_id_char = self.input_user_id.get().strip()
        self.user_name_char = self.input_user_name.get().strip()
        if self.user_id_char and self.user_name_char:
            self.create_face_folder()
            self.label_cnt_face_in_database['text'] = str(self.existing_faces_cnt)
        else:
            self.log_all['text'] = "Please enter both User ID and Name!"

    def GUI_info(self):
        """Setup right-side GUI with all controls."""
        tk.Label(self.frame_right_info,
                 text="Face Register",
                 font=self.font_title).grid(row=0, column=0, columnspan=3, sticky=tk.W, padx=2, pady=20)

        tk.Label(self.frame_right_info, text="FPS: ").grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        self.label_fps_info.grid(row=1, column=1, sticky=tk.W, padx=5, pady=2)

        tk.Label(self.frame_right_info, text="Faces in database: ").grid(row=2, column=0, sticky=tk.W, padx=5, pady=2)
        self.label_cnt_face_in_database.grid(row=2, column=1, sticky=tk.W, padx=5, pady=2)

        tk.Label(self.frame_right_info, text="Faces in current frame: ").grid(row=3, column=0, sticky=tk.W, padx=5, pady=2)
        self.label_face_cnt.grid(row=3, column=1, sticky=tk.W, padx=5, pady=2)

        self.label_warning.grid(row=4, column=0, columnspan=3, sticky=tk.W, padx=5, pady=2)

        # Step 1: Clear data
        tk.Label(self.frame_right_info, font=self.font_step_title, text="Step 1: Clear face photos").grid(row=5, column=0, columnspan=2, sticky=tk.W, padx=5, pady=10)
        tk.Button(self.frame_right_info, text='Clear', command=self.GUI_clear_data).grid(row=6, column=0, columnspan=3, sticky=tk.W, padx=5, pady=2)

        # Step 2: Input User ID and Name
        tk.Label(self.frame_right_info, font=self.font_step_title, text="Step 2: Input user ID and Name").grid(row=7, column=0, columnspan=2, sticky=tk.W, padx=5, pady=10)
        tk.Label(self.frame_right_info, text="User ID: ").grid(row=8, column=0, sticky=tk.W, padx=5, pady=2)
        self.input_user_id.grid(row=8, column=1, sticky=tk.W, padx=0, pady=2)
        tk.Label(self.frame_right_info, text="Name: ").grid(row=9, column=0, sticky=tk.W, padx=5, pady=2)
        self.input_user_name.grid(row=9, column=1, sticky=tk.W, padx=0, pady=2)
        tk.Button(self.frame_right_info, text='Input', command=self.GUI_get_input_user).grid(row=9, column=2, padx=5)

        # Step 3: Save face
        tk.Label(self.frame_right_info, font=self.font_step_title, text="Step 3: Save face image").grid(row=10, column=0, columnspan=2, sticky=tk.W, padx=5, pady=10)
        tk.Button(self.frame_right_info, text='Save current face', command=self.save_current_face).grid(row=11, column=0, columnspan=3, sticky=tk.W, padx=5, pady=2)

        # Log label
        self.log_all.grid(row=12, column=0, columnspan=20, sticky=tk.W, padx=5, pady=10)
        self.frame_right_info.pack()

    # --- Folder management ---
    def pre_work_mkdir(self):
        """Ensure base folder exists."""
        if not os.path.isdir(self.path_photos_from_camera):
            os.mkdir(self.path_photos_from_camera)

    def check_existing_faces_cnt(self):
        """Count existing face folders to continue numbering."""
        folders = os.listdir(self.path_photos_from_camera)
        if folders:
            person_num_list = []
            for folder in folders:
                try:
                    person_order = folder.split('_')[0]
                    person_num_list.append(int(person_order))
                except ValueError:
                    continue
            self.existing_faces_cnt = max(person_num_list)
        else:
            self.existing_faces_cnt = 0

    def create_face_folder(self):
        """Create folder for the current user based on userID_userName."""
        self.existing_faces_cnt += 1
        self.current_face_dir = os.path.join(self.path_photos_from_camera, f"{self.user_id_char}_{self.user_name_char}")
        os.makedirs(self.current_face_dir, exist_ok=True)
        self.ss_cnt = 0
        self.face_folder_created_flag = True
        self.log_all['text'] = f"Folder created: {self.current_face_dir}"
        logging.info("Created folder: %s", self.current_face_dir)

    # --- Capture face ---
    def save_current_face(self):
        """Save detected face as image file."""
        if self.face_folder_created_flag:
            if self.current_frame_faces_cnt == 1 and not self.out_of_range_flag:
                self.ss_cnt += 1
                # Extract face ROI
                self.face_ROI_image = self.current_frame[
                    self.face_ROI_height_start - self.hh:self.face_ROI_height_start - self.hh + self.face_ROI_height * 2,
                    self.face_ROI_width_start - self.ww:self.face_ROI_width_start - self.ww + self.face_ROI_width * 2
                ]
                self.face_ROI_image = cv2.cvtColor(self.face_ROI_image, cv2.COLOR_BGR2RGB)
                file_path = os.path.join(self.current_face_dir, f"img_face_{self.ss_cnt}.jpg")
                cv2.imwrite(file_path, self.face_ROI_image)
                self.log_all['text'] = f"Saved: {file_path}"
                logging.info("Saved face image: %s", file_path)
            else:
                self.log_all['text'] = "No face detected or out of range!"
        else:
            self.log_all['text'] = "Please enter user ID and Name first!"

    # --- Video capture and processing ---
    def get_frame(self):
        """Capture and resize frame from camera."""
        ret, frame = self.cap.read()
        if ret:
            frame = cv2.resize(frame, (640, 480))
            return ret, cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        else:
            logging.error("Failed to get frame from camera.")
            return False, None

    def update_fps(self):
        """Compute FPS for display."""
        now = time.time()
        self.frame_time = now - self.frame_start_time
        if self.frame_time > 0:
            self.fps = 1.0 / self.frame_time
        self.frame_start_time = now
        self.label_fps_info['text'] = str(round(self.fps, 2))

    def process(self):
        """Main loop: detect faces, draw rectangle, update GUI."""
        ret, self.current_frame = self.get_frame()
        if ret:
            faces = detector(self.current_frame, 0)
            self.current_frame_faces_cnt = len(faces)
            self.label_face_cnt['text'] = str(len(faces))

            for k, d in enumerate(faces):
                self.face_ROI_width_start = d.left()
                self.face_ROI_height_start = d.top()
                self.face_ROI_height = d.bottom() - d.top()
                self.face_ROI_width = d.right() - d.left()
                self.hh = int(self.face_ROI_height / 2)
                self.ww = int(self.face_ROI_width / 2)

                if (d.right() + self.ww > 640 or d.bottom() + self.hh > 480 or d.left() - self.ww < 0 or d.top() - self.hh < 0):
                    self.label_warning['text'] = "OUT OF RANGE"
                    self.label_warning['fg'] = 'red'
                    self.out_of_range_flag = True
                    color_rectangle = (255, 0, 0)
                else:
                    self.out_of_range_flag = False
                    self.label_warning['text'] = ""
                    color_rectangle = (255, 255, 255)

                self.current_frame = cv2.rectangle(
                    self.current_frame,
                    (d.left() - self.ww, d.top() - self.hh),
                    (d.right() + self.ww, d.bottom() + self.hh),
                    color_rectangle,
                    2
                )

            # Update GUI image
            img_Image = Image.fromarray(self.current_frame)
            img_PhotoImage = ImageTk.PhotoImage(image=img_Image)
            self.label.img_tk = img_PhotoImage
            self.label.configure(image=img_PhotoImage)

        self.win.after(20, self.process)

    def run(self):
        self.pre_work_mkdir()
        self.check_existing_faces_cnt()
        self.GUI_info()
        self.process()
        self.win.mainloop()


def main():
    logging.basicConfig(level=logging.INFO)
    fr = FaceRegister()
    fr.run()


if __name__ == "__main__":
    main()

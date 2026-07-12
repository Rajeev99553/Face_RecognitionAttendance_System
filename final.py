# import streamlit as st
# import cv2
# import numpy as np
# import face_recognition
# import os
# from datetime import datetime
# import pandas as pd
# from PIL import Image
# import time

# # ================================
# # PAGE CONFIG
# # ================================
# st.set_page_config(page_title="AI Attendance System", layout="wide")
# st.markdown(
#     """
#     <style>
#     .main {
#         background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
#         color: white;
#     }
#     .stButton>button {
#         background: linear-gradient(90deg, #00c6ff, #0072ff);
#         color: white;
#         border-radius: 12px;
#         border: none;
#         font-weight: 600;
#         font-size: 16px;
#         height: 3em;
#         width: 100%;
#     }
#     .stButton>button:hover {
#         background: linear-gradient(90deg, #0072ff, #00c6ff);
#         color: #fff;
#         box-shadow: 0px 0px 10px #00c6ff;
#     }
#     .stTextInput>div>div>input {
#         border-radius: 10px;
#     }
#     </style>
#     """,
#     unsafe_allow_html=True
# )

# st.title("🤖 AI-Based Face Recognition Attendance System")
# st.markdown("### Futuristic Smart Attendance with Face Recognition")

# # ================================
# # DIRECTORIES
# # ================================
# path = 'ImagesAttendance'
# if not os.path.exists(path):
#     os.makedirs(path)

# if not os.path.exists('Attendance.csv'):
#     df = pd.DataFrame(columns=['Name', 'Date', 'Time', 'Status'])
#     df.to_csv('Attendance.csv', index=False)

# # ================================
# # LOAD IMAGES AND ENCODINGS
# # ================================
# def load_encodings():
#     images, classNames = [], []
#     myList = os.listdir(path)
#     for cl in myList:
#         curImg = cv2.imread(f'{path}/{cl}')
#         images.append(curImg)
#         classNames.append(os.path.splitext(cl)[0])
#     encodeList = []
#     for img in images:
#         img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
#         encode = face_recognition.face_encodings(img)[0]
#         encodeList.append(encode)
#     return encodeList, classNames

# encodeListKnown, classNames = load_encodings()

# # ================================
# # MARK ATTENDANCE
# # ================================
# def markAttendance(name, status):
#     now = datetime.now()
#     dateStr = now.strftime('%Y-%m-%d')
#     timeStr = now.strftime('%H:%M:%S')

#     df = pd.read_csv('Attendance.csv')
#     df = pd.concat([df, pd.DataFrame([[name, dateStr, timeStr, status]],
#                                      columns=['Name', 'Date', 'Time', 'Status'])])
#     df.to_csv('Attendance.csv', index=False)

# # ================================
# # FACE DETECTION
# # ================================
# def detect_face(action):
#     cap = cv2.VideoCapture(0)
#     placeholder = st.empty()
#     detected_name = None

#     st.info(f"Please look at the camera to {action}...")

#     while True:
#         success, img = cap.read()
#         if not success:
#             st.error("⚠️ Webcam not detected.")
#             break

#         imgS = cv2.resize(img, (0, 0), None, 0.25, 0.25)
#         imgS = cv2.cvtColor(imgS, cv2.COLOR_BGR2RGB)

#         facesCurFrame = face_recognition.face_locations(imgS)
#         encodesCurFrame = face_recognition.face_encodings(imgS, facesCurFrame)

#         for encodeFace, faceLoc in zip(encodesCurFrame, facesCurFrame):
#             matches = face_recognition.compare_faces(encodeListKnown, encodeFace, tolerance=0.5)
#             faceDis = face_recognition.face_distance(encodeListKnown, encodeFace)
#             matchIndex = np.argmin(faceDis)

#             if matches[matchIndex]:
#                 detected_name = classNames[matchIndex].upper()
#                 y1, x2, y2, x1 = [v * 4 for v in faceLoc]
#                 cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 100), 2)
#                 cv2.putText(img, detected_name, (x1 + 6, y2 - 6),
#                             cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

#                 # Display feedback
#                 if action == "Punch In":
#                     st.success(f"👋 Welcome {detected_name}!")
#                     markAttendance(detected_name, "IN")
#                 else:
#                     st.warning(f"👋 Bye {detected_name}, see you soon!")
#                     markAttendance(detected_name, "OUT")
#                 time.sleep(2)
#                 cap.release()
#                 return

#         placeholder.image(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), channels="RGB")

#         # stop after 30 seconds
#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             break

#     cap.release()
#     st.error("❌ Face not recognized. Try again.")

# # ================================
# # ADD NEW USER
# # ================================
# def add_new_user():
#     name = st.text_input("Enter Full Name:")
#     if st.button("📸 Capture Photo & Register"):
#         if name.strip() == "":
#             st.error("Please enter a valid name!")
#             return

#         cap = cv2.VideoCapture(0)
#         st.info("Capturing your face... Look into the camera.")

#         ret, frame = cap.read()
#         if ret:
#             filename = os.path.join(path, f"{name}.jpg")
#             cv2.imwrite(filename, frame)
#             st.success(f"✅ User {name} added successfully!")
#         else:
#             st.error("❌ Could not capture photo.")
#         cap.release()
#         st.balloons()
#         # Reload encodings
#         global encodeListKnown, classNames
#         encodeListKnown, classNames = load_encodings()

# # ================================
# # MAIN LAYOUT
# # ================================
# tab1, tab2, tab3, tab4 = st.tabs(["👤 Add New User", "🕒 Punch In", "🚪 Punch Out", "📋 Attendance Log"])

# with tab1:
#     st.subheader("Register New User")
#     add_new_user()

# with tab2:
#     st.subheader("Employee Punch In")
#     if st.button("🕒 Punch In Now"):
#         detect_face("Punch In")

# with tab3:
#     st.subheader("Employee Punch Out")
#     if st.button("🚪 Punch Out Now"):
#         detect_face("Punch Out")

# with tab4:
#     st.subheader("📋 Attendance Records")
#     if os.path.exists('Attendance.csv'):
#         df_attendance = pd.read_csv('Attendance.csv')
#         st.dataframe(df_attendance, use_container_width=True)
#     else:
#         st.info("No attendance records yet.")

# import cv2
# import face_recognition
# import numpy as np
# import streamlit as st
# import os
# from datetime import datetime
# import pandas as pd
# import time

# # ================== PATHS ==================
# TRAINING_PATH = "Training_images"
# ATTENDANCE_FILE = "Attendance.csv"

# # ================== SETUP ==================
# if not os.path.exists(ATTENDANCE_FILE):
#     pd.DataFrame(columns=["Name", "Date", "Time", "Action"]).to_csv(ATTENDANCE_FILE, index=False)

# known_encodings = []
# known_names = []

# for img_name in os.listdir(TRAINING_PATH):
#     img_path = os.path.join(TRAINING_PATH, img_name)
#     img = cv2.imread(img_path)
#     img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
#     enc = face_recognition.face_encodings(img_rgb)
#     if enc:
#         known_encodings.append(enc[0])
#         known_names.append(os.path.splitext(img_name)[0])

# # ================== STYLES ==================
# st.set_page_config(page_title="AI Face Attendance", layout="wide")
# st.markdown("""
#     <style>
#     body {
#         background-color: #0a0f1a;
#         color: #00fff0;
#     }
#     .stApp {
#         background: radial-gradient(circle at 20% 20%, #0d1b2a, #000);
#         color: #00fff0;
#     }
#     .camera-box {
#         border: 2px solid #00fff0;
#         border-radius: 10px;
#         box-shadow: 0 0 25px #00fff0;
#         padding: 10px;
#         background-color: rgba(10, 20, 30, 0.4);
#     }
#     .button {
#         background: linear-gradient(90deg, #00c6ff, #0072ff);
#         color: white !important;
#         border-radius: 8px;
#         padding: 0.6rem 2rem;
#         border: none;
#         font-weight: bold;
#         font-size: 18px;
#     }
#     .laser {
#         width: 100%;
#         height: 2px;
#         background: #00fff0;
#         animation: moveLaser 2s linear infinite;
#     }
#     @keyframes moveLaser {
#         0% { transform: translateY(0px); }
#         50% { transform: translateY(220px); }
#         100% { transform: translateY(0px); }
#     }
#     </style>
# """, unsafe_allow_html=True)

# st.title("🧠 AI Facial Attendance System")
# st.subheader("🔹 Futuristic Face Recognition | Secure | Automated")

# col1, col2 = st.columns([2, 1])

# with col1:
#     st.markdown('<div class="camera-box">', unsafe_allow_html=True)
#     stframe = st.empty()
#     st.markdown('<div class="laser"></div>', unsafe_allow_html=True)
#     st.markdown('</div>', unsafe_allow_html=True)

# with col2:
#     st.subheader("Control Panel")
#     login_btn = st.button("🔓 Login", use_container_width=True)
#     logout_btn = st.button("🔒 Logout", use_container_width=True)

#     st.markdown("---")
#     st.subheader("📄 Recent Records")

#     try:
#         df_preview = pd.read_csv(ATTENDANCE_FILE).tail(6)
#     except Exception:
#         df_preview = pd.DataFrame(columns=["Name", "Date", "Time", "Action"])

#     st.dataframe(df_preview, use_container_width=True, height=200)

# # ================== FACE DETECTION ==================
# def mark_attendance(name, action):
#     with open(ATTENDANCE_FILE, "a") as f:
#         now = datetime.now()
#         f.write(f"\n{name},{now.strftime('%Y-%m-%d')},{now.strftime('%H:%M:%S')},{action}")

# def detect_face(action):
#     cap = cv2.VideoCapture(0)
#     start_time = time.time()

#     while True:
#         ret, frame = cap.read()
#         if not ret:
#             break

#         # Resize for performance
#         small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
#         rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

#         # Face detection
#         faces = face_recognition.face_locations(rgb_small)
#         encodings = face_recognition.face_encodings(rgb_small, faces)

#         # Draw rectangular scanning box
#         h, w, _ = frame.shape
#         box_x1, box_y1 = int(w / 3.5), int(h / 5)
#         box_x2, box_y2 = int(w / 1.5), int(h / 1.5)
#         cv2.rectangle(frame, (box_x1, box_y1), (box_x2, box_y2), (0, 255, 255), 2)

#         # Draw grid dots inside the box
#         for i in range(box_x1 + 10, box_x2, 30):
#             for j in range(box_y1 + 10, box_y2, 30):
#                 cv2.circle(frame, (i, j), 1, (0, 255, 255), -1)

#         # Fake scanning delay (2–3 seconds)
#         if time.time() - start_time < 3:
#             stframe.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), channels="RGB")
#             continue

#         name = "Unknown"
#         for encodeFace, faceLoc in zip(encodings, faces):
#             matches = face_recognition.compare_faces(known_encodings, encodeFace)
#             faceDist = face_recognition.face_distance(known_encodings, encodeFace)
#             best_match = np.argmin(faceDist)

#             if matches[best_match]:
#                 name = known_names[best_match]

#         # Display result
#         if name != "Unknown":
#             mark_attendance(name, action)
#             message = f"✅ {'Welcome' if action=='Login' else 'Goodbye'}, {name} 👋"
#         else:
#             message = "🚫 User not found"

#         st.success(message)
#         cap.release()
#         break

# # ================== BUTTON ACTION ==================
# if login_btn:
#     detect_face("Login")

# elif logout_btn:
#     detect_face("Logout")

#359

import cv2
import face_recognition
import numpy as np
import streamlit as st
import os
from datetime import datetime
import pandas as pd
import time

# ================== PATHS ==================
TRAINING_PATH = "Training_images"
ATTENDANCE_FILE = "Attendance.csv"

# ================== SETUP ==================
if not os.path.exists(ATTENDANCE_FILE):
    pd.DataFrame(columns=["Name", "Date", "Time", "Action"]).to_csv(ATTENDANCE_FILE, index=False)

known_encodings = []
known_names = []

for img_name in os.listdir(TRAINING_PATH):
    img_path = os.path.join(TRAINING_PATH, img_name)
    img = cv2.imread(img_path)
    if img is None:
        continue
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    enc = face_recognition.face_encodings(img_rgb)
    if enc:
        known_encodings.append(enc[0])
        known_names.append(os.path.splitext(img_name)[0])

# ================== STREAMLIT STYLING ==================
st.set_page_config(page_title="AI Face Attendance", layout="wide")
st.markdown("""
    <style>
    body {
        background-color: #000814;
        color: #00ffcc;
    }
    .stApp {
        background: radial-gradient(circle at 25% 25%, #00111f, #000814);
        color: #00ffcc;
    }
    .camera-box {
        border: 2px solid #00ffcc;
        border-radius: 15px;
        box-shadow: 0 0 30px #00ffcc;
        padding: 10px;
        background-color: rgba(0, 20, 30, 0.4);
        position: relative;
    }
    .button {
        background: linear-gradient(90deg, #00c6ff, #0072ff);
        color: white !important;
        border-radius: 8px;
        padding: 0.6rem 2rem;
        border: none;
        font-weight: bold;
        font-size: 18px;
    }
    </style>
""", unsafe_allow_html=True)

# st.title("🧠 AI Facial Attendance System")
st.title("🔹 Futuristic 3D Scanning Interface | Secure | Automated")
# st.subheader("🔹 Futuristic 3D Scanning Interface | Secure | Automated")

col1, col2 = st.columns([2, 1])

with col1:
    st.markdown('<div class="camera-box">', unsafe_allow_html=True)
    stframe = st.empty()
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.subheader("Control Panel")
    login_btn = st.button("🔓 Login", use_container_width=True)
    logout_btn = st.button("🔒 Logout", use_container_width=True)

    # st.markdown("---")
    # st.subheader("📄 Recent Records")

    # try:
    #     df_preview = pd.read_csv(ATTENDANCE_FILE).tail(6)
    # except Exception:
    #     df_preview = pd.DataFrame(columns=["Name", "Date", "Time", "Action"])

    # st.dataframe(df_preview, use_container_width=True, height=200)

# ================== ATTENDANCE MARKER ==================
def mark_attendance(name, action):
    with open(ATTENDANCE_FILE, "a") as f:
        now = datetime.now()
        f.write(f"\n{name},{now.strftime('%Y-%m-%d')},{now.strftime('%H:%M:%S')},{action}")

# ================== FACE DETECTION ==================
def detect_face(action):
    cap = cv2.VideoCapture(0)
    start_time = time.time()

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        h, w, _ = frame.shape
        box_x1, box_y1 = int(w / 3.5), int(h / 5)
        box_x2, box_y2 = int(w / 1.5), int(h / 1.5)

        # --- Draw scanning grid overlay ---
        overlay = frame.copy()
        color = (0, 255, 0)
        for i in range(box_x1, box_x2, 40):
            cv2.line(overlay, (i, box_y1), (i, box_y2), color, 1)
        for j in range(box_y1, box_y2, 40):
            cv2.line(overlay, (box_x1, j), (box_x2, j), color, 1)

        alpha = 0.25
        frame = cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0)

        # --- Moving scanning laser line ---
        scan_y = int(box_y1 + ((time.time() * 200) % (box_y2 - box_y1)))
        cv2.line(frame, (box_x1, scan_y), (box_x2, scan_y), (0, 255, 0), 2)

        # --- Scanning animation for 3 seconds ---
        if time.time() - start_time < 3:
            cv2.putText(frame, "SCANNING FACE...", (box_x1, box_y2 + 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
            stframe.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), channels="RGB")
            continue

        # --- Face Recognition Logic ---
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
        faces = face_recognition.face_locations(rgb_small)
        encodings = face_recognition.face_encodings(rgb_small, faces)

        name = "Unknown"
        for encodeFace, faceLoc in zip(encodings, faces):
            matches = face_recognition.compare_faces(known_encodings, encodeFace)
            faceDist = face_recognition.face_distance(known_encodings, encodeFace)
            best_match = np.argmin(faceDist)
            if matches[best_match]:
                name = known_names[best_match]

        # --- Final Response ---
        if name != "Unknown":
            mark_attendance(name, action)
            message = f"✅ {'Welcome' if action == 'Login' else 'Goodbye'}, {name} 👋"
        else:
            message = "🚫 User not found"

        st.success(message)
        cap.release()
        break

# ================== BUTTON ACTIONS ==================
if login_btn:
    detect_face("Login")

elif logout_btn:
    detect_face("Logout")

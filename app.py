# import cv2
# import numpy as np
# import face_recognition
# import os
# from datetime import datetime

# # ================================
# # STEP 1: Load Images from Folder
# # ================================
# path = 'ImagesAttendance'
# images = []
# classNames = []
# myList = os.listdir(path)
# print("Detected images:", myList)

# for cl in myList:
#     curImg = cv2.imread(f'{path}/{cl}')
#     images.append(curImg)
#     classNames.append(os.path.splitext(cl)[0])
# print("Class names:", classNames)


# # ================================
# # STEP 2: Encode Known Faces
# # ================================
# def findEncodings(images):
#     encodeList = []
#     for img in images:
#         img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
#         encode = face_recognition.face_encodings(img)[0]
#         encodeList.append(encode)
#     return encodeList


# # ================================
# # STEP 3: Mark Attendance
# # ================================
# def markAttendance(name):
#     # Create file if it doesn't exist
#     if not os.path.exists('Attendance.csv'):
#         with open('Attendance.csv', 'w') as f:
#             f.write('Name,Date,Time')

#     with open('Attendance.csv', 'r+') as f:
#         myDataList = f.readlines()
#         nameList = []
#         for line in myDataList[1:]:  # Skip header
#             entry = line.strip().split(',')
#             if len(entry) > 1:
#                 nameList.append(entry[0])

#         if name not in nameList:
#             now = datetime.now()
#             dateStr = now.strftime('%Y-%m-%d')
#             timeStr = now.strftime('%H:%M:%S')
#             f.writelines(f'\n{name},{dateStr},{timeStr}')
#             print(f'Attendance marked for {name} at {timeStr} on {dateStr}')


# # ================================
# # STEP 4: Encode and Start Webcam
# # ================================
# print("Encoding started...")
# encodeListKnown = findEncodings(images)
# print("Encoding Complete ✅")

# cap = cv2.VideoCapture(0)

# while True:
#     success, img = cap.read()
#     if not success:
#         print("Failed to access webcam!")
#         break

#     imgS = cv2.resize(img, (0, 0), None, 0.25, 0.25)
#     imgS = cv2.cvtColor(imgS, cv2.COLOR_BGR2RGB)

#     facesCurFrame = face_recognition.face_locations(imgS)
#     encodesCurFrame = face_recognition.face_encodings(imgS, facesCurFrame)

#     for encodeFace, faceLoc in zip(encodesCurFrame, facesCurFrame):
#         matches = face_recognition.compare_faces(encodeListKnown, encodeFace)
#         faceDis = face_recognition.face_distance(encodeListKnown, encodeFace)
#         matchIndex = np.argmin(faceDis)

#         if matches[matchIndex]:
#             name = classNames[matchIndex].upper()
#             y1, x2, y2, x1 = faceLoc
#             y1, x2, y2, x1 = y1 * 4, x2 * 4, y2 * 4, x1 * 4

#             cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
#             cv2.rectangle(img, (x1, y2 - 35), (x2, y2), (0, 255, 0), cv2.FILLED)
#             cv2.putText(img, name, (x1 + 6, y2 - 6),
#                         cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
#             markAttendance(name)

#     cv2.imshow('Webcam', cv2.resize(img, (960, 720)))
#     if cv2.waitKey(1) & 0xFF == ord('q'):
#         break

# cap.release()
# cv2.destroyAllWindows()


import streamlit as st
import cv2
import numpy as np
import face_recognition
import os
from datetime import datetime
import pandas as pd
from PIL import Image

# ================================
# PAGE CONFIG
# ================================
st.set_page_config(page_title="Face Recognition Attendance", layout="wide")
st.title("📸 Face Recognition Attendance System")

# ================================
# LOAD IMAGES AND ENCODE FACES
# ================================
path = 'ImagesAttendance'
images = []
classNames = []

myList = os.listdir(path)
st.sidebar.write("Detected Images:", myList)

for cl in myList:
    curImg = cv2.imread(f'{path}/{cl}')
    images.append(curImg)
    classNames.append(os.path.splitext(cl)[0])

st.sidebar.write("Class Names:", classNames)

def findEncodings(images):
    encodeList = []
    for img in images:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        encode = face_recognition.face_encodings(img)[0]
        encodeList.append(encode)
    return encodeList

st.sidebar.info("Encoding faces...")
encodeListKnown = findEncodings(images)
st.sidebar.success("Encoding complete ✅")

# ================================
# MARK ATTENDANCE
# ================================
def markAttendance(name, img=None):
    if not os.path.exists('Attendance.csv'):
        df = pd.DataFrame(columns=['Name', 'Date', 'Time'])
        df.to_csv('Attendance.csv', index=False)

    now = datetime.now()
    dateStr = now.strftime('%Y-%m-%d')
    timeStr = now.strftime('%H:%M:%S')

    df = pd.read_csv('Attendance.csv')
    df = df.append({'Name': name, 'Date': dateStr, 'Time': timeStr}, ignore_index=True)
    df.to_csv('Attendance.csv', index=False)

    # Save snapshot
    if img is not None:
        if not os.path.exists('AttendanceSnapshots'):
            os.makedirs('AttendanceSnapshots')
        filename = f'AttendanceSnapshots/{name}_{dateStr}_{timeStr.replace(":", "-")}.jpg'
        cv2.imwrite(filename, img)

# ================================
# STREAMLIT UI
# ================================
stframe = st.empty()  # For webcam feed
attendance_table = st.empty()  # For attendance DataFrame

cap = cv2.VideoCapture(0)

while True:
    success, img = cap.read()
    if not success:
        st.error("⚠️ Could not access webcam")
        break

    imgS = cv2.resize(img, (0, 0), None, 0.25, 0.25)
    imgS = cv2.cvtColor(imgS, cv2.COLOR_BGR2RGB)

    facesCurFrame = face_recognition.face_locations(imgS)
    encodesCurFrame = face_recognition.face_encodings(imgS, facesCurFrame)

    for encodeFace, faceLoc in zip(encodesCurFrame, facesCurFrame):
        matches = face_recognition.compare_faces(encodeListKnown, encodeFace, tolerance=0.5)
        faceDis = face_recognition.face_distance(encodeListKnown, encodeFace)
        matchIndex = np.argmin(faceDis)

        if matches[matchIndex]:
            name = classNames[matchIndex].upper()
            y1, x2, y2, x1 = faceLoc
            y1, x2, y2, x1 = y1 * 4, x2 * 4, y2 * 4, x1 * 4

            cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.rectangle(img, (x1, y2 - 35), (x2, y2), (0, 255, 0), cv2.FILLED)
            cv2.putText(img, name, (x1 + 6, y2 - 6),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

            # Save snapshot & mark attendance
            face_crop = img[y1:y2, x1:x2]
            markAttendance(name, face_crop)

    # Convert BGR to RGB for Streamlit
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    stframe.image(img, channels="RGB", use_column_width=True)

    # Display attendance table
    df_attendance = pd.read_csv('Attendance.csv')
    attendance_table.dataframe(df_attendance)

    # Stop Streamlit loop gracefully
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

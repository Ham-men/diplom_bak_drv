#код с гитхаба https://github.com/spmallick/learnopencv/blob/master/Driver-Drowsiness-detection-using-Mediapipe-in-Python/Blog-Code-Demo.ipynb
#ЧТО делает:
#анализ закрытия глаз. лучше работает. буду использовать для основного диплома
import cv2
import numpy as np
import matplotlib.pyplot as plt
import mediapipe as mp

mp_holistic = mp.solutions.holistic
holistic = mp_holistic.Holistic(min_detection_confidence=0.5, min_tracking_confidence=0.5)

mp_facemesh = mp.solutions.face_mesh
mp_drawing  = mp.solutions.drawing_utils
denormalize_coordinates = mp_drawing._normalized_to_pixel_coordinates
# The chosen 12 points:   P1,  P2,  P3,  P4,  P5,  P6
chosen_left_eye_idxs  = [362, 385, 387, 263, 373, 380]
chosen_right_eye_idxs = [33,  160, 158, 133, 153, 144]


# Landmark points corresponding to left eye
all_left_eye_idxs = list(mp_facemesh.FACEMESH_LEFT_EYE)
all_left_eye_idxs = set(np.ravel(all_left_eye_idxs)) # flatten and remove duplicates
#print("Left eye landmarks:", all_left_eye_idxs)

# Landmark points corresponding to right eye
all_right_eye_idxs = list(mp_facemesh.FACEMESH_RIGHT_EYE)
all_right_eye_idxs = set(np.ravel(all_right_eye_idxs)) # flatten and remove duplicates
#print("Right eye landmarks:", all_right_eye_idxs)

# Combined for plotting use - Landmark points for both eye
all_idxs = all_left_eye_idxs.union(all_right_eye_idxs)
all_chosen_idxs = chosen_left_eye_idxs + chosen_right_eye_idxs


def plot(
    *,
        imgH, imgW,
    img_dt,
    img_eye_lmks=None,
    img_eye_lmks_chosen=None,
    face_landmarks=None,
    ts_thickness=1,
    ts_circle_radius=2,
    lmk_circle_radius=3,
    name="1",
):
    # For plotting Face Tessellation
    image_drawing_tool = img_dt

     # For plotting all eye landmarks
    image_eye_lmks = img_dt.copy() if img_eye_lmks is None else img_eye_lmks

    # For plotting chosen eye landmarks
    img_eye_lmks_chosen = img_dt.copy() if img_eye_lmks_chosen is None else img_eye_lmks_chosen

    # Initializing drawing utilities for plotting face mesh tessellation
    connections_drawing_spec = mp_drawing.DrawingSpec(
        thickness=ts_thickness, circle_radius=ts_circle_radius, color=(255, 255, 255)
    )

    # Draw landmarks on face using the drawing utilities.
    mp_drawing.draw_landmarks(
        image=image_drawing_tool,
        landmark_list=face_landmarks,
        connections=mp_facemesh.FACEMESH_TESSELATION,
        landmark_drawing_spec=None,
        connection_drawing_spec=connections_drawing_spec,
    )

    # Get the object which holds the x, y and z coordinates for each landmark
    landmarks = face_landmarks.landmark

    # Iterate over all landmarks.
    # If the landmark_idx is present in either all_idxs or all_chosen_idxs,
    # get the denormalized coordinates and plot circles at those coordinates.

    for landmark_idx, landmark in enumerate(landmarks):
        if landmark_idx in all_idxs:
            pred_cord = denormalize_coordinates(landmark.x, landmark.y, imgW, imgH)
            cv2.circle(image_eye_lmks, pred_cord, lmk_circle_radius, (255, 255, 255), -1)

        if landmark_idx in all_chosen_idxs:
            pred_cord = denormalize_coordinates(landmark.x, landmark.y, imgW, imgH)
            cv2.circle(img_eye_lmks_chosen, pred_cord, lmk_circle_radius, (255, 255, 255), -1)

    return

def distance(point_1, point_2):
    """Calculate l2-norm between two points"""
    dist = sum([(i - j) ** 2 for i, j in zip(point_1, point_2)]) ** 0.5
    return dist

def get_ear(landmarks, refer_idxs, frame_width, frame_height):

    try:
        # Compute the euclidean distance between the horizontal
        coords_points = []
        for i in refer_idxs:
            lm = landmarks[i]
            coord = denormalize_coordinates(lm.x, lm.y, frame_width, frame_height)
            coords_points.append(coord)

        # Eye landmark (x, y)-coordinates
        P2_P6 = distance(coords_points[1], coords_points[5])
        P3_P5 = distance(coords_points[2], coords_points[4])
        P1_P4 = distance(coords_points[0], coords_points[3])

        # Compute the eye aspect ratio
        ear = (P2_P6 + P3_P5) / (2.0 * P1_P4)

    except:
        ear = 0.0
        coords_points = None

    return ear, coords_points



def calculate_avg_ear(landmarks, left_eye_idxs, right_eye_idxs, image_w, image_h):
    # Calculate Eye aspect ratio
    left_ear,  _ = get_ear(landmarks, left_eye_idxs,  image_w, image_h)
    right_ear, _ = get_ear(landmarks, right_eye_idxs, image_w, image_h)

    Avg_EAR = (left_ear + right_ear) / 2
    return Avg_EAR


def analis_eye_main(image2):
    imgH, imgW, _ = image2.shape
    image = np.ascontiguousarray(image2)
    output = image.copy()
    EAR = 1
    pitch3 = 0

    with mp_facemesh.FaceMesh(
        static_image_mode=True,
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
    ) as face_mesh:
        results = face_mesh.process(image)

    if not results.multi_face_landmarks:
        return 0, 0, 0, image2

    for face_landmarks in results.multi_face_landmarks:
        landmarks = face_landmarks.landmark
        pitch3 = landmarks[37].z * imgW

        EAR = calculate_avg_ear(landmarks, chosen_left_eye_idxs, chosen_right_eye_idxs, imgW, imgH)

        mp_drawing.draw_landmarks(
            image=output,
            landmark_list=face_landmarks,
            connections=mp_facemesh.FACEMESH_TESSELATION,
            landmark_drawing_spec=None,
            connection_drawing_spec=mp_drawing.DrawingSpec(
                color=(80, 180, 40), thickness=1, circle_radius=1
            ),
        )

    return EAR, 1, pitch3, output





import time
#открытие рта. работает
def detect_yawn(frame):
    #start_time = None
    yawn_detected = 0
    imgH, imgW, _ = frame.shape
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = holistic.process(frame_rgb)
    with mp_facemesh.FaceMesh( #можно сократить
    static_image_mode=True,        # Default=False
    max_num_faces=1,               # Default=1
    refine_landmarks=False,        # Default=False
    min_detection_confidence=0.5,  # Default=0.5
    min_tracking_confidence= 0.5,  # Default=0.5
    ) as face_mesh:
        results2 = face_mesh.process(frame_rgb)
    #
    if results.pose_landmarks:
        if results2.multi_face_landmarks:
            for face_id, face_landmarks in enumerate(results2.multi_face_landmarks):
                _ = plot(imgH=imgH, imgW=imgW,img_dt=frame.copy(), face_landmarks=face_landmarks)
                #pitch2 = face_landmarks.landmark[37].y*imgH
                rot1 = face_landmarks.landmark[14].y*imgH
                rot2 = face_landmarks.landmark[12].y*imgH
                mp_drawing.draw_landmarks(
                    image=frame,
                    landmark_list=face_landmarks,
                    connections=mp_facemesh.FACEMESH_TESSELATION,
                    landmark_drawing_spec=None,
                    connection_drawing_spec=mp_drawing.DrawingSpec(
                        color=(80, 180, 40), thickness=1, circle_radius=1
                    ),
                )
            mouth_openness = rot1-rot2
            #print(mouth_openness)
            if mouth_openness > 25:  # высота открытия рта
                yawn_detected = 1
                #print("open")

        else:
            mouth_openness=0
            yawn_detected=0
            #print("close")
    else:
        mouth_openness=0
        yawn_detected=0
    return yawn_detected, mouth_openness



"""
#старая
def detect_yawn(frame,start_time,yawn_detected):


    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = holistic.process(frame_rgb)

    if results.pose_landmarks:
        mouth_openness = results.pose_landmarks.landmark[12].y - results.pose_landmarks.landmark[14].y
        print("rot = ",mouth_openness)
        if mouth_openness > 0.1:  # You may need to adjust this threshold based on your observations
            if start_time is None:
                start_time = time.time()
            else:
                if time.time() - start_time > 2:
                    yawn_detected = 1

        else:
            start_time = None


    return yawn_detected
"""

import cv2
import mediapipe as mp
import numpy as np


# ---------------- Angle Function ---------------- #
def calculate_angle(a, b, c):
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)

    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
    angle = np.abs(radians * 180.0 / np.pi)

    if angle > 180.0:
        angle = 360 - angle

    return angle


# ================= MAIN FUNCTION (IMPORTANT FOR MENU) ================= #
def run():

    mp_pose = mp.solutions.pose
    mp_drawing = mp.solutions.drawing_utils

    cap = cv2.VideoCapture(0)

    counter = 0
    stage = None

    UP_THRESHOLD = 160
    DOWN_THRESHOLD = 110

    cooldown = 0

    window_name = "Squat Counter (Optimized)"
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    cv2.setWindowProperty(window_name, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

    with mp_pose.Pose(
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    ) as pose:

        while cap.isOpened():

            ret, frame = cap.read()
            if not ret:
                break

            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image.flags.writeable = False

            results = pose.process(image)

            image.flags.writeable = True
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

            h, w, _ = image.shape

            try:
                if results.pose_landmarks:

                    landmarks = results.pose_landmarks.landmark

                    hip = [
                        landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].x,
                        landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].y
                    ]
                    knee = [
                        landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].x,
                        landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].y
                    ]
                    ankle = [
                        landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].x,
                        landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].y
                    ]

                    angle = calculate_angle(hip, knee, ankle)

                    knee_px = tuple(np.multiply(knee, [w, h]).astype(int))

                    cv2.putText(
                        image,
                        str(int(angle)),
                        knee_px,
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (255, 255, 255),
                        2
                    )

                    # ---------------- REP LOGIC ---------------- #
                    if cooldown > 0:
                        cooldown -= 1

                    if angle > UP_THRESHOLD:
                        stage = "up"

                    if angle < DOWN_THRESHOLD and stage == "up" and cooldown == 0:
                        stage = "down"
                        counter += 1
                        cooldown = 15

            except:
                pass

            # ---------------- UI ---------------- #
            cv2.rectangle(image, (0, 0), (w, 90), (245, 117, 16), -1)

            cv2.putText(image, "REPS", (10, 25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
            cv2.putText(image, str(counter), (10, 75),
                        cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 3)

            cv2.putText(image, "STAGE", (120, 25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)

            stage_text = stage if stage else "-"
            cv2.putText(image, stage_text, (120, 75),
                        cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 3)

            if results.pose_landmarks:
                mp_drawing.draw_landmarks(
                    image,
                    results.pose_landmarks,
                    mp_pose.POSE_CONNECTIONS
                )

            cv2.imshow(window_name, image)

            # ESC / Q exit support (important for GUI + threading)
            key = cv2.waitKey(10) & 0xFF
            if key == ord('q') or key == 27:
                break

    cap.release()
    cv2.destroyAllWindows()
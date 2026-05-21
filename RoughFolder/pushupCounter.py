import cv2
import mediapipe as mp
import numpy as np


# ---------------- Angle Function ---------------- #
def calculate_angle(x, y, z):
    x = np.array(x)
    y = np.array(y)
    z = np.array(z)

    radians = np.arctan2(z[1] - y[1], z[0] - y[0]) - np.arctan2(x[1] - y[1], x[0] - y[0])
    angle = np.abs(radians * 180.0 / np.pi)

    if angle > 180.0:
        angle = 360 - angle

    return angle


# ================= MAIN FUNCTION (FOR MENU SYSTEM) ================= #
def run():

    cap = cv2.VideoCapture(0)

    counter = 0
    stage = None

    mp_pose = mp.solutions.pose
    mp_drawing = mp.solutions.drawing_utils

    window_name = "Personal Trainer Feed"
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    cv2.setWindowProperty(window_name, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

    with mp_pose.Pose(min_detection_confidence=0.5,
                      min_tracking_confidence=0.5) as pose:

        while cap.isOpened():

            ret, frame = cap.read()

            if not ret:
                print("Failed to grab frame or video ended.")
                break

            # Convert to RGB
            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image.flags.writeable = False

            # Pose detection
            results = pose.process(image)

            # Convert back to BGR
            image.flags.writeable = True
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

            try:
                if results.pose_landmarks:

                    landmarks = results.pose_landmarks.landmark

                    shoulder = [
                        landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x,
                        landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y
                    ]

                    elbow = [
                        landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].x,
                        landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].y
                    ]

                    wrist = [
                        landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].x,
                        landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].y
                    ]

                    angle = calculate_angle(shoulder, elbow, wrist)

                    # Show angle on elbow
                    h, w, _ = image.shape
                    cv2.putText(
                        image,
                        str(int(angle)),
                        tuple(np.multiply(elbow, [w, h]).astype(int)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.5,
                        (255, 255, 255),
                        2,
                        cv2.LINE_AA
                    )

                    # ---------------- PUSHUP LOGIC ---------------- #
                    if angle <= 90:
                        stage = "down"

                    if angle >= 160 and stage == 'down':
                        stage = "up"
                        counter += 1
                        print(f"Pushups: {counter}")

            except:
                pass

            # ---------------- UI BOX ---------------- #
            cv2.rectangle(image, (0, 0), (300, 80), (245, 117, 16), -1)

            cv2.putText(image, 'REPS', (15, 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)

            cv2.putText(image, str(counter), (15, 65),
                        cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 2)

            cv2.putText(image, 'STAGE', (120, 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)

            display_stage = stage if stage else "-"
            cv2.putText(image, display_stage, (120, 65),
                        cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 2)

            # Draw landmarks
            if results.pose_landmarks:
                mp_drawing.draw_landmarks(
                    image,
                    results.pose_landmarks,
                    mp_pose.POSE_CONNECTIONS,
                    mp_drawing.DrawingSpec(color=(245, 117, 66), thickness=2, circle_radius=2),
                    mp_drawing.DrawingSpec(color=(245, 66, 230), thickness=2, circle_radius=2)
                )

            cv2.imshow(window_name, image)

            # ESC / Q exit (important for GUI + threading)
            key = cv2.waitKey(10) & 0xFF
            if key == ord('q') or key == 27:
                break

    cap.release()
    cv2.destroyAllWindows()
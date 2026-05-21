import cv2
import mediapipe as mp
import time

# Drawing Utility
mpDraw = mp.solutions.drawing_utils

# MediaPipe Pose
mpPose = mp.solutions.pose

pose = mpPose.Pose(
    static_image_mode=False,
    model_complexity=1,
    smooth_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# Webcam
cap = cv2.VideoCapture(0)

# Check camera
if not cap.isOpened():
    print("Cannot access webcam.")
    exit()

pTime = 0

while True:

    success, frame = cap.read()

    if not success or frame is None:
        print("Failed to read frame.")
        break

    # Convert BGR to RGB
    imgRGB = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Process frame
    results = pose.process(imgRGB)

    # Check if body detected
    if results.pose_landmarks:

        # Draw skeleton
        mpDraw.draw_landmarks(
            frame,
            results.pose_landmarks,
            mpPose.POSE_CONNECTIONS
        )

        # Loop through landmarks
        for id, lm in enumerate(results.pose_landmarks.landmark):

            h, w, c = frame.shape

            cx, cy = int(lm.x * w), int(lm.y * h)

            print(id, cx, cy)

            # Draw landmark point
            cv2.circle(
                frame,
                (cx, cy),
                5,
                (255, 0, 0),
                cv2.FILLED
            )

    # FPS Calculation
    cTime = time.time()

    fps = 1 / (cTime - pTime) if (cTime - pTime) != 0 else 0

    pTime = cTime

    # Show FPS
    cv2.putText(
        frame,
        f'FPS: {int(fps)}',
        (70, 50),
        cv2.FONT_HERSHEY_PLAIN,
        3,
        (255, 0, 0),
        3
    )

    cv2.imshow("Pose Estimation", frame)

    # Exit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()
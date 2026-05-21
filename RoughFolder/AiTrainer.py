import cv2
import numpy as np
import time
import PoseEstimation as pe

# Video Source
cap = cv2.VideoCapture(0)

# Check camera
if not cap.isOpened():
    print("Cannot access webcam/video.")
    exit()

# Pose Detector
detector = pe.PoseDetector()

# Curl Counter
count = 0

# Direction
dir = 0

# Previous Time
pTime = 0

while True:

    success, img = cap.read()

    if not success or img is None:
        print("Video ended or failed.")
        break

    # Resize image
    img = cv2.resize(img, (1280, 720))

    # Detect pose
    img = detector.findPose(img, draw=False)

    # Get landmarks
    lmList = detector.findPosition(img, draw=False)

    # Check landmarks detected
    if len(lmList) != 0:

        # Right Arm Angle
        angle = detector.findAngle(img, 12, 14, 16)

        # Convert angle to percentage
        per = np.interp(angle, (210, 310), (0, 100))

        # Convert angle to bar position
        bar = np.interp(angle, (220, 310), (650, 100))

        # Default color
        color = (255, 0, 255)

        # Curl completed
        if per >= 100:

            color = (0, 255, 0)

            if dir == 0:
                count += 0.5
                dir = 1

        # Curl returned
        if per <= 0:

            color = (0, 255, 0)

            if dir == 1:
                count += 0.5
                dir = 0

        print("Reps:", count)

        # Draw progress bar
        cv2.rectangle(img, (1100, 100), (1175, 650), color, 3)

        cv2.rectangle(
            img,
            (1100, int(bar)),
            (1175, 650),
            color,
            cv2.FILLED
        )

        # Percentage text
        cv2.putText(
            img,
            f'{int(per)} %',
            (1080, 75),
            cv2.FONT_HERSHEY_PLAIN,
            4,
            color,
            4
        )

        # Draw counter box
        cv2.rectangle(
            img,
            (0, 450),
            (250, 720),
            (0, 255, 0),
            cv2.FILLED
        )

        # Show count
        cv2.putText(
            img,
            str(int(count)),
            (45, 670),
            cv2.FONT_HERSHEY_PLAIN,
            15,
            (255, 0, 0),
            25
        )

    # FPS Calculation
    cTime = time.time()

    fps = 1 / (cTime - pTime) if (cTime - pTime) != 0 else 0

    pTime = cTime

    # Display FPS
    cv2.putText(
        img,
        f'FPS: {int(fps)}',
        (50, 100),
        cv2.FONT_HERSHEY_PLAIN,
        5,
        (255, 0, 0),
        5
    )

    # Show image
    cv2.imshow("AI Trainer", img)

    # Exit on q
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()
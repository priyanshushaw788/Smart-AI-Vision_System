import cv2
import time
from RoughFolder import PoseEstimation as pe

# Video Source
cap = cv2.VideoCapture(0)

# Check webcam/video
if not cap.isOpened():
    print("Cannot access camera/video.")
    exit()

# Previous time
pTime = 0

# Pose Detector
detector = pe.PoseDetector()

while True:

    success, img = cap.read()

    # Check frame
    if not success or img is None:
        print("Video ended or failed.")
        break

    # Detect pose
    img = detector.findPose(img)

    # Get landmark positions
    lmList = detector.findPosition(img, draw=False)

    # Check landmarks exist
    if len(lmList) != 0:

        # Print Right Elbow coordinates
        print(lmList[14])

        # Draw red circle on Right Elbow
        cv2.circle(
            img,
            (lmList[14][1], lmList[14][2]),
            15,
            (0, 0, 255),
            cv2.FILLED
        )

    # FPS Calculation
    cTime = time.time()

    fps = 1 / (cTime - pTime) if (cTime - pTime) != 0 else 0

    pTime = cTime

    # Display FPS
    cv2.putText(
        img,
        f'FPS: {int(fps)}',
        (70, 50),
        cv2.FONT_HERSHEY_PLAIN,
        3,
        (255, 0, 0),
        3
    )

    # Show output
    cv2.imshow("Pose Estimation Sample", img)

    # Exit on q
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()
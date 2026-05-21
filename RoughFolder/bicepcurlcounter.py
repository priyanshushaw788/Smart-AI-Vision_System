import cv2
import numpy as np
import time
import PoseEstimation as pe


# ================= MAIN FUNCTION (FOR MENU SYSTEM) ================= #
def run():

    # -----------------------------
    # CAMERA
    # -----------------------------
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Cannot access webcam.")
        return

    # -----------------------------
    # POSE DETECTOR
    # -----------------------------
    detector = pe.PoseDetector()

    # -----------------------------
    # COUNTERS
    # -----------------------------
    count = 0
    direction = 0   # 0 = down, 1 = up
    pTime = 0
    smooth_per = 0

    # -----------------------------
    # FULLSCREEN WINDOW SETUP
    # -----------------------------
    window_name = "AI Barbell Curl Trainer (Fixed)"
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    cv2.setWindowProperty(window_name, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

    # -----------------------------
    # MAIN LOOP
    # -----------------------------
    while True:

        success, img = cap.read()
        if not success:
            break

        img = cv2.resize(img, (1280, 720))
        img = detector.findPose(img, draw=False)
        lmList = detector.findPosition(img, draw=False)

        if len(lmList) != 0:

            # -----------------------------
            # ANGLES
            # -----------------------------
            right_angle = detector.findAngle(img, 12, 14, 16)
            left_angle = detector.findAngle(img, 11, 13, 15)

            # -----------------------------
            # NORMALIZATION
            # -----------------------------
            right_per = np.interp(right_angle, (60, 160), (100, 0))
            left_per = np.interp(left_angle, (60, 160), (100, 0))

            per = (right_per + left_per) / 2

            # -----------------------------
            # SMOOTHING
            # -----------------------------
            smooth_per = 0.8 * smooth_per + 0.2 * per

            # -----------------------------
            # PROGRESS BAR
            # -----------------------------
            bar = np.interp(smooth_per, (0, 100), (650, 100))

            color = (255, 0, 255)

            # -----------------------------
            # REP COUNT LOGIC
            # -----------------------------
            if smooth_per >= 95:
                color = (0, 255, 0)
                if direction == 0:
                    count += 0.5
                    direction = 1

            if smooth_per <= 5:
                color = (0, 255, 0)
                if direction == 1:
                    count += 0.5
                    direction = 0

            # -----------------------------
            # PROGRESS BAR UI
            # -----------------------------
            cv2.rectangle(img, (1100, 100), (1175, 650), color, 3)
            cv2.rectangle(img, (1100, int(bar)), (1175, 650), color, cv2.FILLED)

            cv2.putText(
                img,
                f'{int(smooth_per)} %',
                (1080, 75),
                cv2.FONT_HERSHEY_PLAIN,
                4,
                color,
                4
            )

            # -----------------------------
            # REP COUNT UI
            # -----------------------------
            cv2.rectangle(img, (0, 450), (250, 720), (0, 255, 0), cv2.FILLED)

            cv2.putText(
                img,
                str(int(count)),
                (45, 670),
                cv2.FONT_HERSHEY_PLAIN,
                15,
                (255, 0, 0),
                25
            )

        # -----------------------------
        # FPS CALCULATION
        # -----------------------------
        cTime = time.time()
        fps = 1 / (cTime - pTime) if (cTime - pTime) > 0 else 0
        pTime = cTime

        cv2.putText(
            img,
            f'FPS: {int(fps)}',
            (50, 100),
            cv2.FONT_HERSHEY_PLAIN,
            5,
            (255, 0, 0),
            5
        )

        # -----------------------------
        # DISPLAY FULLSCREEN
        # -----------------------------
        cv2.imshow(window_name, img)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or key == 27:
            break

    cap.release()
    cv2.destroyAllWindows()
import cv2
import mediapipe as mp
import time
import math


class PoseDetector:
    """
    Pose Detector using MediaPipe
    """

    def __init__(
            self,
            image_mode=False,
            smooth=True,
            detection_conf=0.5,
            track_conf=0.5
    ):

        self.image_mode = image_mode
        self.smooth = smooth
        self.detection_conf = detection_conf
        self.track_conf = track_conf

        # Drawing utility
        self.mpDraw = mp.solutions.drawing_utils

        # MediaPipe Pose
        self.mpPose = mp.solutions.pose

        self.pose = self.mpPose.Pose(
            static_image_mode=self.image_mode,
            smooth_landmarks=self.smooth,
            min_detection_confidence=self.detection_conf,
            min_tracking_confidence=self.track_conf
        )

    def findPose(self, frame, draw=True):

        imgRGB = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        self.results = self.pose.process(imgRGB)

        if self.results.pose_landmarks:

            if draw:
                self.mpDraw.draw_landmarks(
                    frame,
                    self.results.pose_landmarks,
                    self.mpPose.POSE_CONNECTIONS
                )

        return frame

    def findPosition(self, frame, draw=True):

        self.landmarks_list = []

        if self.results.pose_landmarks:

            for id, lm in enumerate(self.results.pose_landmarks.landmark):

                h, w, c = frame.shape

                cx, cy = int(lm.x * w), int(lm.y * h)

                self.landmarks_list.append([id, cx, cy])

                if draw:
                    cv2.circle(
                        frame,
                        (cx, cy),
                        5,
                        (255, 0, 0),
                        cv2.FILLED
                    )

        return self.landmarks_list

    def findAngle(self, frame, p1, p2, p3, draw=True):

        # Safety check
        if len(self.landmarks_list) == 0:
            return 0

        # Get landmark coordinates
        x1, y1 = self.landmarks_list[p1][1:]
        x2, y2 = self.landmarks_list[p2][1:]
        x3, y3 = self.landmarks_list[p3][1:]

        # Calculate angle
        angle = math.degrees(
            math.atan2(y3 - y2, x3 - x2) -
            math.atan2(y1 - y2, x1 - x2)
        )

        # Convert negative angle to positive
        if angle < 0:
            angle += 360

        # Draw angle visualization
        if draw:

            cv2.line(frame, (x1, y1), (x2, y2), (255, 255, 255), 3)
            cv2.line(frame, (x3, y3), (x2, y2), (255, 255, 255), 3)

            # Draw points
            for x, y in [(x1, y1), (x2, y2), (x3, y3)]:

                cv2.circle(frame, (x, y), 10, (0, 0, 255), cv2.FILLED)
                cv2.circle(frame, (x, y), 15, (0, 0, 255), 2)

            # Show angle
            cv2.putText(
                frame,
                str(int(angle)),
                (x2 - 50, y2 + 50),
                cv2.FONT_HERSHEY_PLAIN,
                2,
                (0, 0, 255),
                2
            )

        return angle


def main():

    # Webcam
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Cannot access webcam.")
        return

    pTime = 0

    detector = PoseDetector()

    while True:

        success, frame = cap.read()

        if not success or frame is None:
            print("Failed to read frame.")
            break

        # Detect pose
        frame = detector.findPose(frame)

        # Get landmark positions
        lmList = detector.findPosition(frame, draw=False)

        if len(lmList) != 0:

            # Example:
            # Right Arm Angle
            angle = detector.findAngle(
                frame,
                12,  # Shoulder
                14,  # Elbow
                16   # Wrist
            )

            print("Angle:", angle)

        # FPS
        cTime = time.time()

        fps = 1 / (cTime - pTime) if (cTime - pTime) != 0 else 0

        pTime = cTime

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

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
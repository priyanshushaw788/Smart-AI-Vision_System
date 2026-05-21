from flask import Flask, render_template, Response, jsonify
from flask_cors import CORS
import cv2
import mediapipe as mp
import numpy as np
import threading
import time

app = Flask(__name__)
CORS(app)


# ==================== ANGLE CALCULATION (YOUR OPTIMIZED CODE) ====================
def calculate_angle(x, y, z):
    x = np.array(x)
    y = np.array(y)
    z = np.array(z)

    radians = np.arctan2(z[1] - y[1], z[0] - y[0]) - np.arctan2(x[1] - y[1], x[0] - y[0])
    angle = np.abs(radians * 180.0 / np.pi)

    if angle > 180.0:
        angle = 360 - angle

    return angle


# ==================== PUSHUP COUNTER (YOUR OPTIMIZED CODE ADAPTED) ====================
class PushupCounter:
    def __init__(self):
        self.count = 0
        self.stage = None
        self.mp_pose = mp.solutions.pose
        self.mp_drawing = mp.solutions.drawing_utils
        self.pose = self.mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)

    def process_frame(self, frame):
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
        results = self.pose.process(image)
        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        try:
            if results.pose_landmarks:
                landmarks = results.pose_landmarks.landmark

                shoulder = [
                    landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value].x,
                    landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value].y
                ]

                elbow = [
                    landmarks[self.mp_pose.PoseLandmark.LEFT_ELBOW.value].x,
                    landmarks[self.mp_pose.PoseLandmark.LEFT_ELBOW.value].y
                ]

                wrist = [
                    landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST.value].x,
                    landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST.value].y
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

                # ---------------- PUSHUP LOGIC (YOUR THRESHOLDS) ---------------- #
                if angle <= 90:
                    self.stage = "down"

                if angle >= 160 and self.stage == 'down':
                    self.stage = "up"
                    self.count += 1

        except:
            pass

        # ---------------- UI BOX (YOUR STYLING) ---------------- #
        cv2.rectangle(image, (0, 0), (300, 80), (245, 117, 16), -1)

        cv2.putText(image, 'REPS', (15, 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)

        cv2.putText(image, str(self.count), (15, 65),
                    cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 2)

        cv2.putText(image, 'STAGE', (120, 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)

        display_stage = self.stage if self.stage else "-"
        cv2.putText(image, display_stage, (120, 65),
                    cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 2)

        # Draw landmarks
        if results.pose_landmarks:
            self.mp_drawing.draw_landmarks(
                image,
                results.pose_landmarks,
                self.mp_pose.POSE_CONNECTIONS,
                self.mp_drawing.DrawingSpec(color=(245, 117, 66), thickness=2, circle_radius=2),
                self.mp_drawing.DrawingSpec(color=(245, 66, 230), thickness=2, circle_radius=2)
            )

        return image, self.count


# ==================== SQUAT COUNTER (SAME PATTERN AS YOUR PUSHUP) ====================
class SquatCounter:
    def __init__(self):
        self.count = 0
        self.stage = None
        self.mp_pose = mp.solutions.pose
        self.mp_drawing = mp.solutions.drawing_utils
        self.pose = self.mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)

    def process_frame(self, frame):
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
        results = self.pose.process(image)
        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        try:
            if results.pose_landmarks:
                landmarks = results.pose_landmarks.landmark

                hip = [
                    landmarks[self.mp_pose.PoseLandmark.LEFT_HIP.value].x,
                    landmarks[self.mp_pose.PoseLandmark.LEFT_HIP.value].y
                ]

                knee = [
                    landmarks[self.mp_pose.PoseLandmark.LEFT_KNEE.value].x,
                    landmarks[self.mp_pose.PoseLandmark.LEFT_KNEE.value].y
                ]

                ankle = [
                    landmarks[self.mp_pose.PoseLandmark.LEFT_ANKLE.value].x,
                    landmarks[self.mp_pose.PoseLandmark.LEFT_ANKLE.value].y
                ]

                angle = calculate_angle(hip, knee, ankle)

                # Show angle on knee
                h, w, _ = image.shape
                cv2.putText(
                    image,
                    str(int(angle)),
                    tuple(np.multiply(knee, [w, h]).astype(int)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (255, 255, 255),
                    2,
                    cv2.LINE_AA
                )

                # ---------------- SQUAT LOGIC ---------------- #
                if angle <= 90:
                    self.stage = "down"

                if angle >= 160 and self.stage == 'down':
                    self.stage = "up"
                    self.count += 1

        except:
            pass

        # ---------------- UI BOX ---------------- #
        cv2.rectangle(image, (0, 0), (300, 80), (245, 117, 16), -1)

        cv2.putText(image, 'REPS', (15, 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)

        cv2.putText(image, str(self.count), (15, 65),
                    cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 2)

        cv2.putText(image, 'STAGE', (120, 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)

        display_stage = self.stage if self.stage else "-"
        cv2.putText(image, display_stage, (120, 65),
                    cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 2)

        # Draw landmarks
        if results.pose_landmarks:
            self.mp_drawing.draw_landmarks(
                image,
                results.pose_landmarks,
                self.mp_pose.POSE_CONNECTIONS,
                self.mp_drawing.DrawingSpec(color=(245, 117, 66), thickness=2, circle_radius=2),
                self.mp_drawing.DrawingSpec(color=(245, 66, 230), thickness=2, circle_radius=2)
            )

        return image, self.count


# ==================== BICEP CURL COUNTER (SAME PATTERN) ====================
class BicepCurlCounter:
    def __init__(self):
        self.count = 0
        self.stage = None
        self.mp_pose = mp.solutions.pose
        self.mp_drawing = mp.solutions.drawing_utils
        self.pose = self.mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)

    def process_frame(self, frame):
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
        results = self.pose.process(image)
        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        try:
            if results.pose_landmarks:
                landmarks = results.pose_landmarks.landmark

                shoulder = [
                    landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value].x,
                    landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value].y
                ]

                elbow = [
                    landmarks[self.mp_pose.PoseLandmark.LEFT_ELBOW.value].x,
                    landmarks[self.mp_pose.PoseLandmark.LEFT_ELBOW.value].y
                ]

                wrist = [
                    landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST.value].x,
                    landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST.value].y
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

                # ---------------- CURL LOGIC ---------------- #
                if angle >= 140:
                    self.stage = "down"

                if angle <= 50 and self.stage == 'down':
                    self.stage = "up"
                    self.count += 1

        except:
            pass

        # ---------------- UI BOX ---------------- #
        cv2.rectangle(image, (0, 0), (300, 80), (245, 117, 16), -1)

        cv2.putText(image, 'REPS', (15, 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)

        cv2.putText(image, str(self.count), (15, 65),
                    cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 2)

        cv2.putText(image, 'STAGE', (120, 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)

        display_stage = self.stage if self.stage else "-"
        cv2.putText(image, display_stage, (120, 65),
                    cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 2)

        # Draw landmarks
        if results.pose_landmarks:
            self.mp_drawing.draw_landmarks(
                image,
                results.pose_landmarks,
                self.mp_pose.POSE_CONNECTIONS,
                self.mp_drawing.DrawingSpec(color=(245, 117, 66), thickness=2, circle_radius=2),
                self.mp_drawing.DrawingSpec(color=(245, 66, 230), thickness=2, circle_radius=2)
            )

        return image, self.count


# ==================== VIDEO STREAMING MANAGER ====================

class VideoStreamManager:
    def __init__(self):
        self.camera = cv2.VideoCapture(0)
        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.camera.set(cv2.CAP_PROP_FPS, 30)

        self.current_exercise = None
        self.counter = None
        self.lock = threading.Lock()
        self.running = True

    def set_exercise(self, exercise_type):
        with self.lock:
            if exercise_type == 'pushup':
                self.counter = PushupCounter()
            elif exercise_type == 'squat':
                self.counter = SquatCounter()
            elif exercise_type == 'bicep':
                self.counter = BicepCurlCounter()
            self.current_exercise = exercise_type

    def clear_exercise(self):
        with self.lock:
            self.counter = None
            self.current_exercise = None

    def generate_frames(self):
        while self.running:
            success, frame = self.camera.read()
            if not success:
                frame = np.zeros((480, 640, 3), dtype=np.uint8)
                cv2.putText(frame, 'Camera Error - Check Webcam', (50, 240),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
            else:
                with self.lock:
                    if self.counter:
                        frame, count = self.counter.process_frame(frame)
                    else:
                        cv2.putText(frame, 'Select an exercise to begin', (50, 240),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
                        cv2.putText(frame, 'Push-ups | Squats | Bicep Curls', (50, 280),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)

            ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
            if not ret:
                continue

            frame_bytes = buffer.tobytes()

            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

            time.sleep(0.033)


stream_manager = VideoStreamManager()


# ==================== FLASK ROUTES ====================

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/video_feed')
def video_feed():
    return Response(stream_manager.generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/start/<exercise>', methods=['POST'])
def start_exercise(exercise):
    valid = ['pushup', 'squat', 'bicep']
    if exercise in valid:
        stream_manager.set_exercise(exercise)
        return jsonify({
            'status': 'success',
            'message': f'Started {exercise} counter',
            'exercise': exercise
        })
    return jsonify({'status': 'error', 'message': 'Invalid exercise'})


@app.route('/stop', methods=['POST'])
def stop_exercise():
    stream_manager.clear_exercise()
    return jsonify({'status': 'success', 'message': 'Stopped exercise'})


@app.route('/status')
def get_status():
    with stream_manager.lock:
        if stream_manager.counter:
            return jsonify({
                'active': True,
                'exercise': stream_manager.current_exercise,
                'count': stream_manager.counter.count,
                'stage': stream_manager.counter.stage
            })
    return jsonify({'active': False})


if __name__ == '__main__':
    print("=" * 50)
    print("AI Fitness Trainer Server")
    print("=" * 50)
    print("Open your browser to: http://localhost:5000")
    print("Make sure your webcam is connected!")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
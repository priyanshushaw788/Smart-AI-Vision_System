import cv2
import time
from RoughFolder import HandTrackingModule as htm

cap = cv2.VideoCapture(0)
pTime = 0
detector = htm.HandDetector()

while True:
    success, img = cap.read()
    if not success:
        break

    img = detector.findHands(img,draw=False)
    lmList=detector.findPosition(img,draw=False)
    if len(lmList)!=0:
        print(lmList[4])
    cTime = time.time()
    fps = 1 / (cTime - pTime)
    pTime = cTime

    cv2.putText(img, f'FPS: {int(fps)}', (10, 70), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 255), 3)
    cv2.imshow("Image", img)

    # FIXED: Added 'q' key exit so the camera releases properly
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

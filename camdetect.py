import cv2
from ultralytics import YOLO

# Downloads a small pretrained nano model on first run (no training needed)
model = YOLO("yolo26n.pt")

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    raise RuntimeError("Webcam not available.")

frame_idx = 0
last_annotated = None

try:
    while True:
        ok, frame = cap.read()
        if not ok:
            continue

        frame = cv2.flip(frame, 1)
        small = cv2.resize(frame, (640, 360))

        # Run detection every 2nd frame to keep CPU temps and FPS sane
        if frame_idx % 2 == 0 or last_annotated is None:
            results = model.predict(small, imgsz=320, conf=0.45, verbose=False)
            last_annotated = results[0].plot()

        frame_idx += 1
        cv2.imshow("Webcam Detect (q to quit)", last_annotated)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
finally:
    cap.release()
    cv2.destroyAllWindows()

"""from ultralytics import YOLO
import cv2

model = YOLO("yolov8n.pt")

cap = cv2.VideoCapture(0)
while True:
    ret, frame = cap.read()
    if not ret:
        break
    r = model.predict(frame, verbose=False)[0]
    im = r.plot()
    cv2.imshow("Webcam", im)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
"""

from ultralytics import YOLO
import cv2
from collections import Counter

model = YOLO("yolov8n.pt")
cap = cv2.VideoCapture(0)

frame_count = 0
SAVE_INTERVAL = 100  # save every 100 frames

while True:
    ret, frame = cap.read()
    if not ret:
        break

    r = model.predict(frame, verbose=False)[0]
    im = r.plot()

    # ---- PER CLASS COUNT ----
    class_ids = r.boxes.cls.tolist()
    names = model.names
    detected_objects = [names[int(i)] for i in class_ids]
    object_counts = Counter(detected_objects)

    cv2.imshow("Webcam", im)

    frame_count += 1

    # ---- SAVE TIMESTAMP WISE CSV ----
    if frame_count % SAVE_INTERVAL == 0 and object_counts:
        save_csv_to_drive(object_counts)
        print("Timestamp-wise CSV uploaded to Google Drive")

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

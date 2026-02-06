from ultralytics import YOLO
import cv2
import csv
import os
from collections import Counter

# Google Drive
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# ---------------- CONFIG ----------------
SCOPES = ['https://www.googleapis.com/auth/drive.file']
CSV_FILE = "object_count.csv"
CLIENT_SECRET = "client_secrets.json"
# ---------------------------------------

# Load YOLO
model = YOLO("yolov8n.pt")

# Authenticate Google Drive (OAuth)
flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRET, SCOPES)
creds = flow.run_local_server(port=0)
drive_service = build('drive', 'v3', credentials=creds)

# Initialize CSV if not exists
if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["object", "count"])

# Load existing counts
total_counts = Counter()
with open(CSV_FILE, "r") as f:
    reader = csv.DictReader(f)
    for row in reader:
        total_counts[row["object"]] = int(row["count"])

# Webcam
cap = cv2.VideoCapture(0)

print("Started detection. Press Q to stop.")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    result = model.predict(frame, verbose=False)[0]

    # Count objects in current frame
    frame_counts = Counter()
    for cls in result.boxes.cls:
        name = model.names[int(cls)]
        frame_counts[name] += 1

    # Merge with total counts
    for obj, cnt in frame_counts.items():
        total_counts[obj] += cnt

    # Rewrite CSV (merged)
    with open(CSV_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["object", "count"])
        for obj, cnt in total_counts.items():
            writer.writerow([obj, cnt])

    print("Updated counts:", dict(total_counts))

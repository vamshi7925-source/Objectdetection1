"""from ultralytics import YOLO
import cv2
import csv
from datetime import datetime
from collections import Counter
import os
import pickle

from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.http import MediaFileUpload
from google.auth.transport.requests import Request

# ---------------- GOOGLE DRIVE AUTH (OAuth) ----------------
SCOPES = ['https://www.googleapis.com/auth/drive.file']

creds = None
if os.path.exists("token.pickle"):
    with open("token.pickle", "rb") as token:
        creds = pickle.load(token)

if not creds or not creds.valid:
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    else:
        flow = InstalledAppFlow.from_client_secrets_file(
            "client_secrets.json", SCOPES
        )
        creds = flow.run_local_server(port=0)

    with open("token.pickle", "wb") as token:
        pickle.dump(creds, token)

drive_service = build("drive", "v3", credentials=creds)

# ---------------- CSV + DRIVE SETTINGS ----------------
CSV_FILE = "object_counts.csv"
DRIVE_FILE_ID = None

def save_csv_to_drive(object_counts):
    global DRIVE_FILE_ID

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    file_exists = os.path.exists(CSV_FILE)

    # Write locally
    with open(CSV_FILE, mode="a", newline="") as f:
        writer = csv.writer(f)

        if not file_exists:
            header = ["timestamp"] + list(object_counts.keys())
            writer.writerow(header)

        row = [timestamp] + list(object_counts.values())
        writer.writerow(row)

    media = MediaFileUpload(CSV_FILE, mimetype="text/csv", resumable=True)

    # Create once
    if DRIVE_FILE_ID is None:
        file_metadata = {"name": CSV_FILE}
        file = drive_service.files().create(
            body=file_metadata,
            media_body=media,
            fields="id"
        ).execute()

        DRIVE_FILE_ID = file.get("id")
        print(f"CSV CREATED IN DRIVE | File ID: {DRIVE_FILE_ID}")

    # Update same file
    else:
        drive_service.files().update(
            fileId=DRIVE_FILE_ID,
            media_body=media
        ).execute()

        print("CSV UPDATED IN DRIVE")

# ---------------- YOLO WEBCAM ----------------
model = YOLO("yolov8n.pt")
cap = cv2.VideoCapture(0)

frame_count = 0
SAVE_INTERVAL = 100  # save every 100 frames

while True:
    ret, frame = cap.read()
    if not ret:
        break

    result = model.predict(frame, verbose=False)[0]
    annotated_frame = result.plot()

    # Count objects
    class_ids = result.boxes.cls.tolist()
    class_names = model.names
    detected_objects = [class_names[int(i)] for i in class_ids]
    object_counts = Counter(detected_objects)

    cv2.imshow("Webcam Object Detection", annotated_frame)

    frame_count += 1
    if frame_count % SAVE_INTERVAL == 0 and object_counts:
        save_csv_to_drive(object_counts)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
"""

"""from ultralytics import YOLO
import cv2
import csv
from datetime import datetime
from collections import Counter
import os
import pickle

from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.http import MediaFileUpload
from google.auth.transport.requests import Request

# ---------------- GOOGLE DRIVE LOGIN ----------------
SCOPES = ['https://www.googleapis.com/auth/drive.file']

creds = None
if os.path.exists("token.pickle"):
    with open("token.pickle", "rb") as token:
        creds = pickle.load(token)

if not creds or not creds.valid:
    flow = InstalledAppFlow.from_client_secrets_file(
        "client_secrets.json", SCOPES
    )
    creds = flow.run_local_server(port=0)

    with open("token.pickle", "wb") as token:
        pickle.dump(creds, token)

drive_service = build("drive", "v3", credentials=creds)

# ---------------- CSV SAVE ----------------
CSV_FILE = "object_count.csv"

def save_to_drive(object_counts):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(CSV_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([timestamp, dict(object_counts)])

    media = MediaFileUpload(CSV_FILE, mimetype="text/csv")
    drive_service.files().create(
        body={"name": CSV_FILE},
        media_body=media
    ).execute()

    print("Saved to Google Drive")

# ---------------- YOLO WEBCAM ----------------
model = YOLO("yolov8n.pt")
cap = cv2.VideoCapture(0)

frame_count = 0

while True:
    ret, frame = cap.read()
    if not ret:
        break

    result = model.predict(frame, verbose=False)[0]
    annotated = result.plot()

    class_ids = result.boxes.cls.tolist()
    names = model.names
    detected = [names[int(i)] for i in class_ids]
    object_counts = Counter(detected)

    cv2.imshow("Webcam", annotated)

    frame_count += 1
    if frame_count % 100 == 0 and object_counts:
        save_to_drive(object_counts)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
"""

"""from ultralytics import YOLO
import cv2
import csv
from datetime import datetime
from collections import Counter
import os
import pickle

from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.http import MediaFileUpload

# ---------------- SHOW WHERE FILE IS SAVED ----------------
BASE_DIR = os.getcwd()
CSV_FILE = os.path.join(BASE_DIR, "object_count.csv")
print("Saving CSV at:", CSV_FILE)

# ---------------- GOOGLE DRIVE LOGIN ----------------
SCOPES = ['https://www.googleapis.com/auth/drive.file']

if os.path.exists("token.pickle"):
    with open("token.pickle", "rb") as token:
        creds = pickle.load(token)
else:
    flow = InstalledAppFlow.from_client_secrets_file(
        "client_secrets.json", SCOPES
    )
    creds = flow.run_local_server(port=0)
    with open("token.pickle", "wb") as token:
        pickle.dump(creds, token)

drive_service = build("drive", "v3", credentials=creds)

# ---------------- CREATE CSV IMMEDIATELY ----------------
with open(CSV_FILE, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["timestamp", "object", "count"])

print("CSV file CREATED")

# ---------------- YOLO WEBCAM ----------------
model = YOLO("yolov8n.pt")
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    result = model.predict(frame, verbose=False)[0]
    annotated = result.plot()

    class_ids = result.boxes.cls.tolist()
    names = model.names
    detected = [names[int(i)] for i in class_ids]
    object_counts = Counter(detected)

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # WRITE EVERY TIME OBJECTS EXIST
    if object_counts:
        with open(CSV_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            for obj, count in object_counts.items():
                writer.writerow([timestamp, obj, count])

        print("Written:", dict(object_counts))

    cv2.imshow("Webcam", annotated)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()

# ---------------- UPLOAD ONCE ----------------
media = MediaFileUpload(CSV_FILE, mimetype="text/csv")
drive_service.files().create(
    body={"name": "object_count.csv"},
    media_body=media
).execute()

print("CSV UPLOADED TO GOOGLE DRIVE")"""


"""import cv2
import csv
import os
from datetime import datetime
from ultralytics import YOLO

from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
import pickle

# ---------------- CONFIG ----------------
CSV_FILE = "object_count.csv"
SCOPES = ["https://www.googleapis.com/auth/drive.file"]
CLIENT_SECRET_FILE = "client_secrets.json"
# ----------------------------------------


def get_drive_service():
    creds = None

    if os.path.exists("token.pkl"):
        with open("token.pkl", "rb") as f:
            creds = pickle.load(f)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                CLIENT_SECRET_FILE, SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open("token.pkl", "wb") as f:
            pickle.dump(creds, f)

    return build("drive", "v3", credentials=creds)


def upload_or_update_csv(service, file_path):
    file_name = os.path.basename(file_path)

    results = service.files().list(
        q=f"name='{file_name}'",
        spaces="drive",
        fields="files(id, name)"
    ).execute()

    media = MediaFileUpload(file_path, mimetype="text/csv")

    if results["files"]:
        file_id = results["files"][0]["id"]
        service.files().update(
            fileId=file_id,
            media_body=media
        ).execute()
        print("Google Drive CSV UPDATED")
    else:
        file_metadata = {"name": file_name}
        service.files().create(
            body=file_metadata,
            media_body=media,
            fields="id"
        ).execute()
        print("Google Drive CSV UPLOADED")


# ---------------- MAIN ----------------
print("Saving CSV at:", os.path.abspath(CSV_FILE))

model = YOLO("yolov8n.pt")
cap = cv2.VideoCapture(0)

file_exists = os.path.exists(CSV_FILE)

with open(CSV_FILE, "a", newline="") as f:
    writer = csv.writer(f)

    if not file_exists:
        writer.writerow(["timestamp", "object", "count"])

    drive_service = get_drive_service()
    print("Drive authenticated")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        result = model.predict(frame, verbose=False)[0]

        counts = {}
        for cls in result.boxes.cls.tolist():
            name = model.names[int(cls)]
            counts[name] = counts.get(name, 0) + 1

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        for obj, count in counts.items():
            writer.writerow([timestamp, obj, count])
            print(f"Written: {obj} = {count}")

        f.flush()

        # Upload same CSV (update)
        upload_or_update_csv(drive_service, CSV_FILE)

        cv2.imshow("Camera", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

cap.release()
cv2.destroyAllWindows()
print("Finished")"""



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

    # Upload/update in Google Drive
    media = MediaFileUpload(CSV_FILE, mimetype="text/csv")
    files = drive_service.files().list(
        q=f"name='{CSV_FILE}'",
        spaces='drive'
    ).execute().get('files', [])

    if files:
        drive_service.files().update(
            fileId=files[0]['id'],
            media_body=media
        ).execute()
    else:
        drive_service.files().create(
            body={"name": CSV_FILE},
            media_body=media
        ).execute()

    # Show webcam
    im = result.plot()
    cv2.imshow("Webcam", im)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print("Stopped. Final CSV synced to Google Drive.")

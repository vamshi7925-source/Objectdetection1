"""from flask import Flask, render_template
import subprocess
import os

app = Flask(__name__)

PROJECT_PATH = r"C:\Users\dell\PycharmProjects\objectdetection1"

@app.route("/")
def home():
    return render_template("index.html")  # Flask looks in 'templates' folder

@app.route("/run", methods=["POST"])
def run_object_detection():
    subprocess.Popen(["python", "detect.py"], cwd=PROJECT_PATH)
    return "✅ Object Detection Started!"

if __name__ == "__main__":
    app.run(debug=True)"""


from flask import Flask, render_template, redirect
import threading
import subprocess
import sys

app = Flask(__name__)

# Function to run your existing detection and saving scripts
def run_detection():
    # You can run both scripts sequentially
    subprocess.run([sys.executable, "detection.py"])
    subprocess.run([sys.executable, "saving.py"])

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/start", methods=["POST"])
def start_detection():
    # Run detection in a separate thread so Flask doesn't freeze
    threading.Thread(target=run_detection).start()
    return "<h3>Detection started! Check your webcam and Google Drive.</h3>"

if __name__ == "__main__":
    app.run(debug=True)


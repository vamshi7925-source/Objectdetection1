from flask import Flask, render_template, redirect
import threading
import subprocess
import sys

app = Flask(__name__)

# Function to run your existing detection and saving scripts
def run_detection():
    # Run detection and saving scripts sequentially
    subprocess.run([sys.executable, "detection.py"])
    subprocess.run([sys.executable, "saving.py"])

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/start", methods=["POST"])
def start_detection():
    threading.Thread(target=run_detection).start()
    return "<h3>Detection started! Check your webcam and Google Drive.</h3>"

if __name__ == "__main__":
    app.run(debug=True)

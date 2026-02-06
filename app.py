"""from flask import Flask, render_template
import webbrowser
import threading

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/start", methods=["POST"])
def start():
    return "Detection started (backend will be connected next)"

def open_browser():
    webbrowser.open_new("http://127.0.0.1:5000")

if __name__ == "__main__":
    threading.Timer(1, open_browser).start()
    app.run(debug=True)
"""

from flask import Flask, render_template_string
import threading

from detection import run_detection  # 👈 your detection file

app = Flask(__name__)

@app.route('/')
def home():
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Object Detection</title>
    </head>
    <body>
        <h2>Object Detection Control</h2>
        <form action="/start" method="post">
            <button type="submit">Start Detection</button>
        </form>
    </body>
    </html>
    """
    return render_template_string(html)

@app.route('/start', methods=['POST'])
def start_detection():
    # Run detection in background thread
    thread = threading.Thread(target=run_detection)
    thread.start()

    return "<h3>Detection started in background. You can close this page.</h3>"

if __name__ == '__main__':
    app.run(debug=True)


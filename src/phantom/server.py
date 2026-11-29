import json
import logging
import queue
import threading

from flask import Flask, Response, send_from_directory

from phantom import bus

PORT = 8765

app = Flask(__name__, static_folder="static")
logging.getLogger("werkzeug").setLevel(logging.ERROR)


@app.route("/")
def index():
    response = send_from_directory(app.static_folder, "index.html")
    response.headers["Cache-Control"] = "no-store"
    return response


@app.route("/events")
def events():
    q = bus.subscribe()

    def stream():
        try:
            if bus.last_state:
                yield f"data: {json.dumps(bus.last_state)}\n\n"
            while True:
                try:
                    event = q.get(timeout=15)
                    yield f"data: {json.dumps(event)}\n\n"
                except queue.Empty:
                    yield ": ping\n\n"
        finally:
            bus.unsubscribe(q)

    return Response(
        stream(),
        mimetype="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


def start_server():
    thread = threading.Thread(
        target=lambda: app.run(
            host="0.0.0.0", port=PORT, threaded=True, use_reloader=False
        ),
        daemon=True,
    )
    thread.start()

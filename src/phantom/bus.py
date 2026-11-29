import queue
import threading

presence = "away"
last_state = None
_clients = []
_lock = threading.Lock()


def subscribe():
    q = queue.Queue(maxsize=200)
    with _lock:
        _clients.append(q)
    return q


def unsubscribe(q):
    with _lock:
        if q in _clients:
            _clients.remove(q)


def emit(event):
    global last_state
    if event.get("type") == "state":
        last_state = event
    with _lock:
        clients = list(_clients)
    for q in clients:
        try:
            q.put_nowait(event)
        except queue.Full:
            pass


def state(name):
    emit({"type": "state", "state": name})


def chat(who, text):
    emit({"type": "chat", "who": who, "text": text})


def tool(name, args):
    emit({"type": "tool", "name": name, "args": args})


def level(value):
    emit({"type": "level", "value": float(value)})

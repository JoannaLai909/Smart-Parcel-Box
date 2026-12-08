
"""
Dashboard Communication Module
Owner: Joanna

Features:
- HTTP JSON communication
- Asynchronous dashboard updates
- Latest-state queue
- Automatic reconnection
- Photo encoding
- SQLite event history
"""

import json
import base64
import mimetypes
import threading
import queue
import sqlite3

from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError

from modules import database


DASHBOARD_URL = (
    "http://127.0.0.1:1880/parcel/update"
)


def encode_photo(photo_path):

    if not photo_path:
        return None

    path = Path(photo_path)

    if not path.is_file():
        return None

    mime_type, _ = mimetypes.guess_type(
        str(path)
    )

    allowed_types = {
        "image/jpeg",
        "image/png",
        "image/svg+xml"
    }

    if mime_type not in allowed_types:
        return None

    encoded = base64.b64encode(
        path.read_bytes()
    ).decode("utf-8")

    return f"data:{mime_type};base64,{encoded}"


def format_history():

    event_names = {
        "DELIVERY": "Parcel Delivery",
        "PICKUP": "Parcel Pickup",
        "ACCESS_GRANTED": "RFID Verification",
        "ACCESS_DENIED": "RFID Verification",
        "ERROR": "System Error"
    }

    result_names = {
        "DELIVERY": "Success",
        "PICKUP": "Success",
        "ACCESS_GRANTED": "Granted",
        "ACCESS_DENIED": "Denied",
        "ERROR": "Failed"
    }

    history = []

    for event in database.get_history():

        event_type = event["event_type"]

        history.append({
            "Time": event["timestamp"],
            "Event": event_names.get(
                event_type, event_type
            ),
            "Result": result_names.get(
                event_type, "Unknown"
            )
        })

    return history


def update_dashboard(system_state):

    try:

        data = dict(system_state)

        data["photo"] = encode_photo(
            data.get("photo_path")
        )

        data.pop("photo_path", None)

        data["history"] = format_history()

        body = json.dumps(data).encode("utf-8")

        request = Request(
            DASHBOARD_URL,
            data=body,
            headers={
                "Content-Type": "application/json"
            },
            method="POST"
        )

        with urlopen(
            request,
            timeout=3
        ) as response:

            response.read()

        return True

    except (
        URLError,
        OSError,
        ValueError,
        sqlite3.Error
    ) as error:

        print(f"[Dashboard] Update failed: {error}")

        return False


# ==================================
# Asynchronous Dashboard Worker
# ==================================

class DashboardWorker:

    def __init__(self):

        self.state_queue = queue.Queue(maxsize=1)

        self.stop_event = threading.Event()

        self.thread = None

        self.online = None

    def start(self):

        if self.thread and self.thread.is_alive():
            return

        self.stop_event.clear()

        self.thread = threading.Thread(
            target=self.run,
            daemon=True
        )

        self.thread.start()

        print("[Dashboard] Worker started")

    def submit(self, system_state):

        if self.stop_event.is_set():
            return False

        if not self.thread or not self.thread.is_alive():
            return False

        state = dict(system_state)

        # Remove outdated queued state.

        try:
            self.state_queue.get_nowait()
        except queue.Empty:
            pass

        try:

            self.state_queue.put_nowait(state)

            return True

        except queue.Full:

            return False

    def run(self):

        while not self.stop_event.is_set():

            try:

                state = self.state_queue.get(
                    timeout=0.5
                )

            except queue.Empty:

                continue

            try:

                success = update_dashboard(state)

            except Exception as error:

                print(
                    f"[Dashboard] Worker error: {error}"
                )

                success = False

            if success:

                if self.online is not True:

                    print("[Dashboard] Connected")

                self.online = True

            else:

                if self.online is not False:

                    print("[Dashboard] Disconnected")

                self.online = False

    def stop(self):

        self.stop_event.set()

        if self.thread:

            self.thread.join(timeout=4)

            if self.thread.is_alive():

                print(
                    "[Dashboard] Worker still stopping"
                )

                return

        print("[Dashboard] Worker stopped")

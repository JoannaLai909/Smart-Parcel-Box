
"""
Asynchronous Camera Worker
Owner: Joanna

Handles camera capture independently
from the main hardware control loop.
"""

import queue
import threading


class CameraWorker:

    def __init__(self, capture_function):

        self.capture_function = capture_function

        self.tasks = queue.Queue(maxsize=1)
        self.results = queue.Queue()

        self.stop_event = threading.Event()

        self.thread = None

    def start(self):

        if self.thread and self.thread.is_alive():
            return

        self.stop_event.clear()

        self.thread = threading.Thread(
            target=self.run,
            daemon=True
        )

        self.thread.start()

        print("[Camera Worker] Started")

    def submit(self, event_id):

        if self.stop_event.is_set():
            return False

        if not self.thread or not self.thread.is_alive():
            return False

        try:

            self.tasks.put_nowait(event_id)

            return True

        except queue.Full:

            print("[Camera Worker] Queue full")

            return False

    def run(self):

        while not self.stop_event.is_set():

            try:

                event_id = self.tasks.get(
                    timeout=0.5
                )

            except queue.Empty:

                continue

            try:

                photo_path = self.capture_function()

                result = {
                    "event_id": event_id,
                    "success": True,
                    "photo_path": photo_path,
                    "error": None
                }

            except Exception as error:

                result = {
                    "event_id": event_id,
                    "success": False,
                    "photo_path": None,
                    "error": str(error)
                }

            self.results.put(result)

    def get_result(self):

        try:

            return self.results.get_nowait()

        except queue.Empty:

            return None

    def stop(self, timeout=22):

        self.stop_event.set()

        if self.thread:

            self.thread.join(timeout=timeout)

            if self.thread.is_alive():

                print("[Camera Worker] Still stopping")

                return False

        print("[Camera Worker] Stopped")

        return True

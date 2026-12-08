
import unittest
import time
import threading

from modules.camera_worker import CameraWorker


class TestCameraWorker(unittest.TestCase):

    def setUp(self):

        self.worker = None
        self.release_capture = threading.Event()

    def tearDown(self):

        self.release_capture.set()

        if self.worker:

            self.worker.stop(timeout=3)

    def start_worker(self, capture_function):

        self.worker = CameraWorker(capture_function)

        self.worker.start()

    def wait_for_result(self, timeout=3):

        deadline = time.monotonic() + timeout

        while time.monotonic() < deadline:

            result = self.worker.get_result()

            if result is not None:
                return result

            time.sleep(0.01)

        self.fail("Camera result timeout")

    # Test 1: Successful capture

    def test_capture_success(self):

        self.start_worker(
            lambda: "photos/test.jpg"
        )

        self.assertTrue(
            self.worker.submit(1)
        )

        result = self.wait_for_result()

        self.assertTrue(result["success"])

        self.assertEqual(
            result["event_id"], 1
        )

        self.assertEqual(
            result["photo_path"],
            "photos/test.jpg"
        )

    # Test 2: Camera failure

    def test_capture_failure(self):

        def failing_camera():

            raise RuntimeError("Camera disconnected")

        self.start_worker(failing_camera)

        self.assertTrue(
            self.worker.submit(2)
        )

        result = self.wait_for_result()

        self.assertFalse(result["success"])

        self.assertEqual(
            result["event_id"], 2
        )

        self.assertIsNone(
            result["photo_path"]
        )

        self.assertIn(
            "Camera disconnected",
            result["error"]
        )

    # Test 3: Non-blocking capture

    def test_non_blocking_capture(self):

        capture_started = threading.Event()

        def slow_camera():

            capture_started.set()

            self.release_capture.wait(timeout=3)

            return "photos/slow.jpg"

        self.start_worker(slow_camera)

        self.assertTrue(
            self.worker.submit(3)
        )

        self.assertTrue(
            capture_started.wait(timeout=1)
        )

        # The camera is still capturing,
        # but the main thread remains responsive.

        self.assertIsNone(
            self.worker.get_result()
        )

        self.assertFalse(
            self.release_capture.is_set()
        )

        self.release_capture.set()

        result = self.wait_for_result()

        self.assertTrue(result["success"])

    # Test 4: Event ID consistency

    def test_event_id(self):

        self.start_worker(
            lambda: "photos/test.jpg"
        )

        for event_id in (10, 20, 30):

            self.assertTrue(
                self.worker.submit(event_id)
            )

            result = self.wait_for_result()

            self.assertEqual(
                result["event_id"],
                event_id
            )

    # Test 5: Worker shutdown

    def test_worker_shutdown(self):

        self.start_worker(
            lambda: "photos/test.jpg"
        )

        self.assertTrue(
            self.worker.stop(timeout=3)
        )

        self.assertFalse(
            self.worker.thread.is_alive()
        )

        self.assertFalse(
            self.worker.submit(100)
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)

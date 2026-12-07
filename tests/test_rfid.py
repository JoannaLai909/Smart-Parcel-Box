
import unittest
from unittest.mock import patch

import config
from modules import rfid


class TestRFID(unittest.TestCase):

    def setUp(self):
        mode = patch.object(config, "SIMULATION_MODE", True)
        mode.start()
        self.addCleanup(mode.stop)
        self.addCleanup(rfid.cleanup)
        rfid.initialize()

    def test_authorized_card(self):
        rfid.simulate_card("123456789")
        uid = rfid.read_card()

        self.assertEqual(uid, "123456789")
        self.assertTrue(rfid.verify_card(uid))

    def test_unauthorized_card(self):
        rfid.simulate_card("111111111")
        uid = rfid.read_card()

        self.assertFalse(rfid.verify_card(uid))

    def test_no_card(self):
        self.assertIsNone(rfid.read_card())

    def test_invalid_uid(self):
        self.assertFalse(rfid.verify_card(None))

    def test_card_consumed(self):
        rfid.simulate_card("123456789")

        self.assertIsNotNone(rfid.read_card())
        self.assertIsNone(rfid.read_card())

    def test_cleanup(self):
        rfid.cleanup()

        with self.assertRaises(RuntimeError):
            rfid.read_card()


if __name__ == "__main__":
    unittest.main()

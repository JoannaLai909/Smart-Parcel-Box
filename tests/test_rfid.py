
import unittest

from modules.rfid import (
    simulate_card,
    read_card,
    verify_card
)


class TestRFID(unittest.TestCase):

    def test_authorized_card(self):
        simulate_card("123456789")
        uid = read_card()
        self.assertTrue(verify_card(uid))

    def test_unauthorized_card(self):
        simulate_card("111111111")
        uid = read_card()
        self.assertFalse(verify_card(uid))

    def test_no_card(self):
        self.assertIsNone(read_card())

    def test_invalid_uid(self):
        self.assertFalse(verify_card(None))


if __name__ == "__main__":
    unittest.main()

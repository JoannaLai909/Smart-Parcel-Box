
"""
Access Control Integration Test
Owner: Shammy
功能：測試 RFID、Servo、Door、Display 模組整合
"""

import unittest
from unittest.mock import patch

import config
from modules import rfid, servo, door, display


class TestAccessControl(unittest.TestCase):

    def setUp(self):
        mode = patch.object(config, "SIMULATION_MODE", True)
        mode.start()
        self.addCleanup(mode.stop)

        for module in (rfid, servo, door, display):
            self.addCleanup(module.cleanup)
            module.initialize()

        display.show_status(config.STATUS_PARCEL_ARRIVED)

    def test_successful_pickup(self):
        # 1. 使用者刷卡
        rfid.simulate_card("123456789")
        uid = rfid.read_card()

        # 2. 驗證身分
        self.assertTrue(rfid.verify_card(uid))
        display.show_status(config.STATUS_ACCESS_GRANTED)

        # 3. 解鎖
        servo.unlock()
        display.show_status(config.STATUS_DOOR_UNLOCKED)
        self.assertFalse(servo.is_locked())

        # 4. 解鎖後，使用者尚未開門
        self.assertTrue(door.is_door_closed())
        self.assertFalse(servo.is_locked())

        # 5. 使用者開門
        door.simulate_door_open()
        display.show_status(config.STATUS_DOOR_OPEN)
        self.assertFalse(door.is_door_closed())

        # 6. 使用者取件並關門
        door.simulate_door_close()
        self.assertTrue(door.is_door_closed())

        # 7. 重新上鎖
        servo.lock()

        # 模擬包裹已確認取出
        display.show_status(config.STATUS_PARCEL_PICKED_UP)

        self.assertTrue(servo.is_locked())
        self.assertEqual(
            display.get_status(),
            config.STATUS_PARCEL_PICKED_UP
        )

    def test_unauthorized_card(self):
        rfid.simulate_card("111111111")
        uid = rfid.read_card()

        if not rfid.verify_card(uid):
            display.show_status(config.STATUS_ACCESS_DENIED)

        self.assertTrue(servo.is_locked())
        self.assertEqual(display.get_led_status(), "RED")

    def test_no_card_remains_locked(self):
        uid = rfid.read_card()

        self.assertIsNone(uid)
        self.assertTrue(servo.is_locked())

    def test_open_door_remains_unlocked(self):
        servo.unlock()
        door.simulate_door_open()

        if door.is_door_closed():
            servo.lock()

        self.assertFalse(servo.is_locked())

    def test_no_open_timeout(self):
        # 模擬驗證成功後，使用者沒有開門
        servo.unlock()

        self.assertTrue(door.is_door_closed())
        self.assertFalse(servo.is_locked())

        # 模擬主程式判定等待開門已逾時
        if door.is_door_closed():
            servo.lock()
            display.show_status(config.STATUS_PARCEL_ARRIVED)

        self.assertTrue(servo.is_locked())


if __name__ == "__main__":
    unittest.main()

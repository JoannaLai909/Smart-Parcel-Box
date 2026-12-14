
"""
Display Module
功能：LCD 文字顯示及 LED 狀態控制
支援模擬模式及實體硬體模式
"""

import config


# LCD configuration
LCD_ADDRESS = 0x27
LCD_I2C_PORT = 1
LCD_COLS = 16
LCD_ROWS = 2


STATUS_MAP = {
    config.STATUS_DELIVERY_OPEN: (
        "Delivery Mode",
        "Put Parcel In",
        "GREEN"
    ),
    config.STATUS_BOX_OCCUPIED: (
        "Box Occupied",
        "Delivery denied",
        "RED"
    ),
    config.STATUS_NO_PARCEL: (
        "No Parcel",
        "Pickup denied",
        "GREEN"
    ),
    config.STATUS_EMPTY: (
        "Box Empty",
        "System Ready",
        "OFF"
    ),
    config.STATUS_PARCEL_ARRIVED: (
        "Parcel Arrived",
        "Scan your card",
        "GREEN"
    ),
    config.STATUS_ACCESS_GRANTED: (
        "Access Granted",
        "Please wait",
        "GREEN"
    ),
    config.STATUS_ACCESS_DENIED: (
        "Access Denied",
        "Try again",
        "RED"
    ),
    config.STATUS_DOOR_UNLOCKED: (
        "Door Unlocked",
        "Open the door",
        "GREEN"
    ),
    config.STATUS_DOOR_OPEN: (
        "Door Open",
        "Take your parcel",
        "GREEN"
    ),
    config.STATUS_PARCEL_PICKED_UP: (
        "Parcel Picked Up",
        "Thank you",
        "GREEN"
    ),
    config.STATUS_ERROR: (
        "System Error",
        "Check device",
        "RED"
    )
}


_initialized = False
_current_status = None
_current_led = None

_lcd = None
_green_led = None
_red_led = None


def initialize():
    """初始化 LCD 與 LED。"""
    global _initialized
    global _lcd, _green_led, _red_led

    if _initialized:
        return

    try:
        if not config.SIMULATION_MODE:
            from gpiozero import LED
            from RPLCD.i2c import CharLCD

            _green_led = LED(
                config.LED_GREEN_PIN,
                initial_value=False
            )

            _red_led = LED(
                config.LED_RED_PIN,
                initial_value=False
            )

            _lcd = CharLCD(
                i2c_expander="PCF8574",
                address=LCD_ADDRESS,
                port=LCD_I2C_PORT,
                cols=LCD_COLS,
                rows=LCD_ROWS,
                auto_linebreaks=False,
                backlight_enabled=True
            )

        _initialized = True

        mode = (
            "Simulation"
            if config.SIMULATION_MODE
            else "Hardware"
        )

        print(f"[Display] Initialized ({mode})")

        show_status(config.STATUS_EMPTY)

    except Exception:
        cleanup()
        raise


def _update_led(led):
    """控制實體紅綠 LED。"""

    _green_led.off()
    _red_led.off()

    if led == "GREEN":
        _green_led.on()

    elif led == "RED":
        _red_led.on()


def _update_lcd(line1, line2):
    """更新實體 LCD 的兩行文字。"""

    _lcd.cursor_pos = (0, 0)
    _lcd.write_string(
        line1[:LCD_COLS].ljust(LCD_COLS)
    )

    _lcd.cursor_pos = (1, 0)
    _lcd.write_string(
        line2[:LCD_COLS].ljust(LCD_COLS)
    )


def show_status(status, parcel_present=None):
    """根據共用系統狀態更新 LCD 與 LED。"""
    global _current_status, _current_led

    if not _initialized:
        raise RuntimeError(
            "Display is not initialized."
        )

    if status not in STATUS_MAP:
        raise ValueError(
            f"Unknown status: {status}"
        )

    line1, line2, led = STATUS_MAP[status]

    # RFID mode: LED indicates occupancy,
    # independently of the LCD message.
    if parcel_present is not None:
        led = "RED" if parcel_present else "GREEN"

    if not config.SIMULATION_MODE:
        if (
            _lcd is None
            or _green_led is None
            or _red_led is None
        ):
            raise RuntimeError(
                "Display hardware is unavailable."
            )

        _update_lcd(line1, line2)
        _update_led(led)

    _current_status = status
    _current_led = led

    print(f"[LCD] {line1}")
    print(f"[LCD] {line2}")
    print(f"[LED] {led}")


def get_status():
    """取得目前顯示狀態，供測試使用。"""
    return _current_status


def get_led_status():
    """取得目前 LED 狀態，供測試使用。"""
    return _current_led


def cleanup():
    """釋放 LCD 與 LED 資源。"""
    global _initialized
    global _current_status, _current_led
    global _lcd, _green_led, _red_led

    if _lcd is not None:
        try:
            _lcd.close(clear=True)
        except Exception as error:
            print(f"[LCD] Cleanup error: {error}")

    if _green_led is not None:
        try:
            _green_led.off()
            _green_led.close()
        except Exception as error:
            print(f"[LED] Cleanup error: {error}")

    if _red_led is not None:
        try:
            _red_led.off()
            _red_led.close()
        except Exception as error:
            print(f"[LED] Cleanup error: {error}")

    _lcd = None
    _green_led = None
    _red_led = None

    _initialized = False
    _current_status = None
    _current_led = "OFF"

    print("[Display] Cleaned up")

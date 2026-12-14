
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent

PHOTO_DIR = BASE_DIR / "photos"
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "parcel_box.db"

# Development mode
# Development mode
SIMULATION_MODE = True

# Parcel detection mode
# ULTRASONIC: automatic parcel detection
# RFID: manual delivery confirmation
PARCEL_DETECTION_MODE = "RFID"

# RFID role configuration
DELIVERY_UID = "27B6E4A9"
PICKUP_UID = "89F3DB2A"

# ==============================
# GPIO configuration (BCM)
# ==============================

# Anna - Ultrasonic Sensor
ULTRASONIC_TRIGGER_PIN = 5
ULTRASONIC_ECHO_PIN = 6

# Shammy - RFID (SPI0)
RFID_SDA_PIN = 8
RFID_SCK_PIN = 11
RFID_MOSI_PIN = 10
RFID_MISO_PIN = 9
RFID_RST_PIN = 25

# Shammy - Servo
SERVO_PIN = 18

# Shammy - Door Sensor
DOOR_SENSOR_PIN = 17

# Shammy - LCD (I2C)
LCD_SDA_PIN = 2
LCD_SCL_PIN = 3

# Shammy - LED
LED_GREEN_PIN = 23
LED_RED_PIN = 24

# System status
STATUS_EMPTY = "EMPTY"
STATUS_PARCEL_ARRIVED = "PARCEL_ARRIVED"
STATUS_ACCESS_GRANTED = "ACCESS_GRANTED"
STATUS_ACCESS_DENIED = "ACCESS_DENIED"
STATUS_DOOR_UNLOCKED = "DOOR_UNLOCKED"
STATUS_DOOR_OPEN = "DOOR_OPEN"
STATUS_PARCEL_PICKED_UP = "PARCEL_PICKED_UP"
STATUS_ERROR = "ERROR"
STATUS_DELIVERY_OPEN = "DELIVERY_OPEN"
STATUS_BOX_OCCUPIED = "BOX_OCCUPIED"
STATUS_NO_PARCEL = "NO_PARCEL"

# Event types
EVENT_DELIVERY = "DELIVERY"
EVENT_PICKUP = "PICKUP"
EVENT_ACCESS_GRANTED = "ACCESS_GRANTED"
EVENT_ACCESS_DENIED = "ACCESS_DENIED"
EVENT_ERROR = "ERROR"

# ==============================
# System timing configuration
# ==============================

UNLOCK_TIMEOUT = 15.0
POLL_INTERVAL = 0.1


# Smart Parcel Box — GPIO Pin Mapping

All GPIO numbers use BCM numbering.

## GPIO Assignment

| Hardware | Signal | BCM GPIO | Physical Pin | Owner |
|---|---|---|---|---|
| Ultrasonic Sensor | Trigger | 5 | 29 | Anna |
| Ultrasonic Sensor | Echo | 6 | 31 | Anna |
| Camera | CSI / USB | N/A | N/A | Anna |
| RFID | SDA / SS | 8 | 24 | Shammy |
| RFID | SCK | 11 | 23 | Shammy |
| RFID | MOSI | 10 | 19 | Shammy |
| RFID | MISO | 9 | 21 | Shammy |
| RFID | RST | 25 | 22 | Shammy |
| Servo | PWM | 18 | 12 | Shammy |
| Door Sensor | Signal | 17 | 11 | Shammy |
| LCD | SDA | 2 | 3 | Shammy |
| LCD | SCL | 3 | 5 | Shammy |
| Green LED | Signal | 23 | 16 | Shammy |
| Red LED | Signal | 24 | 18 | Shammy |

## Hardware Requirements

- Raspberry Pi GPIO uses 3.3V logic.
- Never connect a 5V signal directly to GPIO.
- Use voltage division or level shifting for a 5V ultrasonic Echo signal.
- Use a suitable external power supply for the servo.
- Connect the external power supply and Raspberry Pi grounds.
- Use current-limiting resistors for LEDs.
- Enable SPI for RFID.
- Enable I2C for LCD.
- Verify hardware voltage and interface compatibility before wiring.
- GPIO configuration must be managed in config.py.
- Discuss any GPIO changes with all team members.

## Status

Proposed GPIO allocation.
Hardware models and electrical compatibility must be confirmed before wiring.

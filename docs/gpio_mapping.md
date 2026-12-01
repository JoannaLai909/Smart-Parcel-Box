
# GPIO Pin Mapping

GPIO 腳位統一採用 BCM 編號。

Raspberry Pi 型號：TBD

| Hardware | Interface | BCM GPIO | Owner |
|---|---|---|---|
| IR Sensor - Delivery | GPIO Input | TBD | Anna |
| IR Sensor - Presence | GPIO Input | TBD | Anna |
| Camera | CSI / USB | TBD | Anna |
| RFID | 預計 SPI | TBD | Shammy |
| Servo | PWM | TBD | Shammy |
| Door Sensor | GPIO Input | TBD | Shammy |
| LCD | 預計 I2C | TBD | Shammy |
| LED Green | GPIO Output | TBD | Shammy |
| LED Red | GPIO Output | TBD | Shammy |

## 注意事項

- Raspberry Pi GPIO 為 3.3V 邏輯。
- 不可直接將 5V 訊號輸入 GPIO。
- Servo 建議使用適當的獨立電源。
- Servo 電源與 Raspberry Pi 必須共地。
- GPIO 腳位確認後統一寫入 config.py。
- 未確認硬體型號前，不進行正式接線。

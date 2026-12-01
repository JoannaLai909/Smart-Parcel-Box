
# Smart Parcel Box — Module API

## 1. 共用開發規範

- 使用 Python 3。
- 各組員負責自己的模組。
- main.py 負責整體系統流程。
- GPIO 腳位統一由 config.py 管理。
- 模組不得自行啟動無限迴圈。
- 匯入模組時不得立即操作硬體。
- 硬體初始化由主程式統一呼叫。
- 硬體型號及 GPIO 腳位待確認。

## 2. Anna — 包裹偵測與拍照

### modules/sensor.py

| 函式 | 回傳值 | 功能 |
|---|---|---|
| initialize() | None | 初始化感測器 |
| detect_delivery() | bool | 是否偵測到新的投遞事件 |
| is_parcel_present() | bool | 箱內是否有包裹 |
| cleanup() | None | 釋放模組使用的資源 |

detect_delivery() 必須避免同一次投遞重複觸發。

### modules/camera.py

| 函式 | 回傳值 | 功能 |
|---|---|---|
| initialize() | None | 初始化 Camera |
| take_photo() | str | 拍照並回傳照片路徑 |
| cleanup() | None | 釋放 Camera 資源 |

照片儲存於 photos/。

## 3. Shammy — 身分驗證與取件控制

### modules/rfid.py

| 函式 | 回傳值 | 功能 |
|---|---|---|
| initialize() | None | 初始化 RFID |
| read_card() | str 或 None | 讀取卡片 UID，無卡片時回傳 None |
| verify_card(uid) | bool | 確認卡片是否具有權限 |
| cleanup() | None | 釋放模組使用的資源 |

read_card() 不應長時間阻塞主程式。

### modules/servo.py

| 函式 | 回傳值 | 功能 |
|---|---|---|
| initialize() | None | 初始化 Servo |
| lock() | None | 控制門鎖上鎖 |
| unlock() | None | 控制門鎖解鎖 |
| cleanup() | None | 釋放模組使用的資源 |

### modules/door.py

| 函式 | 回傳值 | 功能 |
|---|---|---|
| initialize() | None | 初始化門位感測器 |
| is_door_closed() | bool | 確認取件門是否關閉 |
| cleanup() | None | 釋放模組使用的資源 |

### modules/display.py

| 函式 | 回傳值 | 功能 |
|---|---|---|
| initialize() | None | 初始化 LCD 與 LED |
| show_status(status) | None | 顯示目前系統狀態 |
| cleanup() | None | 釋放模組使用的資源 |

## 4. Joanna — 資料管理與系統整合

### modules/database.py

| 函式 | 回傳值 | 功能 |
|---|---|---|
| initialize() | None | 建立資料庫 |
| save_event(event_type, photo_path=None) | int | 儲存事件並回傳事件 ID |
| get_history() | list | 取得歷史事件 |

### main.py

負責以下功能：

- 初始化所有硬體模組。
- 偵測新包裹投入。
- 控制 Camera 拍照。
- 記錄收件及取件事件。
- 呼叫 RFID 身分驗證。
- 控制 Servo 上鎖及解鎖。
- 確認取件門狀態。
- 更新 LCD 與 LED。
- 將資料傳送至 Node-RED。
- 處理系統異常。

## 5. 共用系統狀態

| Status | 中文說明 |
|---|---|
| EMPTY | 箱內沒有包裹 |
| PARCEL_ARRIVED | 包裹已送達 |
| ACCESS_GRANTED | 身分驗證成功 |
| ACCESS_DENIED | 身分驗證失敗 |
| DOOR_UNLOCKED | 取件門已解鎖 |
| DOOR_OPEN | 取件門開啟 |
| PARCEL_PICKED_UP | 包裹已取出 |
| ERROR | 系統異常 |

## 6. 共用事件類型

| Event Type | 中文說明 |
|---|---|
| DELIVERY | 包裹送達 |
| PICKUP | 包裹取件 |
| ACCESS_GRANTED | 驗證成功 |
| ACCESS_DENIED | 驗證失敗 |
| ERROR | 系統異常 |

## 7. 開發注意事項

- 偵測函式應盡量採用非阻塞方式。
- 函式名稱及回傳值須符合本文件。
- 修改共用介面前須與其他組員討論。
- 各模組僅釋放自己使用的硬體資源。
- 實體硬體測試前須確認 GPIO 配置。
- 所有私人資料及照片不得上傳 GitHub。

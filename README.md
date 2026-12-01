
# 📦 Smart Parcel Box｜智慧包裹箱

物聯網實務應用期末專案 — IoT Smart Parcel Box

## 1. 專案簡介

本專案以 Raspberry Pi 為核心，結合紅外線感測器、Camera、RFID 讀卡模組、Servo 馬達及 Node-RED，建立具有自動收件、拍照紀錄、身分驗證及網頁監控功能的智慧包裹箱。

物流人員可在收件者不在場時投遞包裹，系統自動偵測並記錄收件資訊；收件者可透過網頁查看包裹狀態，並使用已授權的 RFID 卡片解鎖取件門。

## 2. 專案動機與應用情境

網路購物日益普遍，但收件者可能因上課、上班或外出而無法即時收件，直接放置於門口的包裹也有遺失或遭誤拿的風險。因此，本專案希望透過物聯網技術提升收件便利性與安全性，並實際練習感測器、硬體控制及網頁系統整合。

適用場域：一般住宅、學生宿舍、小型辦公室。

## 3. 預計功能與開發進度

- [ ] Raspberry Pi 與 GitHub 開發環境建置
- [ ] 紅外線感測器包裹偵測
- [ ] Camera 自動拍照
- [ ] 收件及取件時間紀錄
- [ ] RFID 身分驗證
- [ ] Servo 門鎖控制
- [ ] LCD 與 LED 狀態顯示
- [ ] Node-RED 網頁監控
- [ ] 歷史紀錄儲存
- [ ] 系統整合與實體包裹箱測試

## 4. 系統架構

```mermaid
flowchart TD
    IR[紅外線感測器] --> PI[Raspberry Pi / Python]
    RFID[RFID 讀卡模組] --> PI
    DOOR[門位感測器：選配] --> PI
    PI --> CAM[Camera 拍照]
    PI --> SERVO[Servo 門鎖控制]
    PI --> LCD[LCD / LED 狀態顯示]
    PI --> DB[(收取件紀錄)]
    PI --> NR[Node-RED]
    NR --> WEB[使用者網頁]
```

## 5. 系統運作流程

### 收件流程

1. 物流人員從投遞口投入包裹。
2. 紅外線感測器偵測包裹。
3. Raspberry Pi 控制 Camera 拍照並記錄時間。
4. Node-RED 更新網頁狀態及收件紀錄。
5. LCD 與 LED 顯示包裹已送達。

### 取件流程

1. 收件者刷 RFID 卡片。
2. 系統檢查卡片是否具有取件權限。
3. 驗證成功時，Servo 解鎖；失敗則維持鎖定。
4. 收件者取出包裹並關閉取件門。
5. 確認門已關閉後重新上鎖，並檢查箱內是否仍有包裹。
6. 更新網頁狀態及取件時間；箱內清空後恢復等待收件模式。

## 6. 硬體與器材

| 硬體 | 用途 | 建議數量 |
|---|---|---:|
| Raspberry Pi | 系統控制中心 | 1 |
| Camera | 包裹拍照 | 1 |
| 紅外線感測器 | 投遞及箱內物品偵測 | 2 |
| RFID 讀卡模組 | 身分驗證 | 1 |
| RFID 卡片 | 取件授權 | 2–3 |
| Servo 馬達 | 門鎖控制 | 1 |
| LCD | 狀態顯示 | 1 |
| LED | 狀態指示 | 2–3 |
| 磁簧開關（建議新增） | 取件門開關偵測 | 1 |
| 麵包板、杜邦線及電阻 | 電路連接 | 若干 |
| Servo 外部電源 | 馬達供電 | 1 |
| 包裹箱外殼 | 實體模型 | 1 |

實際型號與 GPIO 腳位待確認上課器材後統一規劃。GPIO 為 3.3V 邏輯，Servo 建議使用適當的獨立電源並與 Raspberry Pi 共地。

## 7. 軟體開發環境

- Raspberry Pi OS（沿用上課環境）
- Python 3
- Node-RED
- Git / GitHub
- Visual Studio Code（可選用 Remote SSH）
- SQLite（預計用於歷史紀錄）

## 8. 預計專案目錄

```text
Smart-Parcel-Box/
├── README.md
├── .gitignore
├── requirements.txt
├── main.py
├── modules/
│   ├── sensor.py
│   ├── camera.py
│   ├── rfid.py
│   ├── servo.py
│   ├── display.py
│   └── database.py
├── node_red/
│   └── flows.json
├── tests/
├── docs/
├── photos/          # 本機包裹照片，不上傳 GitHub
└── data/            # 本機資料庫，不上傳 GitHub
```

以上為規劃中的目錄，尚未全部建立。

## 9. 專案下載與共同開發

### 下載專案

接受 Repository 協作者邀請並完成自己的 GitHub 身分驗證後，在個人電腦或 Raspberry Pi 終端機執行：

```bash
git clone [<repository-url>](https://github.com/JoannaLai909/Smart-Parcel-Box.git)
cd Smart-Parcel-Box
```

請將 `<repository-url>` 替換為 GitHub Repository 的實際 Clone URL。

### 建立個人功能分支

```bash
git switch main
git pull origin main
git switch -c feature/sensor
```

請依負責的功能調整分支名稱，例如 `feature/rfid`、`feature/camera` 或 `feature/dashboard`。

### 上傳修改

```bash
git status
git add modules/sensor.py
git commit -m "Add parcel detection module"
git push -u origin feature/sensor
```

上述檔案及分支名稱為範例。上傳後在 GitHub 建立 Pull Request，確認修改內容後合併至 `main`。

### Raspberry Pi 同步整合版本

```bash
git switch main
git pull origin main
```

待主程式與套件完成後，再依測試文件執行。實際硬體測試需協調時間，避免多個程式同時控制相同硬體。

## 10. 組員分工（待確認）

| 模組 | 工作內容 | 負責人 |
|---|---|---|
| 環境與版本管理 | GitHub、專案架構 | 待分配 |
| 包裹偵測 | 紅外線感測器、Camera | 待分配 |
| 安全取件 | RFID、Servo、門位偵測 | 待分配 |
| 狀態顯示 | LCD、LED | 待分配 |
| 物聯網介面 | Node-RED、資料庫 | 待分配 |
| 系統整合 | 接線、流程整合及測試 | 全體組員 |

## 11. 開發注意事項

- 接線前先確認模組電壓及統一 GPIO 腳位。
- 不上傳密碼、Token、SSH 私鑰、實際 RFID 授權資料、包裹照片與資料庫。
- 在 Python `.gitignore` 基礎上加入 `photos/`、`data/`、`.env`、`*.db`、`*.sqlite3` 等排除規則。
- 單一紅外線感測器可能無法可靠判斷所有包裹，需透過實測確認配置。
- RFID UID 驗證及 Servo 門鎖定位為課程原型，並非商用安全門鎖。
- 實際門鎖結構、網頁存取權限及遠端連線方式待整合測試確認。

## 12. 預期成果

完成一套可自動偵測包裹、拍照記錄、顯示即時狀態及透過 RFID 驗證取件的物聯網原型，並展示完整的收件與取件流程。


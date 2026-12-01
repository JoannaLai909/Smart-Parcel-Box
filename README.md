
# 📦 Smart Parcel Box｜智慧包裹箱

物聯網實務應用期末專案 — IoT Smart Parcel Box

## 1. 專案簡介 Introduction

本專案以 Raspberry Pi 為核心，結合紅外線感測器、Camera、RFID 讀卡模組、Servo 馬達及 Node-RED，建立具有自動收件、拍照紀錄、身分驗證及網頁監控功能的智慧包裹箱。

物流人員可在收件者不在場時投遞包裹，系統自動偵測並記錄收件資訊；收件者可透過網頁查看包裹狀態，並使用已授權的 RFID 卡片解鎖取件門。

## 2. 專案動機 Motivation

網路購物日益普遍，但收件者可能因上課、上班或外出而無法即時收件，直接放置於門口的包裹也有遺失或遭誤拿的風險。

因此，本專案希望透過物聯網技術提升收件便利性與安全性，並實際練習感測器、硬體控制及網頁系統整合，完成具有實際應用價值的物聯網作品。

### 應用情境

- 一般住宅
- 學生宿舍
- 小型辦公室
- 無人收件場所

## 3. 組員與分工 Team Members

| 組員 | 負責系統 | 工作內容 | Git Branch |
|---|---|---|---|
| Anna | 收件偵測系統 | Raspberry Pi 環境建置、紅外線感測器、Camera | `anna` |
| Shammy | 身分驗證與取件系統 | RFID、Servo、LCD、LED、門位偵測 | `shammy` |
| Joanna | 物聯網管理與系統整合 | GitHub、Node-RED、SQLite、主程式 | `joanna` |
| All Members | 系統整合 | 外殼製作、硬體整合、完整測試及期末報告 | `main` |

### Anna — Parcel Detection System

負責收件偵測與自動拍照功能，並主要保管 Raspberry Pi。

- [ ] Raspberry Pi 開發環境確認
- [ ] Raspberry Pi 與 GitHub 連線
- [ ] SSH 遠端連線設定
- [ ] 紅外線感測器接線與測試
- [ ] 新包裹投入偵測
- [ ] 箱內物品狀態偵測
- [ ] Camera 拍照測試
- [ ] 自動拍照與收件時間紀錄
- [ ] 防止感測器重複觸發
- [ ] 收件模組整合測試

負責檔案：

- `modules/sensor.py`
- `modules/camera.py`
- `tests/test_sensor.py`
- `tests/test_camera.py`

### Shammy — Access Control System

負責 RFID 身分驗證、門鎖控制及實體狀態顯示。

- [ ] RFID 讀卡模組接線與測試
- [ ] RFID 卡片 UID 讀取
- [ ] 授權卡片身分驗證
- [ ] Servo 馬達控制
- [ ] 取件門上鎖與解鎖
- [ ] 門位感測器測試
- [ ] LCD 狀態顯示
- [ ] LED 狀態指示
- [ ] 驗證失敗處理
- [ ] 取件模組整合測試

負責檔案：

- `modules/rfid.py`
- `modules/servo.py`
- `modules/door.py`
- `modules/display.py`
- `tests/test_rfid.py`
- `tests/test_servo.py`
- `tests/test_door.py`
- `tests/test_display.py`

### Joanna — IoT Management & System Integration

負責 GitHub 專案管理、網頁介面、資料紀錄及整體系統邏輯。

- [ ] GitHub Repository 建立
- [ ] README 與專案文件建立
- [ ] 組員權限與分支設定
- [ ] 專案目錄架構建立
- [ ] GPIO 腳位統一規劃
- [ ] 共用程式介面定義
- [ ] Node-RED 開發環境建置
- [ ] Dashboard 網頁設計
- [ ] 包裹即時狀態顯示
- [ ] 包裹照片顯示
- [ ] SQLite 資料庫建立
- [ ] 收件與取件歷史紀錄
- [ ] Python 主程式撰寫
- [ ] 模擬收件與取件測試
- [ ] 各模組程式整合

負責檔案：

- `README.md`
- `.gitignore`
- `requirements.txt`
- `main.py`
- `config.py`
- `modules/database.py`
- `node_red/flows.json`
- `tests/test_system.py`

### 全體組員 — System Integration

- [ ] 統一硬體接線及 GPIO 配置
- [ ] 包裹箱外殼設計與製作
- [ ] 防回取投遞口設計
- [ ] 完整硬體與軟體整合
- [ ] 收件流程測試
- [ ] 取件流程測試
- [ ] 異常情況測試
- [ ] 期末簡報與成果展示

## 4. 系統架構 System Architecture

```mermaid
flowchart TD
    subgraph Anna["Anna - 收件偵測系統"]
        IR["紅外線感測器"]
        CAM["Camera"]
    end

    subgraph Shammy["Shammy - 取件控制系統"]
        RFID["RFID 讀卡模組"]
        SERVO["Servo 馬達"]
        DOOR["門位感測器"]
        LCD["LCD 顯示器"]
        LED["LED 指示燈"]
    end

    subgraph Joanna["Joanna - 物聯網管理系統"]
        PI["Raspberry Pi / Python"]
        DB[("SQLite 資料庫")]
        NR["Node-RED"]
        WEB["Dashboard 網頁"]
    end

    IR --> PI
    RFID --> PI
    DOOR --> PI

    PI --> CAM
    PI --> SERVO
    PI --> LCD
    PI --> LED
    PI --> DB
    PI --> NR
    NR --> WEB
```

Raspberry Pi 為全組共用設備，由 Anna 主要保管並負責初期環境建置。Joanna 負責其上的主程式與物聯網系統整合。

## 5. 系統運作流程 System Workflow

### 5.1 收件流程 Parcel Delivery

```mermaid
flowchart TD
    A["物流人員投入包裹"] --> B["紅外線感測器偵測"]
    B --> C["Camera 自動拍照"]
    C --> D["記錄收件時間"]
    D --> E["儲存收件資料"]
    E --> F["Node-RED 更新網頁"]
    F --> G["LCD / LED 顯示包裹已送達"]
    G --> H["等待取件"]
```

1. 物流人員從投遞口投入包裹。
2. 紅外線感測器偵測新包裹。
3. Raspberry Pi 控制 Camera 自動拍照。
4. 系統記錄收件時間並保存資料。
5. Node-RED 更新網頁上的包裹狀態。
6. LCD 與 LED 顯示包裹已送達。
7. 系統等待收件者取件。

### 5.2 取件流程 Parcel Pickup

```mermaid
flowchart TD
    A["收件者刷 RFID 卡片"] --> B{"身分驗證成功？"}
    B -->|否| C["顯示驗證失敗"]
    C --> D["維持門鎖鎖定"]
    D --> A

    B -->|是| E["Servo 解鎖"]
    E --> F["收件者領取包裹"]
    F --> G{"取件門已關閉？"}
    G -->|否| G
    G -->|是| H["Servo 重新上鎖"]
    H --> I{"箱內仍有包裹？"}
    I -->|是| J["維持有包裹狀態"]
    I -->|否| K["更新為無包裹"]
    J --> L["記錄取件事件"]
    K --> L
    L --> M["更新 Node-RED 網頁"]
    M --> N["恢復正常監控模式"]
```

1. 收件者使用 RFID 卡片進行身分驗證。
2. 驗證成功後，Servo 自動解鎖。
3. 驗證失敗時，取件門維持鎖定。
4. 收件者領取包裹並關閉取件門。
5. 系統確認門已關閉後重新上鎖。
6. 再次偵測箱內是否仍有包裹。
7. 更新包裹狀態及取件紀錄。

## 6. 硬體與器材 Hardware

| 硬體 | 用途 | 建議數量 | 負責人 |
|---|---|---:|---|
| Raspberry Pi | 系統控制中心 | 1 | Anna / 全體 |
| Camera | 包裹自動拍照 | 1 | Anna |
| 紅外線感測器 | 包裹投入及物品偵測 | 2 | Anna |
| RFID 讀卡模組 | 身分驗證 | 1 | Shammy |
| RFID 卡片 | 取件授權 | 2–3 | Shammy |
| Servo 馬達 | 門鎖控制 | 1 | Shammy |
| LCD 顯示器 | 系統狀態顯示 | 1 | Shammy |
| LED 指示燈 | 系統狀態指示 | 2–3 | Shammy |
| 磁簧開關（建議新增） | 取件門開關偵測 | 1 | Shammy |
| 麵包板 | 電路連接 | 1–2 | 全體 |
| 杜邦線及電阻 | 電路連接 | 若干 | 全體 |
| Servo 外部電源 | 馬達供電 | 1 | Shammy |
| 包裹箱外殼 | 實體模型 | 1 | 全體 |

實際硬體型號及數量待確認。

## 7. 軟體開發環境 Development Environment

| 軟體 | 用途 |
|---|---|
| Raspberry Pi OS | 沿用上課使用的作業系統 |
| Python 3 | 硬體控制及系統邏輯 |
| Node-RED | 物聯網網頁及資料呈現 |
| SQLite | 收件與取件資料儲存 |
| Git | 程式版本管理 |
| GitHub | 多人共同開發 |
| VS Code | 程式開發 |
| VS Code Remote SSH | 遠端操作 Raspberry Pi |

## 8. 專案目錄 Project Structure

```text
Smart-Parcel-Box/
├── README.md
├── .gitignore
├── requirements.txt
├── main.py                 # Joanna
├── config.py               # Joanna
│
├── modules/
│   ├── sensor.py           # Anna
│   ├── camera.py           # Anna
│   ├── rfid.py             # Shammy
│   ├── servo.py            # Shammy
│   ├── door.py             # Shammy
│   ├── display.py          # Shammy
│   └── database.py         # Joanna
│
├── node_red/
│   └── flows.json          # Joanna
│
├── tests/
│   ├── test_sensor.py      # Anna
│   ├── test_camera.py      # Anna
│   ├── test_rfid.py        # Shammy
│   ├── test_servo.py       # Shammy
│   ├── test_door.py        # Shammy
│   ├── test_display.py     # Shammy
│   └── test_system.py      # Joanna
│
├── docs/
│   ├── wiring.md           # 硬體接線紀錄
│   ├── gpio_mapping.md     # GPIO 腳位配置
│   └── api.md              # 共用程式介面
│
├── photos/                 # 本機照片，不上傳
└── data/                   # 本機資料庫，不上傳
```

以上為預計建立的專案目錄，將隨開發進度更新。

## 9. 模組介面 Module Interfaces

為了讓三位組員能夠獨立開發，各模組預計提供以下共用函式。

| 負責人 | 函式 | 功能 |
|---|---|---|
| Anna | `detect_delivery()` | 偵測新包裹投入 |
| Anna | `is_parcel_present()` | 判斷箱內是否有包裹 |
| Anna | `take_photo()` | 拍照並回傳照片路徑 |
| Shammy | `read_card()` | 讀取 RFID 卡片 |
| Shammy | `verify_card(uid)` | 驗證取件權限 |
| Shammy | `unlock()` | 解鎖取件門 |
| Shammy | `lock()` | 鎖定取件門 |
| Shammy | `is_door_closed()` | 確認取件門是否關閉 |
| Shammy | `show_status(status)` | 更新 LCD 與 LED |
| Joanna | `save_event()` | 儲存收取件事件 |
| Joanna | `update_dashboard()` | 更新網頁資訊 |

實際參數、回傳值及事件格式於開發前共同確認。

## 10. GitHub 共同開發 Collaboration

### 10.1 分支管理

| Branch | 負責人 | 用途 |
|---|---|---|
| `main` | All Members | 系統整合版本 |
| `anna` | Anna | 收件偵測與 Camera |
| `shammy` | Shammy | 身分驗證與取件控制 |
| `joanna` | Joanna | 網頁、資料庫與主程式 |

```mermaid
gitGraph
    commit id: "Initialize Project"
    branch anna
    checkout anna
    commit id: "Parcel Detection"
    checkout main
    branch shammy
    checkout shammy
    commit id: "Access Control"
    checkout main
    branch joanna
    checkout joanna
    commit id: "IoT Management"
    checkout main
    merge anna
    merge shammy
    merge joanna
    commit id: "System Integration"
```

各組員在自己的分支開發，完成測試後透過 Pull Request 合併至 `main`。

### 10.2 第一次下載專案

接受 GitHub 協作者邀請後，在自己的電腦或 Raspberry Pi 終端機執行：

```bash
git clone <repository-url>
cd Smart-Parcel-Box
```

請將 `<repository-url>` 替換為本專案實際的 GitHub Clone URL。

Private Repository 需使用自己的 GitHub 帳號完成身分驗證。

### 10.3 切換至自己的分支

Anna：

```bash
git switch anna
```

Shammy：

```bash
git switch shammy
```

Joanna：

```bash
git switch joanna
```

以上分支須先在 GitHub 建立。

### 10.4 每次開始開發前

確認目前分支：

```bash
git branch
```

下載自己分支的最新版本：

```bash
git pull
```

### 10.5 上傳程式修改

Anna：

```bash
git add .
git commit -m "Update parcel detection module"
git push origin anna
```

Shammy：

```bash
git add .
git commit -m "Update access control module"
git push origin shammy
```

Joanna：

```bash
git add .
git commit -m "Update IoT management system"
git push origin joanna
```

執行 `git add .` 前請先使用 `git status` 確認修改內容，避免上傳無關檔案。

### 10.6 將程式合併至 main

1. 前往 GitHub Repository。
2. 點選 Pull requests。
3. 點選 New pull request。
4. Base 選擇 `main`。
5. Compare 選擇自己的分支。
6. 確認修改內容。
7. 建立 Pull Request。
8. 經組員確認後合併。

### 10.7 同步 main 的最新內容

在自己的分支中執行：

```bash
git fetch origin
git merge origin/main
```

若發生 Merge Conflict，須先與相關組員確認修改內容再處理。

## 11. Raspberry Pi 共用方式

本專案使用一台 Raspberry Pi，由 Anna 主要保管，供全體組員共同進行硬體測試及系統整合。

```mermaid
flowchart TD
    A["Anna - 個人電腦"] --> AB["anna branch"]
    B["Shammy - 個人電腦"] --> BB["shammy branch"]
    C["Joanna - 個人電腦"] --> CB["joanna branch"]

    AB --> GH["GitHub main"]
    BB --> GH
    CB --> GH

    GH --> PI["共用 Raspberry Pi"]
    PI --> HW["感測器與硬體設備"]
```

### Anna

- 負責 Raspberry Pi 初期環境建置。
- 設定 GitHub 連線及 SSH。
- 負責收件模組的實體硬體測試。

### Shammy

- 在個人電腦開發取件模組。
- 與 Anna 協調使用 Raspberry Pi 的時間。
- 負責 RFID、Servo 及顯示器的實體測試。

### Joanna

- 在個人電腦開發 Node-RED、資料庫及主程式。
- 使用模擬資料測試系統邏輯。
- 透過 SSH 或現場操作 Raspberry Pi 進行最終整合。

### Raspberry Pi 更新整合版本

```bash
git switch main
git pull origin main
```

實際硬體測試前須確認沒有其他組員正在使用相同的硬體資源。

## 12. GPIO 腳位配置

| 硬體 | GPIO / Interface | 負責人 |
|---|---|---|
| 投遞口紅外線感測器 | TBD | Anna |
| 箱內紅外線感測器 | TBD | Anna |
| Camera | CSI / USB（待確認） | Anna |
| RFID | 待確認，預計 SPI | Shammy |
| Servo | TBD | Shammy |
| LCD | 待確認，預計 I2C | Shammy |
| LED | TBD | Shammy |
| 磁簧開關 | TBD | Shammy |

TBD = To Be Determined（待確認）

所有 GPIO 腳位須在實際接線前共同確認，避免腳位重複使用。

## 13. 開發時程 Development Schedule

| 階段 | Anna | Shammy | Joanna |
|---|---|---|---|
| Phase 1 | 樹莓派環境建置 | 硬體確認與接線規劃 | GitHub 與專案架構 |
| Phase 2 | 感測器與 Camera 測試 | RFID 與 Servo 測試 | Node-RED 網頁建置 |
| Phase 3 | 收件模組開發 | LCD、LED、取件模組 | 資料庫及主程式 |
| Phase 4 | 收件整合測試 | 取件整合測試 | 軟硬體系統整合 |
| Phase 5 | 全體製作實體包裹箱、完整測試及期末報告 | | |

## 14. 開發注意事項

- 不直接修改 `main`，各組員使用自己的 Branch。
- 修改其他組員負責的程式前須先討論。
- 統一 GPIO 腳位及共用程式介面。
- Raspberry Pi GPIO 為 3.3V 邏輯，避免直接輸入 5V 訊號。
- Servo 建議使用適當的外部電源，並與 Raspberry Pi 共地。
- 更改實體接線前先關閉相關電源。
- 避免同時執行控制相同硬體的程式。
- 不上傳 GitHub 密碼、Token 或 SSH 私鑰。
- 不上傳實際 RFID 授權資料、包裹照片及資料庫。
- 將 `photos/`、`data/`、`.env` 等加入 `.gitignore`。
- RFID UID 驗證與 Servo 門鎖定位為課程原型，並非商用安全門鎖。
- 遠端連線須符合學校網路及設備管理規定。

## 15. 預期成果 Expected Results

完成一套可展示以下功能的智慧包裹箱原型：

- 自動偵測包裹投入。
- 自動拍照與收件時間紀錄。
- RFID 身分驗證。
- Servo 自動上鎖及解鎖。
- LCD 與 LED 即時狀態顯示。
- Node-RED 網頁遠端監控。
- 收件與取件歷史紀錄。
- 完整物聯網軟硬體整合。

---

物聯網實務應用期末專案

Developed by Anna, Shammy and Joanna.

# Skport_Signin

[English README](./README.md)

Windows 上的非官方 SKPORT 簽到工具，支援《明日方舟：終末地》和《明日方舟》。繁中控制台會顯示各站今日結果與下次排程時間。關閉控制台後，自動簽到仍會執行。

**[下載 Windows 版（建議 onedir）](https://github.com/mimi-labs124/Skport_Signin/releases/latest/download/Skport_Signin-Windows-onedir.zip)** · [所有版本與 SHA-256](https://github.com/mimi-labs124/Skport_Signin/releases/latest)

## 第一次使用

1. 將 ZIP 完整解壓到固定位置，開啟 **Skport.exe**。保留同目錄的其他檔案。
2. 按 **安裝 Chromium**。若已顯示「已安裝」，可跳過這一步。
3. 預設啟用終末地。需要明日方舟時按 **啟用**。逐站按 **登入**，在瀏覽器完成登入後回到提示框按確定。
4. 按 **立即簽到** 確認結果。當天已完成的站點會自動跳過。
5. 按 **設定排程** 並同意 Windows 權限提示。排程會在登入 Windows 時及每日 12:00、20:00 背景執行，隨機延遲最多 90 秒。

![控制台範例，使用示範資料](https://raw.githubusercontent.com/mimi-labs124/Skport_Signin/v0.5.0/docs/dashboard.png)

| 畫面提示 | 處理方式 |
| --- | --- |
| 請重新登入 | 按該站的「登入」，完成後再次簽到 |
| 待重試 | 檢查網路及「開啟紀錄」。排程失敗時每隔 15 分鐘重試，最多 3 次 |
| 其他版本或設定 | 已有同名排程。確認要改用目前這份程式後，再按「設定排程」取代它 |

**升級**　發行版預設沿用 `%LOCALAPPDATA%\Skport_Signin`。從舊版升級或移動資料夾後，請重新設定排程以使用無主控台入口。原始碼版使用獨立資料夾。請勿上傳真實設定、瀏覽器資料、狀態檔或紀錄，詳見 [安全說明](SECURITY.md)。

## 原始碼與命令列

使用 Python 3.11 以上版本，執行 `install_skport_signin.bat` 完成引導設定。已安裝依賴時可雙擊 `Dashboard.pyw`（使用專案虛擬環境）或執行 `python -m skport_signin dashboard`。控制台需要 Tk。發行版的命令列入口為 `skport_signin.exe`。

## 統一 CLI

入口：

```powershell
python -m skport_signin --help
```

安裝後也可直接用：

```powershell
skport_signin --help
```

可用命令：

- `skport_signin init`
- `skport_signin setup --interactive`
- `skport_signin run`
- `skport_signin capture-session`
- `skport_signin configure-sites`
- `skport_signin register-task`
- `skport_signin doctor`
- `skport_signin paths`
- `skport_signin package onedir`
- `skport_signin package onefile`

`skport_signin package ...` 只支援原始碼模式。打包後的 `skport_signin.exe` 可執行日常操作命令，但不應拿來重新建 PyInstaller 產物。

## 站點設定模型

`settings.json` 會永遠保留完整已知站點清單。目前包含：

- `endfield`
- `arknights`

即使某站點停用，它也會留在設定檔內。可用下列方式切換：

```powershell
python -m skport_signin configure-sites --enable-site endfield --disable-site arknights
python -m skport_signin configure-sites --enable-site arknights --share-arknights-profile
```

目前的 daily gate 是「完成紀錄」模式：

- 若某站今天已達到 `SUCCESS` 或 `ALREADY_DONE`，之後同一天會直接略過
- 若某站今天曾失敗，Skport_Signin 允許再次執行

目前的有效設定與新寫入 state 檔，不再使用重試次數計數器。

## 典型流程

### 1. 執行引導式 setup

```powershell
python -m skport_signin setup --interactive
```

這個流程會在需要時建立設定檔、詢問要啟用哪些站點、視需要讓 Arknights 共用 Endfield profile，並可直接接續 session 擷取與排程註冊。

### 2. 手動初始化設定檔

```powershell
python -m skport_signin init
```

這會在設定檔不存在時建立預設 `settings.json`。預設只啟用 Endfield，Arknights 會保留但設為停用。

### 3. 檢查實際路徑

```powershell
python -m skport_signin paths --json
```

設定檔解析順序：

1. `--config`
2. `SKPORT_SIGNIN_CONFIG`
3. 打包模式預設：`%LOCALAPPDATA%\Skport_Signin\config\settings.json`
4. 原始碼模式預設：`<repo>\config\settings.json`

基底目錄解析順序：

1. `--base-dir`
2. `SKPORT_SIGNIN_BASE_DIR`
3. 打包模式預設：`%LOCALAPPDATA%\Skport_Signin`
4. 原始碼模式預設：repo 根目錄

### 4. 擷取 session

```powershell
python -m skport_signin capture-session
```

不帶 `--site` 時，會依照 `settings.json` 內目前啟用的站點逐一擷取 session。若只想重抓單一站點：

```powershell
python -m skport_signin capture-session --site endfield
python -m skport_signin capture-session --site arknights
```

### 5. 測試簽到

```powershell
python -m skport_signin run --dry-run --force
python -m skport_signin run --force
```

### 6. 註冊 Windows 排程

排程會在登入 Windows 時及每天本機時間 12:00、20:00 觸發。每日觸發預設隨機延遲最多 90 秒。
執行失敗時，Windows 每隔 15 分鐘重試一次，最多 3 次。錯過每日排程時，電腦恢復可用後可補跑。
執行期間需保持 Windows 帳號已登入。使用 `register-task --run-now` 可在註冊後立即測試。
透過 CLI 註冊時會記住目前的執行檔、資料目錄及設定檔路徑，搬移後請重新註冊。
當日已完成的站點會跳過。若某個站點的狀態檔損毀，其餘站點仍會執行，程式會回傳 30。

```powershell
python -m skport_signin register-task
```

相容 wrapper 仍可使用：

```bat
register_logon_task.bat
```

## 原始碼模式 vs 打包模式

### 原始碼模式預設路徑

- Config：`<repo>/config/settings.json`
- State：`<repo>/state/`
- Logs：`<repo>/logs/`
- 舊的 source-mode 設定仍可相容讀取

### 打包模式預設路徑

- Base dir：`%LOCALAPPDATA%\Skport_Signin`
- Config：`%LOCALAPPDATA%\Skport_Signin\config\settings.json`
- State：`%LOCALAPPDATA%\Skport_Signin\state\`
- Logs：`%LOCALAPPDATA%\Skport_Signin\logs\`
- Runtime：`%LOCALAPPDATA%\Skport_Signin\runtime\`
- Browser profiles：`%LOCALAPPDATA%\Skport_Signin\browser-profile\`

## Browser runtime

### 原始碼模式

你仍可用標準 Playwright 安裝方式：

```powershell
playwright install chromium
```

`setup_windows.bat` 會執行：

```powershell
python -m skport_signin doctor --install-browser
```

這是本專案建議的安裝方式。

### 打包模式

可執行檔本身不會內嵌完整 Chromium 瀏覽器執行環境。

請先執行：

```powershell
skport_signin doctor --install-browser
```

這會把瀏覽器執行環境安裝到 `%LOCALAPPDATA%\Skport_Signin\runtime\playwright-browsers`。

## one-folder vs one-file

### one-folder

- 穩定性較高
- 啟動較快
- 較容易除錯
- 建議大多數使用者優先使用

### one-file

- 較方便攜帶
- 啟動較慢，因為 PyInstaller 會先解壓
- 仍需要另外安裝瀏覽器執行環境
- 請保留兩個執行檔，以便從控制台安裝瀏覽器

## Batch wrappers

以下批次啟動檔會保留：

- [`install_skport_signin.bat`](./install_skport_signin.bat)
- [`setup_windows.bat`](./setup_windows.bat)
- [`capture_session.bat`](./capture_session.bat)
- [`run_signin.bat`](./run_signin.bat)
- [`register_logon_task.bat`](./register_logon_task.bat)

當 `skport_signin.exe` 存在時，這些啟動檔會優先使用它；否則退回 `python -m skport_signin ...`。

## 打包

### 建立 onedir

```powershell
powershell -ExecutionPolicy Bypass -File .\packaging\build_onedir.ps1
```

或在原始碼模式下：

```powershell
python -m skport_signin package onedir
```

### 建立 onefile

```powershell
powershell -ExecutionPolicy Bypass -File .\packaging\build_onefile.ps1
```

或在原始碼模式下：

```powershell
python -m skport_signin package onefile
```

### 建立 release zip

```powershell
powershell -ExecutionPolicy Bypass -File .\packaging\package_release.ps1
```

這會輸出：

- `Skport_Signin-Windows-onedir.zip`
- `Skport_Signin-Windows-onefile.zip`
- `Skport_Signin-SHA256.txt`

舊 wrapper 仍可用：

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\package_windows_release.ps1
```

## 疑難排解

- `setup --interactive` 在修改設定後失敗
  先跑 `skport_signin doctor --json`，檢查 config 是否有效、哪些站點已啟用，以及各路徑是否可寫。
- `Missing dependency: playwright ...`
  先安裝專案依賴，再安裝瀏覽器執行環境。
- `Missing file: Playwright Chromium is not installed ...`
  原始碼模式請跑 `playwright install chromium`；打包模式請跑 `skport_signin doctor --install-browser`。
- `Browser profile not found ...`
  先執行 `capture-session`。
- `SESSION_EXPIRED`
  重新擷取該站點的 session。
- `Configuration error`
  檢查 `settings.json`，尤其是 booleans、integers 和 site key。
- 排程看不到
  重新執行 `register-task`，並允許 UAC 提權。

## 已知限制

- 本工具依賴 SKPORT 頁面結構與 request 模式；網站改版後可能失效。
- Arknights 與 Endfield 的 attendance endpoint 形狀不同。
- onefile 仍依賴外部 Playwright 瀏覽器安裝。
- session capture 必須手動登入，無法完全自動化。

## 支援這個專案

如果 Skport_Signin 有幫你省下時間，想支持後續維護、測試與打包工作，可以透過 Ko-fi 支持 MimiLab：

[在 Ko-fi 支持 Skport_Signin](https://ko-fi.com/mimilab)

支持完全自願。Skport_Signin 仍然是一個非官方、以個人使用為主的自動化工具。

## 開發文件

請參考：

- [CONTRIBUTING.md](./CONTRIBUTING.md)
- [docs/packaging.md](./docs/packaging.md)
- [docs/release.md](./docs/release.md)
- [docs/repo-metadata.md](./docs/repo-metadata.md)
- [CHANGELOG.md](./CHANGELOG.md)

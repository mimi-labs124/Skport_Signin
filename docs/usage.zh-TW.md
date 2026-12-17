# Windows 安裝與命令列指南

[快速開始](../README.zh-TW.md) · [English](./usage.md) · [打包說明](./packaging.md)

## 該開哪個檔案？

| 檔案 | 用途 |
| --- | --- |
| `Skport.exe` | 雙擊開啟繁中或英文控制台。排程會加上 `run` 參數，在背景執行簽到。 |
| `skport_signin.exe` | 在 PowerShell 使用英文命令列。 |
| `install_skport_signin.bat` | 安裝必要元件，接著進入英文設定精靈。 |
| `setup_windows.bat` | 只準備執行環境、設定檔和 Chromium。 |
| `capture_session.bat` | 逐站開啟瀏覽器，讓你登入已啟用的遊戲。 |
| `run_signin.bat` | 手動簽到一次，執行時會顯示命令視窗。 |
| `register_logon_task.bat` | 建立或取代預設的 Windows 排程。 |

兩種發行包都有兩個執行檔。**onedir** 共用 `_internal` 資料夾，啟動較快。**onefile** 每次啟動都會先解壓執行檔。兩者都要另外下載 Chromium，請保留解壓後的完整資料夾。

## 控制台語言

從右上角「語言 / Language」選擇「繁體中文」或「English」即可立即切換。選回「跟隨系統 / System default」後，程式會在每次啟動時讀取 Windows 顯示語言。中文語系顯示繁體中文，其他語系顯示英文。

偏好保存在資料目錄下的 `state/dashboard-language.txt`。檔案遺失或內容無效時會恢復跟隨系統。這個選項只影響控制台，命令列仍使用英文，系統權限提示由 Windows 決定。

## 不開控制台也能設定

可直接用英文安裝精靈完成以下步驟。偏好手動設定時，在解壓後的資料夾開啟 PowerShell。全新安裝執行下列命令會啟用兩個遊戲。若只需要終末地，略過第三行即可。

```powershell
.\skport_signin.exe init
.\skport_signin.exe doctor --install-browser
.\skport_signin.exe configure-sites --enable-site arknights
.\skport_signin.exe capture-session
.\skport_signin.exe run
.\skport_signin.exe register-task --no-pause
```

- `init` 會保留現有設定。加入 `--force` 會覆寫設定。
- `capture-session` 會逐站開啟瀏覽器。登入完成後回到命令視窗按 Enter。只更新一站時，加上 `--site endfield` 或 `--site arknights`。
- `register-task` 需要同意 Windows 權限提示，並會取代同名工作。加上 `--run-now` 可在註冊後立即觸發。控制台只查詢預設名稱的排程。
- 若要重新使用英文設定精靈，執行 `.\skport_signin.exe setup --interactive`。

## 從原始碼執行

使用 Python 3.11 以上版本，在專案根目錄執行 `install_skport_signin.bat`，建立或沿用 `.venv`。安裝 Tk 後可以雙擊 `Dashboard.pyw`。使用命令列時，將上方的 `.\skport_signin.exe` 換成虛擬環境的 Python 命令。

```powershell
.\.venv\Scripts\python.exe -m skport_signin --help
.\.venv\Scripts\python.exe -m skport_signin dashboard
```

標準原始碼排程使用 `pythonw.exe`，發行版使用 `Skport.exe`。兩者都會執行 `run`，完成後自動結束，不需要控制台常駐。若仍閃出黑窗，請檢查工作排程器的「動作」是否指向舊版 PowerShell 啟動方式，並從要保留的版本重新註冊。預設 `headless` 為 `true`，簽到時會隱藏瀏覽器。手動登入時仍會開啟瀏覽器。

## 確認是否有執行

```powershell
Get-ScheduledTaskInfo -TaskName 'Skport_Signin Sign-In' |
    Select-Object LastRunTime, LastTaskResult, NextRunTime
```

回傳碼 `0` 表示程式正常結束。查看當日紀錄可分辨這次是新完成簽到，還是跳過已完成的站點。Windows 依電腦本機時間觸發排程，程式依設定檔的 `timezone` 判斷日期，預設為 `Asia/Taipei`。

| 結果或症狀 | 處理方式 |
| --- | --- |
| `SUCCESS`、`ALREADY_DONE`、`SKIPPED_ALREADY_COMPLETED` | 該站今日已完成，不必再操作。 |
| `SESSION_EXPIRED` 或找不到瀏覽器資料 | 用 `capture-session --site` 加上遊戲代號重新登入，再執行 `run`。 |
| `ERROR` 或回傳碼 `10` | 查看當日紀錄及網路連線。失敗的站點可在當天重試。 |
| 缺少 Chromium 或回傳碼 `20` | 用 `doctor --json` 檢查依賴。缺少瀏覽器時執行 `doctor --install-browser`。 |
| 回傳碼 `30` | 檢查設定檔、讀寫權限與狀態檔。一站的狀態檔損毀時，其他站點仍可執行。 |
| 沒有下次執行時間 | 確認工作已建立、已啟用且指向目前的安裝位置。執行時必須登入對應的 Windows 帳戶。 |

## 設定與診斷

在命令列執行檔後面加上下列參數。每個命令都可以用 `--help` 查看選項。

| 參數 | 用途 |
| --- | --- |
| `configure-sites --enable-site endfield --disable-site arknights` | 兩個內建遊戲只啟用終末地。 |
| `configure-sites --enable-site arknights --share-arknights-profile` | 讓明日方舟共用終末地的瀏覽器資料。適合使用同一帳號的情況。 |
| `run --dry-run --force` | 預覽所有已啟用站點，不啟動瀏覽器。 |
| `run --force` | 實際嘗試簽到，包含今天已完成的站點。 |
| `paths --json` | 顯示程式實際使用的路徑。 |
| `doctor --json` | 檢查設定、目錄權限、瀏覽器和個人資料夾。登入是否有效仍需透過簽到確認。 |

發行版預設使用 `%LOCALAPPDATA%\Skport_Signin`，原始碼版預設使用專案根目錄。全域參數要放在命令**前面**，例如 `.\skport_signin.exe --base-dir "D:\SKPORT Data" paths`。

| 位置 | 優先順序由高到低 |
| --- | --- |
| 資料目錄 | `--base-dir` → `SKPORT_SIGNIN_BASE_DIR` → 各版本預設位置 |
| 設定檔 | `--config` → `SKPORT_SIGNIN_CONFIG` → 資料目錄下的 `config/settings.json` |

設定檔中的相對路徑以設定檔所在資料夾為準，可參考[範例](../config/settings.example.json)。預設每日紀錄在 `logs/`，簽到狀態在 `state/`。發行版的瀏覽器資料在 `browser-profile/`，Chromium 在 `runtime/playwright-browsers/`。原始碼版預設將瀏覽器資料放在 `state/` 下。請保管好這些檔案，分享診斷結果前先[移除私人資料](../SECURITY.md)。

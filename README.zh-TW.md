# Skport_Signin

[English](./README.md) · **繁體中文**　｜　[下載 Windows 版](https://github.com/mimi-labs124/Skport_Signin/releases/latest/download/Skport_Signin-Windows-onedir.zip) · [版本說明與 SHA-256](https://github.com/mimi-labs124/Skport_Signin/releases/latest)

在 Windows 上自動完成《明日方舟：終末地》和《明日方舟》的 SKPORT 每日簽到。這是非官方工具，兩款遊戲可以分開啟用。

**排程設好就能關掉控制台。** 之後登入 Windows 或到達排程時間時，程式會在背景簽到，完成後自動結束。正常執行不會開啟控制台、黑色命令視窗或瀏覽器。

**切換語言**　控制台預設跟隨 Windows 顯示語言。中文語系顯示繁體中文，其他語系顯示英文。右上角「語言 / Language」可選「跟隨系統 / System default」、「繁體中文」或「English」。切換立即生效，下次開啟會保留選擇，簽到設定與排程不變。

偏好命令列時，也可以執行 `install_skport_signin.bat`，依照英文提示完成登入與排程設定。

## 第一次使用

1. **解壓縮**　下載 [onedir 版](https://github.com/mimi-labs124/Skport_Signin/releases/latest/download/Skport_Signin-Windows-onedir.zip)，完整解壓到固定資料夾，開啟 **Skport.exe**。發行版免裝 Python。
2. **安裝瀏覽器**　按「安裝 Chromium」。若顯示「已安裝」就跳過。
3. **選擇遊戲並登入**　預設只啟用終末地。若需要明日方舟，按該列的「啟用」。逐站按「登入」，在瀏覽器完成登入後，再回到提示框按確定。
4. **確認結果**　按「立即簽到」，檢查各站是否顯示「已完成」。當天已完成的站點會跳過。
5. **開啟自動簽到**　按「設定排程」，同意 Windows 權限提示。看到「自動簽到」顯示下次執行時間，就可以關掉控制台。

> 只開過控制台或按過「立即簽到」，都不會建立排程。若已經顯示下次執行時間，就不必重設。

![控制台示範，兩站均已完成，下方顯示下次排程時間](https://raw.githubusercontent.com/mimi-labs124/Skport_Signin/v0.6.0/docs/dashboard.png)

## 設定後會發生什麼事？

| 情況 | 程式行為 |
| --- | --- |
| 登入 Windows、每日 12:00 和 20:00 | 依電腦本機時間觸發。每日排程預設最多延遲 90 秒，需登入設定排程的 Windows 帳戶。 |
| 電腦關機或睡眠 | 恢復可執行狀態後，Windows 可補跑錯過的排程。 |
| 網路異常或簽到失敗 | Windows 每隔 15 分鐘重試，最多 3 次。失敗或登入過期時可能收到桌面通知。 |
| 想暫停自動簽到 | 在 Windows「工作排程器」的「工作排程器程式庫」停用 `Skport_Signin Sign-In`。重新啟用即可恢復。 |

## 什麼時候需要再開控制台？

- **查看結果或處理錯誤**　按「更新狀態」或「開啟紀錄」。看到「請重新登入」時，按對應站點的「登入」，完成後再按「立即簽到」。
- **調整簽到站點**　按「啟用」或「停用」。使用同一份設定檔時，下一次排程會讀取新設定。
- **升級或搬移**　從 v0.4.x 升級、移動程式或改用另一份設定檔後，請在新位置按一次「設定排程」。看到「其他版本或設定」時，請先確認要取代同名工作。

發行版預設將資料保存在 `%LOCALAPPDATA%\Skport_Signin`。原始碼版使用專案資料夾，兩者預設各自保存登入資料。請保留程式資料夾及其中兩個執行檔，並妥善保管設定、紀錄與瀏覽器資料。SKPORT 改版可能影響自動簽到。

## 進階使用

[原始碼安裝、命令列與疑難排解](https://github.com/mimi-labs124/Skport_Signin/blob/main/docs/usage.zh-TW.md) · [安全說明](./SECURITY.md) · [更新紀錄](https://github.com/mimi-labs124/Skport_Signin/blob/main/CHANGELOG.md) · [參與開發](https://github.com/mimi-labs124/Skport_Signin/blob/main/CONTRIBUTING.md) · [在 Ko-fi 支持 MimiLab](https://ko-fi.com/mimilab)

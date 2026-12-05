# 使用者的電腦、路徑、同步與推送

SKILL.md 和其他 references 的指令一律用下面的**佔位名稱**；在使用者的電腦上執行時，照這張表換成實際路徑。在雲端 / 其他電腦上沒有這些資料夾，只能做不需要原始資料的事 (改 player、看圖做課件、改 skill 本身)。

## 佔位名稱

| 佔位 | 意思 | 舊電腦 (Windows 帳號 saitor_chan) | 新電腦 (Windows 帳號 Saitor，2026-11-30 起) |
|---|---|---|---|
| `<SKILL>` | 這個 skill 資料夾 (SKILL.md 所在) | 該帳號的 `~/.claude/skills/guitar-lick-analysis` | `C:/Users/Saitor/.claude/skills/guitar-lick-analysis` |
| `<scratchpad>` | 工作階段的暫存資料夾 | 系統提示裡給的 | 同左 |
| `<GP根目錄>` | ACG 每首歌一個子資料夾 (按歌名分类) | `D:/Guitar/ACG专题资料/ACG专题资料/按歌名分类` | **沒有** |
| `<課程資料夾>` | 基礎課，每課一個 GP 檔 | `D:/Guitar/奔奔老师电吉他系统基础课学习资料/奔奔史密斯电吉他系统基础课学习资料/GTP曲谱` | **沒有** |
| `<Lick資料夾>` | 譜圖、離線版、打包檔放的地方 | `D:/Guitar/Lick` | `C:/Users/Saitor/Documents/電吉他/Lick` |
| `<離線版>` | 吉他練習庫單一 HTML | `<Lick資料夾>/ACG_Lick練習庫.html` | 同左 |
| `<人聲離線版>` | 人聲練習單一 HTML (保留歌詞) | `<Lick資料夾>/ACG_人聲練習.html` | 同左 |
| `<自動扒譜>` | vocal_auto.py 輸出 | `<Lick資料夾>/vocal_auto` | **沒有** |
| `<git 工作目錄>` | GitHub Pages repo `saitor/lick` 的 clone | `D:/Guitar/Lick/ACG_Lick_iPhone` | `C:/Users/Saitor/Documents/電吉他/Lick/lick-repo` (`Documents/電吉他/Lick/ACG_Lick_iPhone` 只是沒有 .git 的副本) |

課件範例圖：`<Lick資料夾>/Lick_side.jpg`。打包檔：`<Lick資料夾>/guitar-lick-pack_<日期>.zip`。

## 哪台能做什麼

- **舊電腦**：有原始 GP 資料，可以整包重建 (library.md 的完整重建流程、vocal.md 的人聲重建)。
- **新電腦 / 雲端**：沒有原始資料，**不能整包重建**。只改 player 時，用腳本直接修補 (改 piano_player.html 則重跑 piano2lib + make_pwa，見 [piano.md](piano.md)) `<git 工作目錄>/index.html` (和 `<離線版>`、`ACG_Lick_iPhone` 副本) 裡的播放器程式，再照 make_pwa 的算法改 sw.js 的 CACHE：`sha1(index.html + vocal.html + piano.html)[:10]` (依這個順序) (`CACHE='lick-<版本>'`)。2026-11-30 加 MG-300 說明就是這樣做的。

## 兩台同步 skill

- 兩台都會改 skill：**動手前先 `git fetch`，比對 repo 的 `skill/guitar-lick-analysis/` 和本機 `<SKILL>`**；改完同步複製到 repo 的 `skill/guitar-lick-analysis/` (不含 `__pycache__`) 一起推送。
- 2026-12-01 兩台曾分岔 (推送被拒) 的處理：用上次交換的打包檔當 base，`git merge-file` 三方合併 player.html / SKILL.md (先統一成 LF)，再重建、`git merge origin/main`，index.html / sw.js 用重建的結果。

## 發佈與推送 (GitHub Pages)

- 已發佈：https://saitor.github.io/lick/ (repo `saitor/lick`，public)。
- 更新：重建 bundle → `make_pwa.py ... -o <git 工作目錄> --name "ACG Lick 練習庫" --vocal ...` → 在 `<git 工作目錄>` 執行 `git add -A && git commit && git push`。**推送前先跟使用者確認。**
- 新電腦的 git 2.56 是 winget 裝的，`core.autocrlf=true`。
- **Claude 的工作階段不能跳出 GitHub 登入視窗**：第一次推送要請使用者在 VS Code 終端機 (不是聊天框) 自己跑 `git push`，登入後 Git Credential Manager 會記住。
- commit 作者用 `Saitor <saitor@users.noreply.github.com>`，不要用公司 email。
- repo 根目錄的 `README.md` 是手寫的 (內容、功能、iPhone 安裝、麥克風校正)，make_pwa 不會覆蓋它；分類或數量變了要順便改。
- 推送後確認上線：GitHub Pages 約 1~2 分鐘部署 (使用者電腦上沒有 `gh` 指令)。用 `curl -s "https://saitor.github.io/lick/sw.js?t=$RANDOM"` 看 `CACHE='lick-<版本>'` 是否等於 make_pwa 印出的快取版本 (在背景用 until 迴圈等)。iPhone 要把 App 完全關掉重開兩次 (第一次背景下載、第二次套用)。
- 本機測試：Windows 的 `python -m http.server` 會把 sw.js 當 text/plain，Service Worker 註冊會失敗；要自己設 `extensions_map['.js']='application/javascript'`。sw.js 在 localhost 也會註冊。
- iOS 注意：靜音開關 (initAudio 設 `navigator.audioSession.type='playback'`，連接麥克風時改 `play-and-record`)、不要用藍牙耳機 (延遲大，AirPods 會搶麥克風)、CSV 匯出在手機用分享選單。

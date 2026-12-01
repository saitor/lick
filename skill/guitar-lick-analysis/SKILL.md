---
name: guitar-lick-analysis
description: 分析吉他 lick / 樂句：Guitar Pro 檔 (.gp / .gp5 / .gp4 / .gp3) 或譜圖 (五線譜 + TAB 圖片)，逐拍說明彈哪條弦哪一格、什麼音、節奏、技巧 (滑音/搥勾/推弦/悶音/泛音/輪撥/點弦/倚音)、建議指法，並做成有指板動畫 + Web Audio 合成吉他聲音的互動 Artifact。也能整批處理一整個資料夾 (例如 ACG 每首歌的 Lick练习\*.gp5，或每課一個 GP 檔的課程資料夾如基礎課 GTP曲谱) 做成可選歌選段的練習庫，並發佈成 iPhone PWA (GitHub Pages)。Use when the user gives a .gp/.gp5 file, a tab image (e.g. D:\Guitar\Lick\*.jpg), or a folder of licks and asks 每一拍怎麼彈 / 是什麼音 / 節奏 / 指法 / 動畫 / 播放聲音 / 分析所有 Lick. 也做 ACG 歌曲的人聲練習庫 (男偽音女：抽 GP5 人聲旋律 + 歌詞，音高圖 + 麥克風音準 / 節奏評分，vocal2lib.py)，Use when the user asks 人聲版本 / 唱歌練習 / 偽音 / 音準 / 練唱.
---

# 吉他 Lick 分析 → 指板動畫 + 聲音

回覆一律繁體中文，**內文和結尾都要加多種 emoji** (例 🎸🎵🔥😂✅🎤🎧📱)，不要只用同一種 (使用者要求)。

**電腦與路徑 (有兩台)**：
- **舊電腦 (Windows 帳號 saitor_chan)**：有 `D:\Guitar` 原始 GP 資料，可以整包重建；git 工作目錄 = `D:\Guitar\Lick\ACG_Lick_iPhone\`，離線版 `D:\Guitar\Lick\ACG_Lick練習庫.html`。下文的 `D:\Guitar\…` 路徑都是這台。
- **新電腦 (Windows 帳號 Saitor，2026-11-30 起)**：git 工作目錄 = `C:\Users\Saitor\Documents\電吉他\Lick\lick-repo\`，離線版 = `Documents\電吉他\Lick\ACG_Lick練習庫.html`；**沒有 `D:\Guitar` 原始資料**，不能整包重建 → 只改 player 時，用腳本直接修補 lick-repo 的 `index.html` (和離線版、`ACG_Lick_iPhone\` 副本)，再改 sw.js 的 CACHE (見 E 節)。
- 兩台都會改 skill：**動手前先 `git fetch`，比對 repo 的 `skill/guitar-lick-analysis/` 和本機 skill**；改完同步複製到 repo 的 `skill/guitar-lick-analysis/` (不含 `__pycache__`) 一起推送。2026-12-01 兩台曾分岔 (推送被拒)：用上次交換的打包檔當 base，`git merge-file` 三方合併 player.html / SKILL.md (先統一成 LF)，再重建、`git merge origin/main`，index.html / sw.js 用重建的結果。

## 檔案

| 檔案 | 用途 |
|---|---|
| [gp_reader.py](gp_reader.py) | 讀 GP 檔 → 統一的中間格式。.gp3/.gp4/.gp5 用 PyGuitarPro (已修好中文 utf-8 / gbk 編碼)；.gp (GP7/8) 自己解析 zip 裡的 `Content/score.gpif`。.gpx (GP6) 不支援，請使用者用 Guitar Pro 另存 .gp5 |
| [gp2lick.py](gp2lick.py) | 中間格式 → LICK 資料 (連奏串、技巧、自動指法、逐拍表格、練習重點) → 頁面；`library` 整批 (`--extra` 課件、`--course` 課程分類、最後簡體轉繁體) |
| [player.html](player.html) | 播放器頁面 (指板動畫、TAB 時間軸、逐拍表、合成吉他聲、節拍器、預備拍、循環；速度可輸入 BPM / ±1 ±5 / 原速 50~100% 按鈕，播放和測驗共用 `setBpm()`，每個 lick 的速度記在 localStorage `lickBpm`；節拍器音量滑桿 `.clickVol` 0.5~4 倍 (`CLICK_VOL`；2026-11-30 起基礎音量 ×3、總增益上限 1，播放區和測驗區各一個、同步，存 `lickClickVol`；自我測試的 `CLICK_DEST` 不套用)；錯誤清單每行有「▶ 示範」(`play` 那一列) 和「🎧 我彈的」(播放 `TM.lastTake` 這次錄音，指板同步)，`errMark()` 在指板畫紅色虛線圈，測驗跑的時候不能回放)。三種模式：內嵌單一 Lick (`window.LICK_EMBED`)、內嵌整個練習庫 (`window.LICK_LIB`)、讀旁邊的 `data/*.json` |
| [vocal2lib.py](vocal2lib.py) | ACG 歌曲 → **人聲練習庫** (男偽音女，音高 + 節奏)：抽人聲旋律軌 + GP5 歌詞 + 貝斯根音 → 樂句；加 4 組暖聲練習；輸出 `vocal_bundle.html`，見 F 節 |
| [vocal_player.html](vocal_player.html) | 人聲練習播放器 (音高圖、合成人聲示範、移調、聲區著色、麥克風即時音高線 + 評分、音域測試、測驗連續 N 次) |
| [examples/lick_side.jpg](examples/lick_side.jpg) | k001 課件的原譜圖 (使用者要求頁面直接顯示原圖，習慣原本的樣子) |
| [make_pwa.py](make_pwa.py) | 練習庫 bundle.html → iPhone / Android「加入主畫面」的 PWA 資料夾 (index.html + manifest + sw.js 離線快取 + 圖示)，見 E 節 |
| [vocal_auto.py](vocal_auto.py) | 沒有 GP 人聲軌的歌：從伴奏 mp3 自動扒人聲旋律 (需要 numpy + ffmpeg)，見 F 節 |
| [references/quiz.md](references/quiz.md) | 測驗模式細節 (接法、校正延遲、判定規則、驗證) |
| [references/vocal.md](references/vocal.md) | 人聲練習細節 |
| [examples/lick_side.js](examples/lick_side.js) | 看圖手寫 LICK 的範例 (D:\Guitar\Lick\Lick_side.jpg，C→G 滑音樂句) |

第一次使用先裝套件：`python -m pip install pyguitarpro pillow opencc-python-reimplemented -q` (bash 沒有 `pip` 指令；pillow 給 make_pwa 畫圖示、opencc 給簡轉繁)。
執行 Python 一律加 `-X utf8`，否則中文輸出會因 cp950 失敗。

## A. GP 檔 (單一 lick 或從整首歌擷取一段)

```bash
cd C:/Users/Saitor/.claude/skills/guitar-lick-analysis
python -X utf8 gp_reader.py "<檔案>"                       # 列出音軌、小節數、音符數
python -X utf8 gp2lick.py dump "<檔案>" [--track N] [--bars 21-24]   # 先看資料是否合理
python -X utf8 gp2lick.py single "<檔案>" [--track N] [--bars 21-24] --title "<名字>" -o "<scratchpad>/lick_xxx.html"
```
- 整首歌的檔案要問清楚 (或從檔名 / 使用者描述判斷) 哪一軌、哪幾小節；預設取第一個有音符的軌、全部小節。
- 產生後讀一下 `dump` 的 rows，回覆時用它整理逐拍表格；有明顯不合理 (例如指法跳很遠、技巧標錯) 就在回覆裡說明或修正 LICK 後用 `embed` 重做。
- 發佈：第一次 `Artifact quickstart (intent:"other", design_systems:false)`，再 publish，`icon:"music"`。

## B. 整批資料夾 (每首歌的 Lick练习\*.gp5 / *.gp)

```bash
python -X utf8 gp2lick.py library "<根目錄>" -o "<scratchpad>/<名稱>_lib"
```
- 根目錄底下每個子資料夾是一首歌，`Lick练习\` 裡的 `<歌名>_L<n>_<說明>_m<起>-<迄>.gp5` 是一個 lick；同資料夾的 `HushXPro练习说明.md` 裡 `### L<n>_...` 的條列說明會自動放進「這段在練什麼」。
- 輸出：`index.html` + `data/*.json` (本機用 `python -m http.server` 測)，以及 **`bundle.html` (所有資料內嵌的單一檔案)**。
- **發佈用 `bundle.html`**：Artifact 的 `files` 附檔發佈 `data/*.json` 會被 Read 權限規則擋住，所以改用單一檔案 (課件 + 基礎課 + ACG 共 837 個 lick 約 7.9 MB，上限 16 MB)。發佈前把 `<title>Lick 練習庫</title>` 改成具體名稱。
- 另外複製一份 bundle.html 到使用者的資料夾 (例 `D:\Guitar\Lick\ACG_Lick練習庫.html`)，離線雙擊就能用。
- 網址可用 `#s001-8` 直接開到第 1 首歌的第 8 個 lick；id 前綴：`k` 課件、`b` 第 1 個 `--course`、`s` 歌曲。
- 選單排序：課件 → 課程 (`index` 條目有 `course:1`) → 歌曲系列 (lick 多的在前)；上方計數顯示「N 首歌 · N 課 · N 個 Lick」。
- 歌名、課名、說明一律轉繁體顯示 (見下方「課程分類」的簡體 → 繁體)。

### 使用者的完整重建流程 (改了 player.html / gp2lick.py / 新增 lick 後)

```bash
S=<scratchpad>; cd C:/Users/Saitor/.claude/skills/guitar-lick-analysis
python -X utf8 gp2lick.py library "D:/Guitar/ACG专题资料/ACG专题资料/按歌名分类" -o "$S/acg_lib" --extra examples/lick_side.json \
  --course "D:/Guitar/奔奔老师电吉他系统基础课学习资料/奔奔史密斯电吉他系统基础课学习资料/GTP曲谱" 基礎課
cp "$S/acg_lib/bundle.html" "D:/Guitar/Lick/ACG_Lick練習庫.html"                       # 離線版
python -X utf8 make_pwa.py "$S/acg_lib/bundle.html" -o "D:/Guitar/Lick/ACG_Lick_iPhone" --name "ACG Lick 練習庫" --vocal "<人聲頁內容>"   # iPhone 版
# --vocal 一定要帶，不然 index.html 沒有「🎤 人聲練習」導覽列、sw.js 不快取 vocal.html。人聲沒改時，<人聲頁內容> = 把 repo 現有 vocal.html
# 去掉 make_pwa 的 HEAD + NAV(人聲那頁) 和 TAIL 剩下的部分 (import make_pwa 用 M.HEAD / M.NAV / M.TAIL 切)
```
預期輸出 `113 songs, 837 licks, 0 errors` (數字變了要同步改 GitHub README)。之後照 E 節推送 (先問使用者)。有打包檔 (`D:\Guitar\Lick\guitar-lick-pack_<日期>.zip`) 的話一起重包：skill 資料夾 (去掉 `__pycache__`)、iPhone 資料夾 (去掉 `.git`)、離線 HTML、README.txt、install.ps1；PowerShell `Compress-Archive` 常因檔案被鎖失敗，改用 Python `zipfile`。

## C. 譜圖 (只有圖片)

1. **讀譜**：先 Read 整張圖，再用 Pillow 放大每一小節 (`python -m pip install pillow`，`im.crop(...).resize(...)` 存到 scratchpad)。用 TAB 六條線的 y 座標判斷數字在第幾弦 (最上面 = 1 弦)。用五線譜交叉驗證音名 (吉他譜比實際聲音高一個八度)。
2. **手寫 LICK** (格式見下)，參考 [examples/lick_side.js](examples/lick_side.js)，存成 scratchpad 的 `lick_xxx.js` (`window.LICK_EMBED={...}`，可以用 `const T=1/3` 之類的運算式)。
3. `python -X utf8 gp2lick.py embed <lick_xxx.js> -o <scratchpad>/lick_xxx.html`，再發佈。

譜上符號 → `k`：`/` `\` 滑音 `slide`、`h` 搥弦 `hammer`、`p` 勾弦 `pull`、`(5)` 接連結線 → `tie`、單獨 `(7)` 幽靈音 → `pick` + voice `vel:.3`、小字 → `grace`、`b` 推弦 → 音加 `bp:[[0,0],[0.25,2]]` (拍, 半音；full = 2、1/2 = 1)、`r` 回弦 → bp 最後回到 0、`~~~` → voice `vib:<開始拍>`、`x` → voice `dead:1`、P.M. → voice `pm:1`、`<12>` → voice `harm:'natural'` + 音 `hp:12`、音頭下的點 → voice `end` 縮短。

### 「課件」分類 (看圖分析的 lick 放進練習庫)

看圖手寫的 lick 另存成 `.json`（範例 [examples/lick_side.json](examples/lick_side.json)；`.js` 裡有 `T` 之類運算式時，用 Python 把鍵加引號後 `eval(..., {'T':1/3})` 再 `json.dump`），整批時加上：
```bash
python -X utf8 gp2lick.py library "<根目錄>" -o "<輸出>" --extra examples/lick_side.json [其他.json ...]
```
會放在選單最前面的「課件」分類 (網址 `#k001-1`)。**每次重建練習庫都要帶 `--extra`**，不然課件會消失。

### 課程分類 (`--course`，例：基礎課)

一個資料夾裡「每課一個 GP 檔」的課程 (例 `001空弦练习.gp5`、`002移位Shifting 101.gp`)，用 `--course <資料夾> <分類名稱>` 做成獨立分類，排在課件之後、歌曲之前；可以給多次，第 1 個 id 是 `b001…`、第 2 個 `c001…`。**分類名稱不要寫老師的名字**（使用者要求：叫「基礎課」）。
```bash
python -X utf8 gp2lick.py library "D:/Guitar/ACG专题资料/ACG专题资料/按歌名分类" -o "<輸出>" --extra examples/lick_side.json \
  --course "D:/Guitar/奔奔老师电吉他系统基础课学习资料/奔奔史密斯电吉他系统基础课学习资料/GTP曲谱" 基礎課
```
- 同名 `.gp` / `.gp5` 只取一個 (優先 `.gp5`)；檔名只有 `019.1gp5` 這種的，借同課號另一個檔的名稱；內容 (速度 + 每小節音符數) 一樣的重複檔只留一個 (例 `022和弦扫弦Chords 202.gp` 其實是 022 綜合推弦)。
- 每課 = 選單一條；lick 清單 =「整課」+ 每 8 小節一段 (去掉頭尾空小節；13 小節以下不切；最後不足 4 小節併入前一段)。
- 多軌檔 (例 020 八度滑音)：主軌取音符最多的吉他軌 (不含 Bass)，其他吉他軌各加一條「整課（音軌名）」。
- **簡體 → 繁體**：`library` 最後會把整包 JSON (歌名、課名、系列、說明) 用 OpenCC `s2tw` 轉繁體，再把「絃」改回「弦」(`TRAD_FIX`)。需要 `python -m pip install opencc-python-reimplemented`；沒裝只會印警告、不轉。原始資料夾 / 檔名不動。
- 目前：基礎課 33 課 / 140 個 lick (網址 `#b001-1`)。**每次重建都要同時帶 `--extra` 和 `--course`**，不然分類會消失。

## D. 測驗模式（錄音介面／麥克風，播放器內建）

老師的規則：連續 N 次（預設 5）全對才過關，錯一次就歸零。能用的地方：離線版 HTML（Chrome）、https://saitor.github.io/lick/ ；claude.ai Artifact 沒有麥克風權限，不能測驗。
**改判定、校正、接法說明、或使用者問測驗 / 校正 / 錄音介面 (SSL 2+ MKII、HUSH X Pro OTG 直插、NUX MG-300 MKII) 的問題時，先讀 [references/quiz.md](references/quiz.md)**（接法、校正延遲步驟與失敗排除、`analyze()` 判定規則、麥克風模式、`__lickSelfTest` 驗證方法）。

## E. iPhone App (PWA)

```bash
python -X utf8 make_pwa.py "<輸出>/bundle.html" -o "<資料夾>" --name "ACG Lick 練習庫"
```
- 原生 App 需要 Mac + Xcode + Apple 開發者帳號，使用者是 Windows，所以做成 PWA：Safari 開網址 → 分享 → 加入主畫面，開起來像 App、可離線 (sw.js 快取)。
- **iPhone 的麥克風只在 HTTPS 下能用**，整個資料夾要放到 HTTPS 網站 (Cloudflare Pages / Netlify / GitHub Pages…)。上傳到外部網站 = 公開內容 (ACG 資料是課程教材)，先問使用者要放哪裡，不要自己發佈。
- **使用者已發佈在 GitHub Pages：https://saitor.github.io/lick/** (repo `saitor/lick`，public)。本機 git 工作目錄：舊電腦 `D:\Guitar\Lick\ACG_Lick_iPhone\`；**這台 (使用者 Saitor，2026-11-30 起) = `C:\Users\Saitor\Documents\電吉他\Lick\lick-repo\`** (git 2.56 用 winget 裝，core.autocrlf=true；`Documents\電吉他\Lick\ACG_Lick_iPhone\` 只是沒有 .git 的副本)。更新：重建 bundle → `make_pwa.py ... -o <git 工作目錄>` → 在那個資料夾 `git add -A && git commit && git push`。這台的 D:\Guitar 原始資料 (按歌名分类) 不存在，沒辦法整包重建時，可以像 MG-300 那次一樣用腳本直接修補 index.html，再照 make_pwa 的算法 (`sha1(index.html + vocal.html)[:10]`) 改 sw.js 的 CACHE。**Claude 的工作階段不能跳 GitHub 登入視窗**：第一次推送要請使用者在 VS Code 終端機 (不是聊天框) 自己跑 `git push`，登入後 Git Credential Manager 會記住。commit 作者用 `Saitor <saitor@users.noreply.github.com>`，不要用公司 email。推送前先跟使用者確認。make_pwa 要帶 `--name "ACG Lick 練習庫"` (不然 manifest 名稱會變)。repo 根目錄有手寫的 `README.md` (內容、功能、iPhone 安裝、麥克風校正)，make_pwa 不會覆蓋它；分類 / 數量變了要順便改。
- 推送後確認上線：GitHub Pages 約 1~2 分鐘部署 (沒有 `gh` 指令)，用 `curl -s "https://saitor.github.io/lick/sw.js?t=$RANDOM"` 看 `CACHE='lick-<版本>'` 是否等於 make_pwa 印出的快取版本 (背景 until 迴圈等)。iPhone 端要把 App 完全關掉重開 (第一次背景下載、第二次套用)。
- 本機測試：`python -m http.server` 在 Windows 會把 sw.js 當 text/plain，Service Worker 註冊會失敗；要自己設 `extensions_map['.js']='application/javascript'`。sw.js 在 localhost 也會註冊。
- iOS 注意：靜音開關 (initAudio 設 `navigator.audioSession.type='playback'`，連接麥克風時改 `play-and-record`)、不要用藍牙耳機 (延遲 + AirPods 會搶麥克風)、CSV 匯出在手機用分享選單。

## 樂譜顯示

TAB 時間軸上方是**五線譜 + TAB 大譜表** (player.html `drawStaff()`)：從 LICK 資料自己畫，不用原譜圖，所以所有 Lick 都有。記譜比實際聲音高八度 (高音譜號下加 8)；時值 = 到下一個起音，聲音提早結束 (斷奏、休止) 時對齊半拍格再補休止符，聲音長度 < 75% 時值就畫斷奏點；同一拍內八分以下用符槓連；和倚音一起撥的別弦音對齊到主音拍點。限制：照時間比例排 (不是出版排版)、跨拍長音不拆連結線、推弦只畫原本按的音。LICK 有 `score` (原譜圖片) 時改顯示原圖、不畫五線譜。

## LICK 格式

時間單位 = 拍 (四分音符 = 1)，第一小節開頭 = 0，三連音 `T = 1/3`。**先看清楚 swing 記號是哪一種**：
- 八分 swing (♫ = 三連音 ♩♪)：兩個八分 = 長 2/3 + 短 1/3，十六分照常。`swing:true`，計數 1 &。
- 十六分 swing (♬ = 三連音 ♪♬)：兩個十六分 = 長 1/3 + 短 1/6，八分照常。`swing16:true`，計數 1 e & a。「十六分 + 十六分 + 八分」不是平均三等分。k001 課件 (Lick_side.jpg) 曾經做成三連音 0、1/3、2/3，使用者糾正：要照**直的十六分**彈 (一拍四格 OOOX：0、1/4、1/2)，所以現在全段不搖擺。看圖做的課件遇到 swing 記號，節奏以使用者的讀法為準，不確定先問。

```js
window.LICK_EMBED = {
  title, sub, chips:[...], bpm, total,
  measures:[{start, len, ts:'4/4'}],        // 或用舊寫法 beatsPerBar:4 (自動切小節)
  score:'lick_side.jpg',                   // 選填：原譜圖片 (相對於 .json)，library 會嵌成 data URI；有它就顯示原圖、不畫五線譜
  swing, swing16, tripletMeasures:[1],      // swing=八分 swing、swing16=十六分 swing (只影響計數顯示，時間要自己算好)；tripletMeasures 計數顯示 1-trip-let
  chords:[['C',0],['G',4]], tuning:[64,59,55,50,45,40],  // 1 弦 → 6 弦 MIDI
  voices:[{ s:弦, end:結束拍, vel, vib, pm, dead, harm, sd:刷弦延遲秒,
            n:[{t, f, k:'pick|slide|hammer|pull|tie|grace|tap', fg:手指(0 空弦), bp, hp, rp:重撥, tr:輪撥}] }],
  rows:[{m, b, from, to, chord, sf, note, rh, tech:[...], fg, rest}],  // 逐拍表；from/to = 「聽這拍」範圍 (含倚音)
  notes:[{h, p}]                            // 練習重點，p 可用 <b>、<br>
}
```
- voice = 同一條弦上只撥一次的連續音 (撥 → 滑 / 搥 / 勾 / 推)；重撥另開 voice。雙音 / 和弦每條弦各一個 voice。
- 雙音裡有一條弦帶倚音時，另一條弦要和倚音**同時撥** (`t` 設成倚音的拍點)。
- tech 代碼：slide hammer pull bend vib pm harm dead ghost trem tap chord double letring staccato。

## 自動指法 (gp2lick.py)

GP 檔沒有存指法，程式用動態規劃選每個時間點的把位 (食指所在格)：一指一格 (把位 ~ 把位+3)、小指可多撐一格、換把位有代價 (滑音時代價較低)。滑音 / 延音 / 輪撥沿用前一個音的手指；推弦改用 3 指。自然泛音標「輕觸」。回覆時要說明指法是自動建議。

## 回覆格式

- 單一 lick：頁面連結、說明聲音是瀏覽器合成的破音電吉他 (不是真實錄音)、基本設定一行、逐拍表格 (位置 | 弦/格 | 音 | 節奏 | 彈法)、2~3 個練習重點、指法是建議。
- 整批：連結、幾首歌幾個 lick、怎麼選歌選段、本機離線檔位置、自動分析的限制 (指法是演算法排的、說明文字是依技巧套用的通用提示)。

## 已知限制

- 合成音色不是取樣音色；泛音、悶音、死音是近似聲音。
- PyGuitarPro 讀不到的 GP5 效果 (例如 slap、部分 tremolo bar) 會被忽略。
- 同一首歌的 .gp 和 .gp5 若是不同版本編曲，內容本來就可能不同 (已比對：同一份內容時兩種格式解析結果一致)。
- 點弦：GP 檔的點弦標記目前讀成搥 / 勾弦 (例 031 點弦課的技巧標籤顯示「搥弦 / 勾弦」，沒有「點弦」)。
- 課程切段是固定每 8 小節，不看樂句；課程檔裡的速度就是原速 (有些課 150 BPM 以上，請使用者用 % 按鈕降速)。
- 測驗判定只用合成音驗證過；快速悶音雙音 riff (例 SunnySunny L1，184 BPM) 連錄音介面模式都會誤判漏音。麥克風模式在強殘響 + 60 BPM 偶有誤判雜音。

## 範例

- `D:\Guitar\Lick\Lick_side.jpg` → https://claude.ai/artifact/3Sn5eVbV6VdsoPJHSFCunF
- `D:\Guitar\ACG专题资料\ACG专题资料\按歌名分类` (79 首 / 696 lick) → https://claude.ai/artifact/GGKyPyJf8kquD5cbHaEzNn (舊版，沒有基礎課)
- 目前完整版 (課件 1 + 基礎課 33 課 / 140 + ACG 79 首 / 696 = 837 lick)：離線版 `D:\Guitar\Lick\ACG_Lick練習庫.html`、iPhone https://saitor.github.io/lick/

## F. 人聲練習（ACG 歌手人聲版本，男偽音女）

`vocal2lib.py` (抽 GP 人聲軌 + 歌詞) + `vocal_auto.py` (沒有人聲軌的歌自動扒譜) → `vocal_player.html` (音高圖、合成人聲示範、麥克風音準 / 節奏評分)。公開版不放歌詞 (著作權)，mp3 不進 bundle / GitHub。
**做或改人聲練習前，先讀 [references/vocal.md](references/vocal.md)**（重建指令與預期數字、資料來源、變速、歌詞、聲區、判定、原曲對齊播放、羅馬拼音、自動扒譜、iPhone 人聲頁 `--vocal`）。

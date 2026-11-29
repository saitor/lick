---
name: guitar-lick-analysis
description: 分析吉他 lick / 樂句：Guitar Pro 檔 (.gp / .gp5 / .gp4 / .gp3) 或譜圖 (五線譜 + TAB 圖片)，逐拍說明彈哪條弦哪一格、什麼音、節奏、技巧 (滑音/搥勾/推弦/悶音/泛音/輪撥/點弦/倚音)、建議指法，並做成有指板動畫 + Web Audio 合成吉他聲音的互動 Artifact。也能整批處理一整個資料夾 (例如 ACG 每首歌的 Lick练习\*.gp5，或每課一個 GP 檔的課程資料夾如基礎課 GTP曲谱) 做成可選歌選段的練習庫，並發佈成 iPhone PWA (GitHub Pages)。Use when the user gives a .gp/.gp5 file, a tab image (e.g. D:\Guitar\Lick\*.jpg), or a folder of licks and asks 每一拍怎麼彈 / 是什麼音 / 節奏 / 指法 / 動畫 / 播放聲音 / 分析所有 Lick. 也做 ACG 歌曲的人聲練習庫 (男偽音女：抽 GP5 人聲旋律 + 歌詞，音高圖 + 麥克風音準 / 節奏評分，vocal2lib.py)，Use when the user asks 人聲版本 / 唱歌練習 / 偽音 / 音準 / 練唱.
---

# 吉他 Lick 分析 → 指板動畫 + 聲音

回覆一律繁體中文，**內文和結尾都要加多種 emoji** (例 🎸🎵🔥😂✅🎤🎧📱)，不要只用同一種 (使用者要求)。

## 檔案

| 檔案 | 用途 |
|---|---|
| [gp_reader.py](gp_reader.py) | 讀 GP 檔 → 統一的中間格式。.gp3/.gp4/.gp5 用 PyGuitarPro (已修好中文 utf-8 / gbk 編碼)；.gp (GP7/8) 自己解析 zip 裡的 `Content/score.gpif`。.gpx (GP6) 不支援，請使用者用 Guitar Pro 另存 .gp5 |
| [gp2lick.py](gp2lick.py) | 中間格式 → LICK 資料 (連奏串、技巧、自動指法、逐拍表格、練習重點) → 頁面；`library` 整批 (`--extra` 課件、`--course` 課程分類、最後簡體轉繁體) |
| [player.html](player.html) | 播放器頁面 (指板動畫、TAB 時間軸、逐拍表、合成吉他聲、節拍器、預備拍、循環；速度可輸入 BPM / ±1 ±5 / 原速 50~100% 按鈕，播放和測驗共用 `setBpm()`，每個 lick 的速度記在 localStorage `lickBpm`；節拍器音量滑桿 `.clickVol` 0.5~4 倍 (`CLICK_VOL`，播放區和測驗區各一個、同步，存 `lickClickVol`；自我測試的 `CLICK_DEST` 不套用)；錯誤清單每行有「▶ 示範」(`play` 那一列) 和「🎧 我彈的」(播放 `TM.lastTake` 這次錄音，指板同步)，`errMark()` 在指板畫紅色虛線圈，測驗跑的時候不能回放)。三種模式：內嵌單一 Lick (`window.LICK_EMBED`)、內嵌整個練習庫 (`window.LICK_LIB`)、讀旁邊的 `data/*.json` |
| [vocal2lib.py](vocal2lib.py) | ACG 歌曲 → **人聲練習庫** (男偽音女，音高 + 節奏)：抽人聲旋律軌 + GP5 歌詞 + 貝斯根音 → 樂句；加 4 組暖聲練習；輸出 `vocal_bundle.html`，見 F 節 |
| [vocal_player.html](vocal_player.html) | 人聲練習播放器 (音高圖、合成人聲示範、移調、聲區著色、麥克風即時音高線 + 評分、音域測試、測驗連續 N 次) |
| [make_pwa.py](make_pwa.py) | 練習庫 bundle.html → iPhone / Android「加入主畫面」的 PWA 資料夾 (index.html + manifest + sw.js 離線快取 + 圖示)，見 E 節 |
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
  --course "<基礎課 GTP曲谱 資料夾>" 基礎課
cp "$S/acg_lib/bundle.html" "D:/Guitar/Lick/ACG_Lick練習庫.html"                       # 離線版
python -X utf8 make_pwa.py "$S/acg_lib/bundle.html" -o "D:/Guitar/Lick/ACG_Lick_iPhone" --name "ACG Lick 練習庫"   # iPhone 版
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
  --course "<基礎課 GTP曲谱 資料夾>" 基礎課
```
- 同名 `.gp` / `.gp5` 只取一個 (優先 `.gp5`)；檔名只有 `019.1gp5` 這種的，借同課號另一個檔的名稱；內容 (速度 + 每小節音符數) 一樣的重複檔只留一個 (例 `022和弦扫弦Chords 202.gp` 其實是 022 綜合推弦)。
- 每課 = 選單一條；lick 清單 =「整課」+ 每 8 小節一段 (去掉頭尾空小節；13 小節以下不切；最後不足 4 小節併入前一段)。
- 多軌檔 (例 020 八度滑音)：主軌取音符最多的吉他軌 (不含 Bass)，其他吉他軌各加一條「整課（音軌名）」。
- **簡體 → 繁體**：`library` 最後會把整包 JSON (歌名、課名、系列、說明) 用 OpenCC `s2tw` 轉繁體，再把「絃」改回「弦」(`TRAD_FIX`)。需要 `python -m pip install opencc-python-reimplemented`；沒裝只會印警告、不轉。原始資料夾 / 檔名不動。
- 目前：基礎課 33 課 / 140 個 lick (網址 `#b001-1`)。**每次重建都要同時帶 `--extra` 和 `--course`**，不然分類會消失。

## D. 測驗模式（錄音介面／麥克風，播放器內建）

老師的規則：連續 N 次（預設 5）全對才過關，錯一次就歸零；30 分鐘課程 = 20 分鐘練習 + 10 分鐘測驗，時間到沒過就記 FAIL。
- **可以用的地方**：離線版 HTML（Chrome 直接開檔或 localhost）、iPhone PWA (https://saitor.github.io/lick/)。claude.ai 的 Artifact 不行：沒有麥克風權限 (此帳號的 capability 只有 dictation，不是原始音訊)。
- 使用者的介面：**SSL 2+ MKII**。吉他接 Input 1 + 按 INST、+48V 關、GAIN 讓電平 -12 ~ -6 dBFS、耳機接 SSL 用 MONITOR MIX 直接監聽、Loopback 要關、瀏覽器輸入選 SSL 的 Input 1（左）。頁面裡的「第一次使用」有完整步驟。
- **使用者的吉他：Donner HUSH X Pro** (無頭旅行吉他，內建效果；輸出 6.3 mm、3.5 mm、USB-C / OTG)。**已實測可以用 OTG 線直接接 iPhone 當 USB 錄音介面** (GarageBand 錄得到 → Safari / PWA 也收得到)，這是 iPhone 上最準的接法：
  - 一般 USB-C 線不行，要 OTG 線；Lightning iPhone 用「Lightning 對 USB 3 相機轉接器」。先關 GarageBand 等錄音 App (搶輸入)。
  - 「來源」選 **錄音介面／USB 直插** (`iface` 模式：不經 3.5 kHz 低通、用一般判定門檻、一般節拍器聲)；「輸入」選 USB／吉他 (`tmListDevices` 會自動選名稱含 ssl / nux / mg-300 (輸入和輸出) 或 donner / hush / usb (輸入) 的裝置，iOS 通常本來就自動切到 USB)；聲道「兩個混合」(手機上 `tmCh` 預設 mix)。
  - 吉他音量中間、音色乾淨少殘響延遲；耳機插吉他 3.5 mm 孔 (零延遲監聽)，節拍器從手機喇叭；網頁監聽不用勾。
  - 校正：撥 8 下空弦 (喇叭聲不會進 USB，不能用「保持安靜」法)；校正值存在 `lickLatency` (與麥克風分開)。
  - 頁面：手機上選錄音介面時顯示 `#helpUsb` (USB 直插步驟)，電腦上顯示 `#helpIface` (SSL 步驟)，麥克風模式顯示 `#helpMic` (裡面也提示有 USB 的吉他改用直插)。
  - **NUX MG-300 MKII** (使用者的 USB 綜合效果器，2026-11-30 加入；48 kHz，電腦用 USB-C、手機用 OTG，自己用 9V 變壓器供電)：說明 `#helpMg` 在「錄音介面／USB 直插」時電腦和手機都顯示。重點：機器上 GLOBAL SETTING → MIC & USB → USB AUDIO 的 **LOOPBACK 要 OFF** (不然節拍器被錄回去，校正也會錯)、MODE 用 NORMAL、IN / OUT 調錄音和播放音量；耳機插 MG-300 的 PHONES；音色要乾淨、關 Delay / Reverb。輸入名稱含 nux / mg-300 時聲道自動設「兩個混合」(`isMgDev()`，NORMAL 模式左右都是效果聲；使用者手動改過聲道就不再自動改 `TM.chSet`)。QuickTone 可以把 USB 路由改成 DRY OUT (DI + 效果聲同時錄)，說明書沒寫哪個聲道是乾淨 DI，請使用者切 Input 1 / 2 試。Windows 找不到裝置時裝 NUX 官網的驅動。**實測 (2026-11-30，Windows + Chrome，線上版)**：Windows 裡的裝置名稱是「麥克風 (2- NUX MG-300V2)」(會被 `/nux|mg-?300/` 自動選到)，連接成功、電平有反應 (一開始 -19 dBFS 偏小，請使用者調 USB AUDIO IN)，校正延遲 **28 ms**。判定準不準 (漏音 / 雜音 / 音高) 還沒回報；DRY OUT 哪個聲道是乾淨 DI 也還不知道。
  - 藍牙不用：HUSH X Pro 的 Bluetooth 是把手機音樂播進吉他，不是把吉他聲音傳出去，而且延遲不穩。不插電直接用手機麥克風收也行但很小聲 (實心琴身)，搥勾、泛音、悶音容易判漏音。
- 流程：連接錄音介面／麥克風 → **校正延遲**（見下方）→ 調音器 → 選速度 → 練習（每次給回饋）或正式測驗（預備拍後連續循環，中間休息一小節）。
- **速度**：測驗速度 = 播放速度 (`setBpm()` 共用)，可輸入 BPM、±1/±5、原速 50~100%；測驗中改速度會停止測驗。慢速 PASS 後提示 +5 BPM。紀錄 / CSV 會記 BPM。建議 60~70% 開始，PASS 後每次 +5 往原速推。

### 校正延遲（每台裝置、每種接法都要做一次）

**為什麼要校正**：聲音從喇叭／耳機出來、再被錄進來都有延遲 (電腦 + SSL 約 10~40 ms，iPhone 可能 50~150 ms)。沒校正時所有音都會被判「拖拍」，而且拖的毫秒數差不多 (例如每個音都拖拍 80~100 ms) → 先懷疑沒校正。畫面「延遲」顯示「未校正」也是。

**做法**：連接後按「校正延遲」→ 節拍器 ♩90 響 12 下：
| 接法 | 怎麼做 |
|---|---|
| SSL 錄音介面 + 耳機 | 前 4 下先聽，**第 5 下開始每下撥一次空弦 (共 8 下)**，左手輕輕止音讓聲音短、乾淨 |
| iPhone + **吉他 USB 直插** (HUSH X Pro + OTG 線) | 跟 SSL 一樣，第 5 下開始撥 8 下空弦；節拍器從手機喇叭聽 (不會被 USB 錄到，所以不能保持安靜) |
| 手機 + **喇叭** | **保持安靜、不要彈**，手機會直接錄到喇叭的節拍器聲自己算 (round-trip 剛好就是要補的延遲)。音量開大一點 |
| 手機 + 有線耳機 | 跟 SSL 一樣，第 5 下開始跟著撥 8 下空弦；手機放在音箱前 30~50 cm |

**結果**：
- 成功：顯示「校正完成：延遲 xx ms（8 下的差距 yy ms）」，值存在 localStorage (錄音介面 `lickLatency`、麥克風 `lickLatencyMic`，分開存)。差距 > 60 ms 會建議再校正一次。
- 失敗「只收到 N 下」(要 ≥ 5 下)：SSL → GAIN 太小 / 輸入聲道選錯 / INST 沒按；USB 直插 → 輸入沒選到 USB (還在 iPhone 麥克風)、吉他音量太小、GarageBand 沒關；喇叭 → 音量太小、環境太吵；耳機 → 撥太小聲、手機離音箱太遠，或撥的時機差太多 (要在 ±300 ms 內)。
- **要重新校正**：換電腦／手機、換耳機↔喇叭、換藍牙↔有線、改音訊緩衝設定、iOS 更新後。藍牙耳機延遲會變動，不要用。
- 驗證：校正後用「練習」彈幾次。有錯時訊息後面若一直出現「整體平均拖 xx ms」(平均偏差 ≥ 20 ms 才會顯示)，而且自己確定沒拖拍 → 再校正一次。

**原理 (`tmCalibrate()`)**：在 T0+i×(60/90) 排 12 下節拍器，從第 3.5 下起錄到第 12 下；用跟判定一樣的 `onsets()` 找起音，第 5~12 下各取 ±300 ms 內最近的起音，延遲 = 取中位數 (不怕一兩下沒撥到或多撥)。之後每次判定 `grab(S-pre+latency, …)` 把錄音往前對齊。麥克風模式校正時節拍器用原本的 1.3/1.9 kHz 聲 (`CLICK_HI=false`)，會通過 3.5 kHz 低通被錄到。
- 判定（`analyze()`）：
  - 起音 = 頻譜通量峰值 **且** 能量上升 ≥ 3 dB（滑音 / 推弦 / 抖音只有音高變化，不算起音）。
  - 每個撥弦音要在容許範圍內有起音（寬鬆 ±80 / 標準 ±55 / 嚴格 ±35 ms）→ 否則「漏音」或「搶拍 / 拖拍」。
  - 多出來、夠大聲的起音 →「雜音」（沒護弦 / 碰到別的弦）；連奏音、推弦、抖音、和弦刷弦 50 ms 內不算。
  - 休止段 (所有 voice 都結束) 120 ms 後音量要降到參考音量 -20 ~ -30 dB 以下 →「止音」。
  - 單音（同時沒有別的弦在響）用 YIN 測音高，誤差 > ±25 / 35 / 50 音分（推弦 +15、抖音 +25）→「音高」，差半音以上顯示「音彈錯：聽到 X 應該是 Y」。和弦 / 雙音不檢查音高。
- 錯誤會列出「M2 · 第 3 拍」並在 TAB 上畫紅色 ✕；紀錄存在瀏覽器 localStorage，可匯出 CSV。
- **來源選「手機／電腦麥克風」**（手機預設，選擇存在 localStorage `lickSrc`）時：
  - 只收單聲道、不開網頁監聽 (避免喇叭回授)；延遲另存 `lickLatencyMic`。用喇叭時校正不用彈 (手機聽節拍器 loopback 自己算，round-trip 剛好就是要補的延遲)。
  - 測驗中的節拍器改成 8.5 kHz「滴」聲，分析前經過 4 階低通 3.5 kHz 濾掉 → 不戴耳機也不會被當成雜音。校正時用原本的節拍器聲。
  - `micPreset()`：止音放寬 6 dB、雜音放寬 3 dB；能量上升不足 3 dB (≥1 dB) 的「弱起音」只用來對應該彈的音，不算雜音 (房間殘響讓前一個音還在響)。
  - 調整用 hook：`__setMic(截止Hz, 滴聲Hz)`、`__setOn(上升dB, 通量g, 通量m)`、`window.__dbg=[]` 會收集被拒絕的起音候選。
- 改判定邏輯後用 `await __lickSelfTest({bpm, shift:{voice:秒}, drop:[voice], detune:{voice:半音}, noiseAt:拍, level, mic:true, room:0~0.55, clickGain})`
  (`mic` 模擬手機：房間殘響 + 喇叭高音節拍器 + 同樣低通) 在瀏覽器 console 驗證：合成音「完美彈奏」要 0 錯，注入的錯誤要被抓到。（只能在 localhost / 檔案開啟時用 chrome 工具跑）

## E. iPhone App (PWA)

```bash
python -X utf8 make_pwa.py "<輸出>/bundle.html" -o "<資料夾>" --name "ACG Lick 練習庫"
```
- 原生 App 需要 Mac + Xcode + Apple 開發者帳號，使用者是 Windows，所以做成 PWA：Safari 開網址 → 分享 → 加入主畫面，開起來像 App、可離線 (sw.js 快取)。
- **iPhone 的麥克風只在 HTTPS 下能用**，整個資料夾要放到 HTTPS 網站 (Cloudflare Pages / Netlify / GitHub Pages…)。上傳到外部網站 = 公開內容 (ACG 資料是課程教材)，先問使用者要放哪裡，不要自己發佈。
- **使用者已發佈在 GitHub Pages：https://saitor.github.io/lick/** (repo `saitor/lick`，public)。本機 git 工作目錄：舊電腦 `D:\Guitar\Lick\ACG_Lick_iPhone\`；**這台 (使用者 Saitor，2026-11-30 起) = `C:\Users\Saitor\Documents\電吉他\Lick\lick-repo\`** (git 2.56 用 winget 裝，core.autocrlf=true；`Documents\電吉他\Lick\ACG_Lick_iPhone\` 只是沒有 .git 的副本)。更新：重建 bundle → `make_pwa.py ... -o <git 工作目錄>` → 在那個資料夾 `git add -A && git commit && git push`。這台的 D:\Guitar 原始資料 (按歌名分类) 不存在，沒辦法整包重建時，可以像 MG-300 那次一樣用腳本直接修補 index.html，再照 make_pwa 的算法 (`sha1(index.html + vocal.html)[:10]`) 改 sw.js 的 CACHE。**Claude 的工作階段不能跳 GitHub 登入視窗**：第一次推送要請使用者在 VS Code 終端機 (不是聊天框) 自己跑 `git push`，登入後 Git Credential Manager 會記住。commit 作者用 `Saitor <saitor@users.noreply.github.com>`。推送前先跟使用者確認。make_pwa 要帶 `--name "ACG Lick 練習庫"` (不然 manifest 名稱會變)。repo 根目錄有手寫的 `README.md` (內容、功能、iPhone 安裝、麥克風校正)，make_pwa 不會覆蓋它；分類 / 數量變了要順便改。
- 推送後確認上線：GitHub Pages 約 1~2 分鐘部署 (沒有 `gh` 指令)，用 `curl -s "https://saitor.github.io/lick/sw.js?t=$RANDOM"` 看 `CACHE='lick-<版本>'` 是否等於 make_pwa 印出的快取版本 (背景 until 迴圈等)。iPhone 端要把 App 完全關掉重開 (第一次背景下載、第二次套用)。
- 本機測試：`python -m http.server` 在 Windows 會把 sw.js 當 text/plain，Service Worker 註冊會失敗；要自己設 `extensions_map['.js']='application/javascript'`。sw.js 在 localhost 也會註冊。
- iOS 注意：靜音開關 (initAudio 設 `navigator.audioSession.type='playback'`，連接麥克風時改 `play-and-record`)、不要用藍牙耳機 (延遲 + AirPods 會搶麥克風)、CSV 匯出在手機用分享選單。

## LICK 格式

時間單位 = 拍 (四分音符 = 1)，第一小節開頭 = 0，三連音 `T = 1/3`。Swing 的八分音符對 = 長 2/3 + 短 1/3；「十六分 + 十六分 + 八分」在 swing 中剛好三等分。

```js
window.LICK_EMBED = {
  title, sub, chips:[...], bpm, total,
  measures:[{start, len, ts:'4/4'}],        // 或用舊寫法 beatsPerBar:4 (自動切小節)
  swing, tripletMeasures:[1],               // 計數顯示 1-trip-let 的小節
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

- `D:\Guitar\Lick\Lick_side.jpg`
- `D:\Guitar\ACG专题资料\ACG专题资料\按歌名分类` (79 首 / 696 lick) (舊版，沒有基礎課)
- 目前完整版 (課件 1 + 基礎課 33 課 / 140 + ACG 79 首 / 696 = 837 lick)：離線版 `D:\Guitar\Lick\ACG_Lick練習庫.html`、iPhone https://saitor.github.io/lick/

## F. 人聲練習（ACG 歌手人聲版本，男偽音女：音高 + 節奏）

```bash
python -X utf8 vocal2lib.py "D:/Guitar/ACG专题资料/ACG专题资料/按歌名分类" -o "<scratchpad>/vocal_lib"
cp "<scratchpad>/vocal_lib/vocal_bundle.html" "D:/Guitar/Lick/ACG_人聲練習.html"     # 離線版
python -X utf8 vocal2lib.py dump "<song.gp5>"      # 檢查某首的人聲軌 / 歌詞對齊
```
預期輸出 `37 songs (17 with lyrics, 3 male), 1349 phrases, 4 warmups, 0 errors` (約 1.3 MB；掃描要 3~5 分鐘)。只改 vocal_player.html 時不用重掃：把舊 bundle 裡的 `window.VOCAL_LIB=…;` 換進新 player 的 `/*VOCAL_LIB*/` 即可。
- **資料來源**：每首歌資料夾裡的完整 .gp5 (不是 Lick练习)，.gp5 沒有人聲軌才找 .gp (GP7：音符用 gp_reader，歌詞 `<Lyrics><Line><Text>` + `<Offset>`、變速 MasterTrack Tempo automation 直接讀 gpif)。人聲軌 = 軌名符合 `vocal|voice|voive|vox|主旋律|曲调|^旋律$` 且不含 backup/chorus/harmon/bass/guitar/staff 2 的第一軌。
- **沒收錄的歌 (2026-11-27 檢查，84 個資料夾)**：47 首的 GP 只有吉他 / 貝斯 / 鼓等樂器軌、沒有人聲旋律 (例 KiLLKiSS、春日影、迷星叫、前前前世、Girls Band Cry 全部、孤獨搖滾的 ReRe / 不會唱情歌 / 分身…)，抽不出來；另外 若能化作星座滑棒片段 (人聲只有幾個音)。要收這些歌需要從原曲 / 伴奏 mp3 自動扒人聲旋律 (尚未做)。
- **變速**：GP5 mix table / GP7 automation 的變速做成 tempo map；每句記 `bpm` (這句的原速) 和 `sec` (這句開頭在 GP 時間的秒數)，歌的 `tempo` = 佔最多拍的速度。播放器一拍秒數 = 60 / (這句原速 × 使用者速度 / 歌曲速度)。
- **歌詞**：GP5 `song.lyrics` 第 1 行 (trackChoice 要等於人聲軌)，從 startingMeasure 起每個「有音、非連結線」的 beat 分一個音節 (空白 / `-` 分隔)。已驗證孤獨東京「ひ と り ぼっ ち とう きょう」對齊正確。
- **八度修正**：人聲軌音高中位數 < 57 或 > 76 時整首移八度 (Louder、相遇天使、輕飄飄時間 +12；千本櫻、吉他與孤獨與藍色星球 −12)，頁面副標會註明。
- **男聲原曲** (`MALE` 清單：直到世界的盡頭、好想大聲說愛你、天馬座幻想；漸漸被你吸引是 ZARD 女聲) 放在選單最後「男聲原曲（真聲練習）」。
- **樂句**：休止 ≥ 1 拍 (或 ≥ 0.5 拍且已 ≥ 2 小節) 斷句，最長約 8 小節，太短 (< 4 音或 < 2 拍) 併到下一句。網址 `#v001-3` (歌) / `#w001-1` (暖聲)。
- **聲區** (男生預設)：真聲上限 E4、偽音區從 A4，中間是換聲區；音域測試記錄「最低音 / 真聲上限 / 偽音最高」後自動設定並建議移調 (最高音留 1 半音餘裕)。設定存 localStorage `vocalCfg`，每首移調 `vocalShift`、速度 `vocalBpm`、紀錄 `vocalLog`。
- **判定** (`evaluate()`)：YIN (2:1 降取樣，70~1100 Hz) 每 1024 點一格。音準 = 音符中段的有聲格裡，音分誤差在 ±70/50/35 (寬鬆/標準/嚴格) 內的比例 ≥ 50% 或中位數在範圍內；短音 (< 0.2 s) 只要有一格準。節奏：休止後的音看「出聲時間」，音高改變的連音看「到達目標音 ±50 音分的時間」，同音連音不判；容許 ±180/130/90 ms。過關 = 整句 OK 的音 ≥ 70/85/95%。「只練節奏（唸嗒）」模式用能量起音 (上升 ≥ 8 dB) 對每個音，多唸也算錯。
- **聽的方式**：耳機 → 跟唱時聽得到合成人聲示範 + 貝斯；喇叭 → 跟唱時只有 8.5 kHz 節拍器 (麥克風路徑 4 階低通 3.5 kHz 濾掉)。延遲各自存 `vocalLatency_hp` / `vocalLatency_spk`；校正 = 12 下節拍器，耳機從第 5 下唸「嗒」、喇叭保持安靜。
- **驗證** (localhost 開 bundle，console)：用合成音高格 (`MIC.frames=[{t,m,db}]`) 跑所有歌每 3 句：完美 0 錯 458/458；抽掉一音、唱錯一個半音都抓到；整體晚 200 ms / 偏低 80 音分都判失敗；晚 60 ms 454/458 通過。只用合成資料驗證，真人聲 (氣聲、子音、抖音) 還沒實測。
- claude.ai Artifact 只能聽示範 (沒有麥克風)；評分要用離線 HTML (Chrome) 或 HTTPS 網站。
- **iPhone App 的人聲頁**：`make_pwa.py ... --vocal "<scratchpad>/vocal_lib/ACG人聲練習.html"` (去掉 doctype/html/head/body 的版本，vocal_bundle.html 不能直接用) → 多一頁 `vocal.html`，兩頁最上方有「🎸 吉他 Lick ｜ 🎤 人聲練習」切換列，sw.js 一起快取。**之後重建 PWA 每次都要帶 `--vocal`**，不然人聲頁的切換列會消失 (vocal.html 檔案會留著但沒更新)。已上線：https://saitor.github.io/lick/vocal.html
- **原曲 / 伴奏播放**：mp3 是商業錄音，**不放進 bundle、不推到 GitHub**。使用者從自己的裝置選：電腦「選擇『按歌名分类』資料夾」(webkitdirectory，依資料夾名稱 `dir` 對應，`classify()` 分原曲 / 伴奏：伴奏優先「无人声 / 消人声」，其次「伴奏」且不是「无吉他 / 无贝斯」；原曲優先檔名含「原曲」)；iPhone「選擇這首的 mp3」(從「檔案」App)。選到的檔存在 IndexedDB `vocalAudio` (key = `dir|orig/inst`)，對齊結果存 localStorage `vocalAlign` (key = `dir|kind|檔案大小`)。
- **自動對齊** (`alignAudio()`)：OfflineAudioContext 22.05 kHz 解碼 → 每 10 ms 起音強度 (能量 + 一階差分能量的 log 正向變化，減 0.5 s 移動平均) ↔ 資料裡的 `on` (GP 所有軌含鼓、人聲的起音時間差分，0.01 s，鼓權重 2)。粗搜開頭偏移 −30~+60 s (0.03 s) × 速度 0.98~1.02，取前 8 個局部峰值；有原唱時對每個候選用 YIN 量錄音在 GP 人聲長音中間的音高，音級一致比例最高且 ≥ 1.6 倍才換掉節奏分數最高的 (節奏差整拍時分不出來)；再細搜 ±0.05 s，每句 ±0.15 s 微調 + 三句中位數平滑。可信度 = (最佳分數 − 平均) / 標準差：≥ 6 高、≥ 3.5 中。手動微調 ±10 / 50 ms、±1 拍、±1 小節。
- **同步播放**：`<audio>` + `preservesPitch` (降速不變調) 經 MediaElementSource 進 Web Audio (iOS 音量)；playbackRate = k × 使用者速度比例；每 200 ms 比對 `el.currentTime` 與節拍時鐘，> 0.25 s 跳轉、> 20 ms 微調速度 ±5%。iOS 計時器裡的 play() 會被擋 → 按鈕事件裡先靜音播一下 (`audUnlock`)。移調時原曲不變調。喇叭模式跟唱不播 (會被麥克風收)。
- **驗證** (2026-11-27，用資料夾裡的 mp3，localhost CORS 伺服器 + `__audURL(url, kind)` 測試 hook)：孤獨東京 70% 速度實際播放，原曲與節拍時鐘差 ±3 ms；對齊後原曲在 GP 人聲長音中間測到的音級跟譜一致 50~83% (錯位時 5~20%)。
- **羅馬拼音** (`romaji()`，播放器端轉，不改資料)：平假名 / 片假名 → 常用拼法 (shi chi tsu fu ji，拗音 kya / sha / cho，外來音 fa ti)；促音「っ」把下一個子音重複 (っち → tchi)，單獨一個音符只有「っ」時顯示「(停)」；長音「ー」重複前一個母音；標點去掉；は / へ 一律 ha / he (不判斷助詞)。少數漢字歌詞用 `KANJI` 表 (EVA)。顯示在音高圖歌詞下方、逐音表「念法」欄、目前歌詞旁、圖下方整句念法 (休止處用 / 分開)；勾選「羅馬拼音」開關 (`cfg.ro`)。
- **自動扒譜** ([vocal_auto.py](vocal_auto.py)，需要 numpy + ffmpeg)：GP 沒有人聲軌的歌。
  ```bash
  python -X utf8 vocal_auto.py all "<按歌名分类>" -o "D:/Guitar/Lick/vocal_auto"      # 每首一個 json (40 首約 5 分鐘)
  python -X utf8 vocal_auto.py check "<有 GP 人聲軌的歌曲資料夾>"                      # 扒完跟譜比對準確度
  python -X utf8 vocal2lib.py "<按歌名分类>" -o "<輸出>" --auto "D:/Guitar/Lick/vocal_auto"
  ```
  預期 `72 songs (17 with lyrics, 5 male, 35 auto), 3122 phrases`。**重建人聲庫都要帶 `--auto`**，不然自動扒譜的 35 首會消失。
  - **音源**：這批課程的「伴奏」= 去掉吉他、**保留人聲**的練習伴奏 (不是卡拉 OK)；「无人声 / 消人声」才是沒人聲。所以 原曲 − 伴奏 得到的是吉他，不能用來分離人聲。扒譜直接用「无吉他 / 消吉他」> 「伴奏」> 原曲 (`pick_source`)。
  - **方法**：主旋律音高 (`melody_pitch`：STFT 開根號振幅、1~8 倍頻加權 0.8^h 加總的 salience，MIDI 55~86 (男聲 45~79) 每 0.2 半音一格，動態規劃找連續路徑，salience 最低 30% 當無聲) → GP 起音對齊 (同播放器的方法，FFT 互相關；**包絡每格要 220.5 點**，用 220 會有 0.23% 時間比例誤差) + 每小節 ±0.12 s 微調 → 以 16 分音符格量化 (格中間 60% 有聲 ≥ 50%、取中位數；跟附近中位數差 > 9 半音移八度；同音高相連的格合併，能量回升 ≥ 3 dB 斷開)。
  - **準確度** (2026-11-27，拿有 GP 人聲軌的 5 首比：孤獨東京、花之塔、Louder、翻轉岩石、千本櫻)：GP 有音的 16 分格裡 86% 有扒到音、61% 音級正確、起音 74% 對上、多扒 20%。頁面標「自動扒譜・僅供參考」並提示搭配原曲。
  - **不收**：純演奏曲 (名偵探柯南獨奏、超級瑪利、十代のテーマ)；扒到 < 350 個音 (木吉他版的伴奏其實沒有人聲：栞、翻轉岩石木吉他版、青春症候群木吉他、未聞花名)；對齊偏移碰到搜尋邊界 (迪迦 奇蹟再現)。
- **歌詞與著作權** (2026-11-27 使用者決定)：GP 檔帶的歌詞受著作權保護，**公開版 (GitHub Pages) 不放歌詞**：`python -X utf8 vocal2lib.py strip <完整 bundle> <公開 bundle>` 拿掉音符第 4 欄與 `lyr`，歌曲標 `lyricsRemoved`；離線版 `D:\Guitar\Lick\ACG_人聲練習.html` 保留歌詞。make_pwa 的 `--vocal` 要給**公開版** (去掉 doctype 的)。不要從網路抓或自己打出整首歌詞。
- **歌詞（自己貼上）** (`applyUserLyrics()`)：使用者貼假名歌詞 → `splitLyrics()` 拆音節 (已用空白分好、七成以上是單一音節就照空白分；否則逐字拆，小寫假名 / っ / ー 黏到前一個字) → 從「第 N 個音」起依全曲音符順序對上，`skip` 的音不給字。存 localStorage `vocalLyrics[dir] = {text, start, skip}`，會蓋過譜上的歌詞。逐音表有「略過」按鈕，另有「往前／往後一個音」。

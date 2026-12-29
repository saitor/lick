---
name: guitar-lick-analysis
description: 分析吉他 lick / 樂句：Guitar Pro 檔 (.gp / .gp5 / .gp4 / .gp3) 或譜圖 (五線譜 + TAB 圖片)，逐拍說明彈哪條弦哪一格、什麼音、節奏、技巧 (滑音/搥勾/推弦/悶音/泛音/輪撥/點弦/倚音)、建議指法，並做成有指板動畫 + Web Audio 合成吉他聲音的互動 Artifact。也能整批處理一整個資料夾 (例如 ACG 每首歌的 Lick练习\*.gp5，或每課一個 GP 檔的課程資料夾如基礎課 GTP曲谱) 做成可選歌選段的練習庫，並發佈成 iPhone PWA (GitHub Pages)。Use when the user gives a .gp/.gp5 file, a tab image (e.g. D:\Guitar\Lick\*.jpg), or a folder of licks and asks 每一拍怎麼彈 / 是什麼音 / 節奏 / 指法 / 動畫 / 播放聲音 / 分析所有 Lick. 也做 ACG 歌曲的人聲練習庫 (男偽音女：抽 GP5 人聲旋律 + 歌詞，音高圖 + 麥克風音準 / 節奏評分，vocal2lib.py)，Use when the user asks 人聲版本 / 唱歌練習 / 偽音 / 音準 / 練唱. 也做同一批歌曲的電鋼琴練習頁 (piano2lib.py，鍵盤動畫 + 右手指法 + MIDI 測驗)，Use when the user asks 電鋼琴 / 鋼琴版本 / MIDI 鍵盤.
---

# 吉他 Lick 分析 → 指板動畫 + 聲音

回覆一律繁體中文，**內文和結尾都要加多種 emoji** (例 🎸🎵🔥😂✅🎤🎧📱)，不要只用同一種 (使用者要求)。

**路徑**：指令裡的 `<SKILL>` = 這個 skill 資料夾 (本檔所在處)，`<scratchpad>` = 工作階段的暫存資料夾；`<GP根目錄>`、`<課程資料夾>`、`<離線版>`、`<git 工作目錄>` 等是使用者電腦上的位置。**實際路徑、兩台電腦各能做什麼、skill 同步、推送步驟都在 [references/machines.md](references/machines.md)**：在使用者電腦上執行、改 skill 或推送前先讀它。沒有原始 GP 資料的環境 (新電腦、雲端) 不能整包重建。

## 檔案

| 檔案 | 用途 |
|---|---|
| [gp_reader.py](gp_reader.py) | 讀 GP 檔 → 統一的中間格式。.gp3/.gp4/.gp5 用 PyGuitarPro (已修好中文 utf-8 / gbk 編碼)；.gp (GP7/8) 自己解析 zip 裡的 `Content/score.gpif`。.gpx (GP6) 不支援，請使用者用 Guitar Pro 另存 .gp5 |
| [gp2lick.py](gp2lick.py) | 中間格式 → LICK 資料 (連奏串、技巧、自動指法、逐拍表格、練習重點) → 頁面；`library` 整批 (`--extra` 課件、`--course` 課程分類、最後簡體轉繁體) |
| [player.html](player.html) | 播放器頁面 (指板動畫、TAB + 五線譜、逐拍表、合成吉他聲、節拍器、速度、測驗、**跟原曲 / 無吉他伴奏 mp3 一起播**)，細節見 [references/player.md](references/player.md) |
| [vocal2lib.py](vocal2lib.py) | ACG 歌曲 → **人聲練習庫** (男偽音女，音高 + 節奏)，見 F 節；`song_timing()` / `pc_timeline()` 也給 gp2lick 的 library 算 Lick 在原曲的位置 |
| [vocal_player.html](vocal_player.html) | 人聲練習播放器 (音高圖、合成人聲示範、移調、聲區著色、麥克風即時音高線 + 評分、音域測試、測驗連續 N 次) |
| [vocal_auto.py](vocal_auto.py) | 沒有 GP 人聲軌的歌：從伴奏 mp3 自動扒人聲旋律 (需要 numpy + ffmpeg)，見 F 節 |
| [piano2lib.py](piano2lib.py) | 同一批 Lick → **電鋼琴練習頁** (吉他技巧轉成鋼琴、右手建議指法)，輸出 piano_bundle.html；見 [references/piano.md](references/piano.md) |
| [piano_player.html](piano_player.html) | 電鋼琴播放器 (鍵盤動畫、五線譜 + 鋼琴捲軸、合成鋼琴聲、MIDI / 錄音介面 / 麥克風測驗、跟原曲一起播) |
| [interval_player.html](interval_player.html) | **音程練習頁** (聽兩個合成吉他音選音程、分階段 ①～⑩、上行 / 下行 / 同時、答錯可比較、指板畫出兩個音、各音程正確率、參考歌可自訂)；固定頁面沒有資料，make_pwa 每次自動輸出成 interval.html，見 H 節 |
| [make_pwa.py](make_pwa.py) | 練習庫 bundle.html → iPhone / Android「加入主畫面」的 PWA 資料夾 (index.html + piano.html + vocal.html + interval.html + manifest + sw.js 離線快取 + 圖示)，見 E 節 |
| [examples/lick_side.js](examples/lick_side.js) | 看圖手寫 LICK 的範例 (Lick_side.jpg，課件第 1 句 C→G 滑音樂句)；`.json` 版給 `--extra` 用 |
| [examples/lick_bend.js](examples/lick_bend.js) | 課件第 2 句 C→G 推弦樂句 (全音推弦、預推、放回、倚音雙音、三十二分滑音)；`.json` 版給 `--extra` 用 |
| [examples/lesson_set2.py](examples/lesson_set2.py) | 課件第 3～13 句 (課程頻道的 11 張譜圖)：看圖寫的音符 → `build_lick` 自動產生指法 / 逐拍表，輸出 `examples/lesson2_01～11.json`；新增看圖課件建議照這個做法 |
| [examples/theory_set.py](examples/theory_set.py) | 課件「樂理」組 (`k002`，12 句)：沒有節奏的指板圖 / 練習表 (四度圈、順階三和弦、音階、琶音) 排成可播放的練習，輸出 `examples/theory_*.json`；新的樂理內容加在這裡 |
| [examples/lesson_set3.py](examples/lesson_set3.py) | 課件第 14 句起 (共用 lesson_set2 的 `n()` / `song()`)，輸出 `examples/lesson3_*.json`；之後新的看圖課件加在這裡 |
| [references/machines.md](references/machines.md) | 路徑對照、兩台電腦同步 / 分岔合併、GitHub Pages 推送與確認上線、本機測試、iOS 注意事項 |
| [references/library.md](references/library.md) | 整批練習庫細節：課件 `--extra`、課程分類 `--course`、簡轉繁、**完整重建流程**、打包 |
| [references/player.md](references/player.md) | 播放器功能細節、五線譜顯示規則、原譜圖版權、跟原曲一起播 (自動對齊與驗證) |
| [references/quiz.md](references/quiz.md) | 測驗模式 (接法、校正延遲、判定規則、驗證) |
| [references/piano.md](references/piano.md) | 電鋼琴頁 (轉換規則、指法、MIDI 判定、重建、驗證) |
| [references/vocal.md](references/vocal.md) | 人聲練習 (重建指令、資料來源、判定、原曲對齊、羅馬拼音、自動扒譜、歌詞著作權) |

第一次使用先裝套件：`python -m pip install pyguitarpro pillow opencc-python-reimplemented -q` (Windows 的 bash 沒有 `pip` 指令；pillow 給 make_pwa 畫圖示、opencc 給簡轉繁；人聲自動扒譜另外要 numpy + ffmpeg)。
執行 Python 一律加 `-X utf8`，不然中文輸出會因 cp950 編碼失敗。

## A. GP 檔 (單一 lick 或從整首歌擷取一段)

```bash
cd <SKILL>
python -X utf8 gp_reader.py "<檔案>"                       # 列出音軌、小節數、音符數
python -X utf8 gp2lick.py dump "<檔案>" [--track N] [--bars 21-24]   # 先看資料是否合理
python -X utf8 gp2lick.py single "<檔案>" [--track N] [--bars 21-24] --title "<名字>" -o "<scratchpad>/lick_xxx.html"
```
- 整首歌的檔案要問清楚 (或從檔名 / 使用者描述判斷) 哪一軌、哪幾小節；預設取第一個有音符的軌、全部小節。
- 產生後讀一下 `dump` 的 rows，回覆時用它整理逐拍表格；有明顯不合理 (例如指法跳很遠、技巧標錯) 就在回覆裡說明，或修正 LICK 後用 `embed` 重做。
- 發佈：第一次 `Artifact quickstart (intent:"other", design_systems:false)`，再 publish，`icon:"music"`。

## B. 整批資料夾 (每首歌的 Lick练习\*.gp5 / *.gp)

```bash
cd <SKILL>
python -X utf8 gp2lick.py library "<GP根目錄>" -o "<scratchpad>/acg_lib" --extra examples/lick_side.json examples/lick_bend.json examples/lesson2_*.json examples/lesson3_*.json --extra-group 樂理 examples/theory_*.json --course "<課程資料夾>" 基礎課
```
- **每次重建都要同時帶 `--extra`、`--extra-group 樂理 …` 和 `--course`**，不然課件 / 基礎課分類會消失。重建 PWA 也要帶 `--piano` 和 `--vocal`。完整步驟、預期數字、課程切段規則見 [references/library.md](references/library.md)。
- 輸出：`index.html` + `data/*.json` (本機用 `python -m http.server` 測)，以及 **`bundle.html` (所有資料內嵌的單一檔案)**。
- **發佈用 `bundle.html`**：Artifact 的 `files` 附檔發佈 `data/*.json` 會被 Read 權限規則擋住，所以改用單一檔案 (863 個 lick 約 8 MB，上限 16 MB)。發佈前把 `<title>Lick 練習庫</title>` 改成具體名稱。
- 另外複製一份 bundle.html 到 `<離線版>`，離線雙擊就能用。
- 網址 `#s001-8` 直接開到第 1 首歌的第 8 個 lick (前綴 `k` 課件、`b` 課程、`s` 歌曲)。歌名、課名、說明一律轉繁體。

## C. 譜圖 (只有圖片)

1. **讀譜**：先 Read 整張圖，再用 Pillow 放大每一小節 (`im.crop(...).resize(...)` 存到 scratchpad)。用 TAB 六條線的 y 座標判斷數字在第幾弦 (最上面 = 1 弦)。用五線譜交叉驗證音名 (吉他譜比實際聲音高一個八度)。使用者一次給很多張時先比對去重。
2. **寫音符 (建議)**：照 [examples/lesson_set2.py](examples/lesson_set2.py) 用 `n(拍, 長度, 弦, 格, bend=…, h=1, sl=1, gr=…, tap=1, …)` 寫，交給 `gp2lick.build_lick` 自動產生指法 / 逐拍表 / 練習重點，輸出 `.json`。
   **或手寫完整 LICK** (格式見下)：參考 [examples/lick_side.js](examples/lick_side.js)，存成 scratchpad 的 `lick_xxx.js` (`window.LICK_EMBED={...}`，可以用 `const T=1/3` 之類的運算式)。
3. 單一頁面：`python -X utf8 gp2lick.py embed <lick_xxx.js> -o <scratchpad>/lick_xxx.html`，再發佈。
4. 放進練習庫的「課件」分類：`.json` 加進 `--extra`；沒有原始資料時直接附加到 index.html (見 [references/library.md](references/library.md))。寫完用播放器截 TAB 時間軸和原譜逐小節比對。

譜上符號 → `k`：`/` `\` 滑音 `slide`、`h` 搥弦 `hammer`、`p` 勾弦 `pull`、`(5)` 接連結線 → `tie`、單獨 `(7)` 幽靈音 → `pick` + voice `vel:.3`、小字 → `grace`、`b` 推弦 → 音加 `bp:[[0,0],[0.25,2]]` (拍, 半音；full = 2、1/2 = 1)、`r` 回弦 → bp 最後回到 0、`~~~` → voice `vib:<開始拍>`、`x` → voice `dead:1`、P.M. → voice `pm:1`、`<12>` → voice `harm:'natural'` + 音 `hp:12`、音頭下的點 → voice `end` 縮短。播放器會把 bp / vib / tap 畫回標準記號 (推弦箭頭、波浪線、T)，見 [references/player.md](references/player.md)。

## D. 測驗模式 (錄音介面 / 麥克風，播放器內建)

老師的規則：連續 N 次 (預設 5) 全對才過關，錯一次就歸零。能用的地方：離線版 HTML (Chrome)、https://saitor.github.io/lick/ ；claude.ai Artifact 沒有麥克風權限，不能測驗。
**改判定、校正、接法說明，或使用者問測驗 / 校正 / 錄音介面 (SSL 2+ MKII、HUSH X Pro OTG 直插、NUX MG-300 MKII) 的問題時，先讀 [references/quiz.md](references/quiz.md)**。

## E. iPhone App (PWA)

```bash
python -X utf8 piano2lib.py "<輸出>/bundle.html" -o "<scratchpad>/piano"
python -X utf8 make_pwa.py "<輸出>/bundle.html" -o "<git 工作目錄>" --name "ACG Lick 練習庫" --piano "<scratchpad>/piano/piano_bundle.html" --vocal "<人聲頁內容>"
```
- 原生 App 需要 Mac + Xcode + Apple 開發者帳號，使用者是 Windows，所以做成 PWA：Safari 開網址 → 分享 → 加入主畫面，開起來像 App、可離線 (sw.js 快取)。
- **iPhone 的麥克風只在 HTTPS 下能用**，整個資料夾要放到 HTTPS 網站。上傳到外部網站 = 公開內容 (ACG 資料是課程教材)，先問使用者要放哪裡，不要自己發佈。
- 已發佈在 GitHub Pages：https://saitor.github.io/lick/ (repo `saitor/lick`)。一定要帶 `--name "ACG Lick 練習庫"` (不然 manifest 名稱會變)、`--piano` 和 `--vocal` (少帶的分頁會從切換列和離線快取消失)；音程練習頁自動帶。
- **推送前先跟使用者確認**。git 工作目錄、登入、commit 作者、確認上線、本機測試、iOS 注意事項見 [references/machines.md](references/machines.md)。

## F. 人聲練習 (ACG 歌手人聲版本，男偽音女)

`vocal2lib.py` (抽 GP 人聲軌 + 歌詞) + `vocal_auto.py` (沒有人聲軌的歌自動扒譜) → `vocal_player.html` (音高圖、合成人聲示範、麥克風音準 / 節奏評分)。公開版不放歌詞 (著作權)，mp3 不進 bundle / GitHub。
**做或改人聲練習前，先讀 [references/vocal.md](references/vocal.md)** (重建指令與預期數字、資料來源、變速、歌詞、聲區、判定、原曲對齊播放、羅馬拼音、自動扒譜、iPhone 人聲頁 `--vocal`)。

## G. 電鋼琴練習 (piano.html，同一批歌曲)

PWA 的「🎹 電鋼琴」分頁：同樣的歌 / 課 / 課件 / 網址 id，吉他音轉成鋼琴音 (推弦 → 彈推到的音、搥勾滑 → 圓滑、去掉悶音)，鍵盤動畫 + 右手建議指法 + 五線譜，測驗可用 **USB MIDI** (最準) / 錄音介面 / 麥克風。吉他頁有改 (新課件等) 時鋼琴頁要一起重做。**改鋼琴頁、使用者問電鋼琴接法 / 指法 / 判定時先讀 [references/piano.md](references/piano.md)**。

## H. 音程練習 (interval.html)

PWA 的「🎵 音程練習」分頁 = [interval_player.html](interval_player.html) (不用建庫，make_pwa 每次都會輸出，不用帶參數)。2026-12-16 加入 (使用者在 teoria.com 練音程聽不出來)，2026-12-29 加混淆矩陣和近 20 題 90% 門檻。
- 出題：低音隨機挑 2～6 弦 0～9 格 (MIDI ≥ 43、高音不超過 1 弦 15 格；2 弦當低音時不出大於五度的音程)，高音位置同一條弦 (差 ≤ 7 格) 優先，不然挑跨弦少、往琴身方向的指型；其他位置畫虛線圈。
- 音名照音程的字母距離拼 (大三度 A♭→C，不是 G#→C)；黑鍵主音挑升 / 降記號裡比較簡單的。
- 階段 ① 八度 vs 大三度 → ② +五度 → ③ +小三度 → … → ⑩ 全部 (Koch method 的做法)；**進階門檻 = 這階段近 20 題第一次就答對 ≥ 18 題 (90%)**，達到就在作答區上方出「進下一階段」(不用等一輪結束)。答錯不算分，可以「▶ 你選的」比較再選。
- **混淆矩陣** (列 = 題目、欄 = 第一次答的，對角線綠、其他紅，深淺 = 佔該列比例)；「多出最常搞混的那一對」(預設開)：目前階段裡互相聽錯次數最多 (≥ 2 次) 的一對，約 1/3 的題目從這對出。
- localStorage：`ivCfg` 設定、`ivStats` 每個音程 {r 答對, t 總數, c 聽成什麼} (混淆矩陣也用這個)、`ivRecent` 每個階段 (音程組合) 近 20 題的 1/0、`ivMine` 使用者自己的參考歌。參考歌只寫歌名 + 唱名，不放歌詞。
- 只改了這頁時：照 library.md「沒有原始資料、只改了頁面」的做法重跑 make_pwa，複製 interval.html + sw.js 回 repo。

## LICK 格式

時間單位 = 拍 (四分音符 = 1)，第一小節開頭 = 0，三連音 `T = 1/3`。**先看清楚 swing 記號是哪一種**：
- 八分 swing (♫ = 三連音 ♩♪)：兩個八分 = 長 2/3 + 短 1/3，十六分照常。`swing:true`，計數 1 &。
- 十六分 swing (♬ = 三連音 ♪♬)：兩個十六分 = 長 1/3 + 短 1/6，八分照常。`swing16:true`，計數 1 e & a。「十六分 + 十六分 + 八分」不是平均三等分。
- 看圖做的課件遇到 swing 記號，節奏以使用者的讀法為準，不確定先問 (k001 曾做成三連音被糾正，現在照直的十六分：0、1/4、1/2)。

```js
window.LICK_EMBED = {
  title, sub, chips:[...], bpm, total,
  measures:[{start, len, ts:'4/4'}],        // 或用舊寫法 beatsPerBar:4 (自動切小節)
  score:'xxx.jpg',                         // 選填：原譜圖片；公開版不要用 (版權，見 references/player.md)
  orig:[[0, GP秒, BPM], …],                 // library 自動加：Lick 在整首 GP 的位置 (歌曲層級另有 dir / on / pcs)，見 references/player.md「跟原曲一起播」
  swing, swing16, tripletMeasures:[1],      // 只影響計數顯示，時間要自己算好；tripletMeasures 計數顯示 1-trip-let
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

- Lick_side.jpg (課件第 1 句) → https://claude.ai/artifact/3Sn5eVbV6VdsoPJHSFCunF；課件第 2 句 (推弦樂句) 在 https://saitor.github.io/lick/#k001-2
- ACG 按歌名分类 (79 首 / 696 lick，舊版，沒有基礎課) → https://claude.ai/artifact/GGKyPyJf8kquD5cbHaEzNn
- 目前完整版 (課件 15 + 樂理 12 + 基礎課 33 課 / 140 + ACG 79 首 / 696 = 863 lick)：`<離線版>`、iPhone https://saitor.github.io/lick/

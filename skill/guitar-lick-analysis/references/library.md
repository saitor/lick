# 練習庫 (整批) 細節：課件、課程分類、完整重建

路徑佔位 (`<SKILL>`、`<GP根目錄>`、`<課程資料夾>`…) 見 [machines.md](machines.md)。

## 資料夾結構與顯示

- `<GP根目錄>` 底下每個子資料夾是一首歌，`Lick练习\` 裡的 `<歌名>_L<n>_<說明>_m<起>-<迄>.gp5` 是一個 lick；同資料夾 `HushXPro练习说明.md` 裡 `### L<n>_...` 的條列說明會自動放進「這段在練什麼」。
- 選單排序：課件 → 課程 (`index` 條目有 `course:1`) → 歌曲系列 (lick 多的在前)；上方計數顯示「N 首歌 · N 課 · N 個 Lick」(課件不算在「首歌」裡)。
- id 前綴：`k` 課件 (`k001` 看圖課件、`k002` 樂理，`--extra-group` 每多一組 +1)、`b` 第 1 個 `--course`、`c` 第 2 個、`s` 歌曲。網址 `#s001-8` = 第 1 首歌的第 8 個 lick。
- **簡體 → 繁體**：`library` 最後把整包 JSON (歌名、課名、系列、說明) 用 OpenCC `s2tw` 轉繁體，再把「絃」改回「弦」(`TRAD_FIX`)。需要 `opencc-python-reimplemented`，沒裝只會印警告、不轉。原始資料夾 / 檔名不動。

## 「課件」分類 (`--extra`)

看圖手寫的 lick 另存成 `.json` (範例 [../examples/lick_side.json](../examples/lick_side.json))。`.js` 裡有 `T` 之類的運算式時，用 Python 把鍵加引號後 `eval(..., {'T':1/3})` 再 `json.dump`。整批時用 `--extra <json ...>` 放進選單最前面的「課件」，照給的順序排 (`#k001-1`、`#k001-2`…)。目前課件有 15 句：`examples/lick_side.json`、`examples/lick_bend.json`、`examples/lesson2_01～11.json` (由 `examples/lesson_set2.py` 產生)、`examples/lesson3_01～02.json` (由 `examples/lesson_set3.py` 產生)，**重建時全部都要帶** (照這個順序)。

**看圖課件的建議做法 (2026-12-06 第 3～13 句、2026-12-07 第 14 句 `lesson_set3.py`)**：在 `examples/lesson_set2.py` 這種腳本裡用 `n(拍, 長度, 弦, 格, bend=…, h=1, sl=1, gr=…, tap=1, harm=1, dead=1)` 寫音符 (延音線連起來的音寫成一個長音)，`song()` 轉成 gp_reader 的中間格式後交給 `gp2lick.build_lick`，指法、逐拍表、練習重點自動產生，只要自己寫標題、`sub` 和「這段在練什麼」。使用者給的譜圖常有重複 (同一句不同軟體的截圖、不同速度)，先比對去重；**原譜圖不放上網站**。寫完用播放器截 TAB 時間軸和原譜逐小節比對。

**沒有原始資料時新增課件** (2026-12-01 第 2 句、2026-12-06 第 3～13 句、2026-12-07 第 14 句、2026-12-21 第 15 句都是這樣加的)：把 `.json` 直接附加到 `<git 工作目錄>/index.html` 裡 `window.LICK_LIB` 的 `songs.k001.licks` 和 `index` 的 k001 條目 (`{name, bars, bpm, tech}`)，用 `json.dumps(..., ensure_ascii=False, separators=(',',':')).replace('</', '<\\/')` 寫回 (先確認原本的內容 round-trip 一模一樣)，再重跑 piano2lib + make_pwa (鋼琴頁也要有新課件；做法見下面「沒有原始資料、只改了頁面」)，或至少改 sw.js 的 CACHE (算法見 machines.md)。

## 課件裡的其他組 (`--extra-group <名稱> <json ...>`)

`--extra` 是課件第 1 組 (`k001`「課件」)；`--extra-group` 可以給多次，每次一組 (`k002`、`k003`…)，選單一樣排在課件分類。
- **樂理** (`k002`，2026-12-14)：`examples/theory_set.py` 產生 `examples/theory_01～12.json`。來源是使用者給的指板圖 / 練習表，**沒有節奏**，所以節奏 (四分、八分、三連音) 和速度是自己排的練習用建議，chips 會標「樂理練習：位置照指板圖，節奏是建議」。
- 讀指板圖：圖上最上面的線 = 1 弦、點在兩條琴格線中間 = 那一格；用格線座標逐格取樣找圓點 (白字 R = 根音)，再用樂理檢查 (每個點都要是那個和弦 / 音階的音)。圖中畫到指板外的點是同指型延伸，改成 1 弦同音高的格數。原圖上的作者名字 / email 不要放進網站。
- C 小調、降記號調的句子設 `flats: true`，五線譜黑鍵寫成降記號 (見 player.md)。
- 沒有原始資料時：把 json 加到 `window.LICK_LIB.songs.k002` 和 `index` 的 k002 條目 (`{id:'k002', series:'課件', song:'樂理', licks:[…]}`，排在 k001 後面)，其餘同上。

## 課程分類 (`--course <資料夾> <分類名稱>`)

一個資料夾裡「每課一個 GP 檔」的課程 (例 `001空弦练习.gp5`、`002移位Shifting 101.gp`) 做成獨立分類，排在課件之後、歌曲之前；可以給多次。**分類名稱不要寫老師的名字** (使用者要求：叫「基礎課」)。
- 同名 `.gp` / `.gp5` 只取一個 (優先 `.gp5`)；檔名只有 `019.1gp5` 這種的，借同課號另一個檔的名稱；內容 (速度 + 每小節音符數) 一樣的重複檔只留一個 (例 `022和弦扫弦Chords 202.gp` 其實是 022 綜合推弦)。
- 每課 = 選單一條；lick 清單 =「整課」+ 每 8 小節一段 (去掉頭尾空小節；13 小節以下不切；最後不足 4 小節併入前一段)。
- 多軌檔 (例 020 八度滑音)：主軌取音符最多的吉他軌 (不含 Bass)，其他吉他軌各加一條「整課（音軌名）」。
- 目前：基礎課 33 課 / 140 個 lick (`#b001-1`)。

## 完整重建流程 (改了 player.html / gp2lick.py / 新增 lick 後；需要原始資料 → 只有舊電腦能做)

```bash
S=<scratchpad>; cd <SKILL>
python -X utf8 gp2lick.py library "<GP根目錄>" -o "$S/acg_lib" --extra examples/lick_side.json examples/lick_bend.json examples/lesson2_*.json examples/lesson3_*.json --extra-group 樂理 examples/theory_*.json \
  --course "<課程資料夾>" 基礎課
cp "$S/acg_lib/bundle.html" "<離線版>"
python -X utf8 piano2lib.py "$S/acg_lib/bundle.html" -o "$S/piano"
python -X utf8 make_pwa.py "$S/acg_lib/bundle.html" -o "<git 工作目錄>" --name "ACG Lick 練習庫" --piano "$S/piano/piano_bundle.html" --vocal "<人聲頁內容>"
```
- **每次重建都要同時帶 `--extra` 和 `--course`**，不然課件 / 基礎課分類會消失。
- **`--piano` 和 `--vocal` 一定要帶**，不然切換列少了那一頁、sw.js 不快取它。人聲沒改時，`<人聲頁內容>` = 把 repo 現有 vocal.html 去掉開頭到 `</nav>\n` (make_pwa 的 HEAD + 切換列) 和結尾的 `M.TAIL` 剩下的部分。
- **沒有原始資料、只改了頁面 / 切換列時**：同樣把 repo 的 index.html 去掉 HEAD + 切換列 + TAIL 當 bundle，`piano2lib.py` 直接讀 repo 的 index.html，再跑 make_pwa 到 scratchpad，只複製 index.html / piano.html / vocal.html / interval.html / sw.js 回 repo (圖示、manifest 不用動)，用 `git diff --stat` 確認 index / vocal 只改了切換列那幾行。2026-12-04 加電鋼琴頁、2026-12-16 加音程練習頁 (interval.html，make_pwa 自動輸出) 都是這樣做的。
- 歌曲 Lick 會帶 `orig` (在整首 GP 的位置)，歌曲帶 `dir` / `on` / `pcs` (跟原曲一起播用，見 [player.md](player.md))；bundle 約 8.8 MB。
- 預期輸出 `114 songs, 863 licks, 0 errors` (數字變了要同步改 GitHub README)。之後照 [machines.md](machines.md) 的發佈與推送 (先問使用者)。
- 有打包檔 (`<Lick資料夾>/guitar-lick-pack_<日期>.zip`) 的話一起重包：skill 資料夾 (去掉 `__pycache__`)、iPhone 資料夾 (去掉 `.git`)、離線 HTML、README.txt、install.ps1。PowerShell `Compress-Archive` 常因檔案被鎖而失敗，改用 Python `zipfile`。

# 人聲練習（ACG 歌手人聲版本，男偽音女：音高 + 節奏）

路徑佔位 (`<SKILL>`、`<GP根目錄>`、`<人聲離線版>`、`<自動扒譜>`…) 見 [machines.md](machines.md)；重建需要原始 GP 資料。

```bash
cd <SKILL>
python -X utf8 vocal2lib.py "<GP根目錄>" -o "<scratchpad>/vocal_lib" --auto "<自動扒譜>"
cp "<scratchpad>/vocal_lib/vocal_bundle.html" "<人聲離線版>"     # 離線版
python -X utf8 vocal2lib.py dump "<song.gp5>"      # 檢查某首的人聲軌 / 歌詞對齊
```
預期輸出：不帶 `--auto` 時 `37 songs (17 with lyrics, 3 male), 1349 phrases, 4 warmups, 0 errors` (約 1.3 MB；掃描要 3~5 分鐘)；帶 `--auto` 見下方自動扒譜。只改 vocal_player.html 時不用重掃：把舊 bundle 裡的 `window.VOCAL_LIB=…;` 換進新 player 的 `/*VOCAL_LIB*/` 即可。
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
- **自動扒譜** ([vocal_auto.py](../vocal_auto.py)，需要 numpy + ffmpeg)：GP 沒有人聲軌的歌。
  ```bash
  python -X utf8 vocal_auto.py all "<GP根目錄>" -o "<自動扒譜>"      # 每首一個 json (40 首約 5 分鐘)
  python -X utf8 vocal_auto.py check "<有 GP 人聲軌的歌曲資料夾>"                      # 扒完跟譜比對準確度
  python -X utf8 vocal2lib.py "<GP根目錄>" -o "<輸出>" --auto "<自動扒譜>"
  ```
  預期 `72 songs (17 with lyrics, 5 male, 35 auto), 3122 phrases`。**重建人聲庫都要帶 `--auto`**，不然自動扒譜的 35 首會消失。
  - **音源**：這批課程的「伴奏」= 去掉吉他、**保留人聲**的練習伴奏 (不是卡拉 OK)；「无人声 / 消人声」才是沒人聲。所以 原曲 − 伴奏 得到的是吉他，不能用來分離人聲。扒譜直接用「无吉他 / 消吉他」> 「伴奏」> 原曲 (`pick_source`)。
  - **方法**：主旋律音高 (`melody_pitch`：STFT 開根號振幅、1~8 倍頻加權 0.8^h 加總的 salience，MIDI 55~86 (男聲 45~79) 每 0.2 半音一格，動態規劃找連續路徑，salience 最低 30% 當無聲) → GP 起音對齊 (同播放器的方法，FFT 互相關；**包絡每格要 220.5 點**，用 220 會有 0.23% 時間比例誤差) + 每小節 ±0.12 s 微調 → 以 16 分音符格量化 (格中間 60% 有聲 ≥ 50%、取中位數；跟附近中位數差 > 9 半音移八度；同音高相連的格合併，能量回升 ≥ 3 dB 斷開)。
  - **準確度** (2026-11-27，拿有 GP 人聲軌的 5 首比：孤獨東京、花之塔、Louder、翻轉岩石、千本櫻)：GP 有音的 16 分格裡 86% 有扒到音、61% 音級正確、起音 74% 對上、多扒 20%。頁面標「自動扒譜・僅供參考」並提示搭配原曲。
  - **不收**：純演奏曲 (名偵探柯南獨奏、超級瑪利、十代のテーマ)；扒到 < 350 個音 (木吉他版的伴奏其實沒有人聲：栞、翻轉岩石木吉他版、青春症候群木吉他、未聞花名)；對齊偏移碰到搜尋邊界 (迪迦 奇蹟再現)。
- **歌詞與著作權** (2026-11-27 使用者決定)：GP 檔帶的歌詞受著作權保護，**公開版 (GitHub Pages) 不放歌詞**：`python -X utf8 vocal2lib.py strip <完整 bundle> <公開 bundle>` 拿掉音符第 4 欄與 `lyr`，歌曲標 `lyricsRemoved`；離線版 `<人聲離線版>` 保留歌詞。make_pwa 的 `--vocal` 要給**公開版** (去掉 doctype 的)。不要從網路抓或自己打出整首歌詞。
- **歌詞（自己貼上）** (`applyUserLyrics()`)：使用者貼假名歌詞 → `splitLyrics()` 拆音節 (已用空白分好、七成以上是單一音節就照空白分；否則逐字拆，小寫假名 / っ / ー 黏到前一個字) → 從「第 N 個音」起依全曲音符順序對上，`skip` 的音不給字。存 localStorage `vocalLyrics[dir] = {text, start, skip}`，會蓋過譜上的歌詞。逐音表有「略過」按鈕，另有「往前／往後一個音」。

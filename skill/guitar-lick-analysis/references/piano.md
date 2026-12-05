# 電鋼琴練習頁 (piano.html)

同一批歌曲 / 課程 / 課件 (id 跟吉他頁一樣，`piano.html#s001-8` = 吉他頁 `#s001-8`)，把吉他的音轉成鋼琴要彈的音。

## 產生

```bash
cd <SKILL>
python -X utf8 piano2lib.py "<bundle.html 或 git 工作目錄/index.html>" -o "<scratchpad>/piano"   # → piano_bundle.html (約 3.2 MB)
python -X utf8 make_pwa.py ... --piano "<scratchpad>/piano/piano_bundle.html" --vocal ...
```
- 來源可以是 `gp2lick.py library` 的 bundle.html，**也可以直接用已發佈的 index.html** (讀裡面的 `window.LICK_LIB`)，所以沒有原始 GP 資料的電腦也能更新鋼琴頁。
- 吉他頁內容 (Lick、課件) 改了之後，鋼琴頁要跟著重跑 piano2lib + make_pwa，不然兩頁會不一致。
- 預期輸出：`113 songs, 838 licks, 49370 notes, 1 empty` (空的那段 `s057 青春症候群・L3 輪撥獨立` 只有悶音，頁面會顯示說明)。
- 頁面模板是 [../piano_player.html](../piano_player.html)，資料放在 `/*@@EMBED@@*/` 的位置 (`window.PIANO_LIB`)。

## 吉他 → 鋼琴的轉換 (piano2lib.py)

| 吉他 | 鋼琴 |
|---|---|
| 撥弦 / 搥 / 勾 / 點弦 / 滑到的音 | 各彈一個音；搥勾滑標「圓滑」(五線譜畫圓滑線) |
| 延音 tie | 延長前一個音 |
| 推弦 / 回弦 (bp 曲線) | 音高每變一個半音就彈新音 (標「吉他推弦改彈」)；預推直接彈推到的音 |
| 倚音 / 幽靈音 | 倚音 / 輕彈 |
| 死音 x | 拿掉 |
| 泛音 | 彈泛音的實際音高 |
| 往外滑出 | 前一個音提早結束 |

音符格式 `[拍, 長度, 吉他實際音高 MIDI, 旗標]` (旗標 1 倚音、2 輕彈、4 圓滑、8 推弦、16 滑音)。說明文字裡講弦 / 格 / 撥弦 / 手指的句子、調弦 chip 會拿掉；保留吉他「節奏」說明。

## 頁面

- **八度**：預設「吉他譜上的音高」(= 實際音高 + 12，大多落在中央 C 以上，右手好彈)；可改實際音高或再高八度 (記在 `pianoOct`)。中位數低於 A3 時自動用低音譜號。
- **鍵盤動畫**：自動取音域 (C 到 B 整組)，彈下去的鍵上色 + 指法數字、虛線框 = 下一個音、綠條 = MIDI 按著的鍵。「琴鍵上顯示」可換成音名。
- **樂譜時間軸**：五線譜 (同吉他頁的規則，休止符、符槓、臨時記號、圓滑線) + 鋼琴捲軸。
- **建議指法 (右手)**：動態規劃，每個時間點 (單音或和弦) 試幾種手指分配，算相鄰兩指能撐的音程、拇指穿過 / 跨過拇指、拇指小指少碰黑鍵；休止 1 拍以上換位不太扣分。倚音用主音旁邊的手指。
- **逐拍表**：沿用吉他頁的 rows (位置、音、節奏)，加琴鍵 + 指法、「鋼琴彈法」標籤、▶ 聽這拍。
- 合成鋼琴聲：PeriodicWave 泛音 + 微走音正弦、低通隨時間變暗、高音衰減快、琴槌噪音、小房間殘響。
- 跟原曲 / 無吉他伴奏 mp3 一起播：同吉他頁 (IndexedDB `vocalAudio` 共用、對齊 `lickAlign` 共用，設定記在 `pianoAud`)。

## 測驗

來源三種，延遲各自記：`pianoLatMidi` / `pianoLat` / `pianoLatMic`。紀錄 `pianoAttempts` / `pianoSessions`，速度 `pianoBpm`，都和吉他頁分開。

- **MIDI** (Chrome / Edge / Android；iPhone 和 Safari 不支援 Web MIDI)：按鍵事件的 `timeStamp` 用 `getOutputTimestamp()` 換到音訊時間。每個音找同一個鍵、時間最近的按鍵 (±250 ms) → 時間誤差超過容許 = 節拍；找不到但附近有別的鍵 = 按錯鍵 (差整八度另外提示)；都沒有 = 漏彈；剩下的按鍵 = 多彈。倚音時間放寬。不判斷放開時間和力度。可勾「電腦發出我彈的聲音」(MIDI 鍵盤沒喇叭時)。
- **錄音介面 / 麥克風**：同吉他頁的起音 (spectral flux) + YIN 音高，改成鋼琴的 expected()。鋼琴的差別：連奏時沒有安靜的時候，所以起音夠大聲 (前 5% 響度 -15 dB 內) 就算；新音起音常不到 3 dB，弱起音也拿來配對 (不算多彈)；倚音和主音的兩個起音不算多彈；YIN 上限 2300 Hz，高於 C7 不查音高，差一個八度以上的取樣當成沒抓到。
- 驗證：`__pianoMidiTest({drop:[i], wrong:{i:半音}, shift:{i:秒}, extra:[[秒,MIDI]]})`、`__pianoSelfTest({drop, shift, detune, mic:true})` (OfflineAudioContext 用合成鋼琴聲跑錄音判定)。`#k001-2`、`#s001-8`、`#b001-1` 乾淨彈奏應該 0 錯 (麥克風模擬加房間回音會有 1～3 個多彈，跟吉他頁一樣)，漏一個音要抓到。

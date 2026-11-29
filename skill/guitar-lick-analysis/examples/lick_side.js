// ==== LICK DATA START ====
/*
  時間單位 = 拍 (四分音符 = 1)，第 1 小節第 1 拍 = 0。T = 1/3 拍 (三連音)。
  voices: 同一條弦上連續的一串音，只有第一個音會撥弦。
    s: 弦 (1 = 高音 E … 6 = 低音 E)   end: 聲音結束的拍點   vel: 力度倍率 (選填)
    vib: 從哪一拍開始抖音 (選填)
    n: [{t 拍點, f 格數, k 技巧, fg 手指, st 推弦半音數(bend 用)}]
       k = pick 撥弦 | slide 滑音 | hammer 搥弦 | pull 勾弦 | tie 延音(不重撥)
           grace 倚音(放在主音前 0.07~0.08 拍) | ghost 幽靈音 | bend 推弦 | release 回弦
  rows: 表格每一列；from/to 是「▶ 聽這拍」播放的拍點範圍 (倚音要包含進去)。
*/
const T=1/3;
window.LICK_EMBED={
  title:'C → G 滑音樂句',
  sub:'從 1 弦一路往低音弦走的滑音樂句，C 大調五聲音階 (C D E G A)。下面的指板會跟著聲音標出每個音按哪一格、用哪根手指，可以整段播放，也可以一拍一拍聽。',
  chips:['♩ = 90','Swing：兩個八分 = 三連音 長-短','4/4 · 3 小節','和弦 C | G | (C)'],
  bpm:90, beatsPerBar:4, total:12, swing:true,
  tripletMeasures:[1],            // 這些小節的拍內計數顯示 1-trip-let
  chords:[['C',0],['G',4],['C',8]],
  tuning:[64,59,55,50,45,40],     // 1~6 弦空弦 MIDI，標準調音
  voices:[
   {s:1,end:1,n:[{t:0,f:8,k:'pick',fg:3},{t:T,f:10,k:'slide',fg:3},{t:2*T,f:8,k:'slide',fg:3}]},
   {s:2,end:2,n:[{t:1,f:8,k:'pick',fg:3},{t:1+T,f:10,k:'slide',fg:3},{t:1+2*T,f:8,k:'slide',fg:3}]},
   {s:3,end:3,n:[{t:2,f:7,k:'pick',fg:3},{t:2+T,f:9,k:'slide',fg:3},{t:2+2*T,f:7,k:'slide',fg:3}]},
   {s:3,end:4+2*T+0.55,n:[{t:3,f:5,k:'pick',fg:1},{t:3+T,f:7,k:'slide',fg:1},{t:3+2*T,f:5,k:'slide',fg:1},{t:4,f:5,k:'tie',fg:1},{t:4+2*T,f:7,k:'hammer',fg:3}]},
   {s:5,end:5.95,vel:.3,n:[{t:5.75,f:7,k:'ghost',fg:3}]},
   {s:4,end:6.45,n:[{t:5.92,f:5,k:'grace',fg:1},{t:6,f:7,k:'hammer',fg:3}]},
   {s:3,end:6.45,n:[{t:5.92,f:5,k:'pick',fg:1}]},
   {s:4,end:6.98,n:[{t:6+2*T,f:5,k:'pick',fg:1}]},
   {s:3,end:6.98,n:[{t:6+2*T,f:5,k:'pick',fg:1}]},
   {s:5,end:7.5,n:[{t:6.92,f:7,k:'grace',fg:3},{t:7,f:5,k:'slide',fg:3},{t:7.25,f:3,k:'pull',fg:1}]},
   {s:6,end:7.75,n:[{t:7.5,f:5,k:'pick',fg:3}]},
   {s:6,end:8.05,n:[{t:7.75,f:3,k:'pick',fg:1}]},
   {s:5,end:9.45,n:[{t:8,f:3,k:'pick',fg:1}]},
   {s:5,end:10.2,n:[{t:9.43,f:6,k:'grace',fg:2},{t:9.5,f:7,k:'hammer',fg:3}]},
   {s:4,end:10.2,n:[{t:9.43,f:5,k:'pick',fg:1}]},
  ],
  rows:[
   {m:1,b:'1',from:0,to:1,chord:'C',sf:'1弦 8 / 10 \\ 8',note:'C – D – C',rh:'三連音 1-trip-let',tech:['slide'],fg:'3 指撥一次，滑上 10 再滑回 8'},
   {m:1,b:'2',from:1,to:2,sf:'2弦 8 / 10 \\ 8',note:'G – A – G',rh:'三連音 2-trip-let',tech:['slide'],fg:'3 指，同上'},
   {m:1,b:'3',from:2,to:3,sf:'3弦 7 / 9 \\ 7',note:'D – E – D',rh:'三連音 3-trip-let',tech:['slide'],fg:'3 指，同上'},
   {m:1,b:'4',from:3,to:4,sf:'3弦 5 / 7 \\ 5',note:'C – D – C～',rh:'三連音，最後的 C 延到下一小節',tech:['slide'],fg:'換 1 指 (食指) 滑，停在 5 格'},
   {m:2,b:'1',from:4,to:5,chord:'G',sf:'3弦 (5) h 7',note:'(C) – D',rh:'swing 八分：長-短',tech:['hammer'],fg:'1 指壓 5 不放，3 指在「短」的位置搥 7'},
   {m:2,b:'2',from:5,to:6-0.1,sf:'休止 + 5弦 (7)',note:'(E)',rh:'附點八分休止，拍尾輕點一下',tech:['ghost'],fg:'3 指輕放 5 弦 7 格，輕撥出悶悶的聲音'},
   {m:2,b:'3',from:5.85,to:7-0.1,sf:'4弦 5h7 + 3弦 5，再 4·3弦 5',note:'A/C → G/C',rh:'swing 八分，兩下都斷奏 (短促)',tech:['hammer'],fg:'1 指橫壓 3、4 弦 5 格，兩弦一起撥，3 指馬上搥 4 弦 7 (搥在拍點上)；第二下 3 指放開再撥一次'},
   {m:2,b:'4',from:6.85,to:8,sf:'5弦 7\\5 p 3 · 6弦 5 · 3',note:'D – C – A – G',rh:'四個十六分 (直的)',tech:['slide','pull'],fg:'3 指從 7 快滑到 5，勾到 1 指 3 格；6 弦 5 用 3 指、3 用 1 指'},
   {m:3,b:'1–2',from:8,to:9.4,chord:'C',sf:'5弦 3',note:'C',rh:'附點四分 (一拍半)',tech:[],fg:'1 指'},
   {m:3,b:'2 的 &',from:9.38,to:10.3,sf:'5弦 6h7 + 4弦 5',note:'(D#)→E / G',rh:'八分斷奏，落在第 2 拍後半',tech:['hammer'],fg:'1 指壓 4 弦 5，2 指壓 5 弦 6，兩弦一起撥，3 指馬上搥 7'},
   {m:3,b:'3–4',from:10,to:12,sf:'—',note:'休止',rh:'二分休止',tech:[],fg:'右手掌側面悶住琴弦',rest:true},
  ],
  notes:[
   {h:'節奏重點',p:'譜頭標 <b>Swing</b>：兩個八分音符要彈成三連音的「長-短」。第 1 小節每拍是「十六分 + 十六分 + 八分」，套上 swing 剛好變成<b>平均三等分</b>，所以每拍數「1-trip-let」。第 2 小節第 4 拍的四個十六分音符彈直的。'},
   {h:'右手只撥一次',p:'第 1 小節每一拍<b>只撥第一個音</b>，後面兩個音靠左手滑上去、滑回來。滑音手指要一直壓緊琴弦。第 1 小節最後一個 C 延到第 2 小節，不要重撥，直接搥 7 格。'},
   {h:'音階與收尾',p:'整句都是 C 大調五聲音階。最後 5 弦 6→7 是 <b>D# → E</b> 的小三度往大三度搥弦，和 4 弦 G 合成 E/G 雙音，落在 C 和弦的 3 音和 5 音上。'},
   {h:'關於譜上的音高',p:'吉他譜照慣例比實際聲音高一個八度。表格裡寫的是音名，不另外標八度。'},
  ],
};
// ==== LICK DATA END ====

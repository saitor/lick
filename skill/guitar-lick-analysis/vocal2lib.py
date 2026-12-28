"""ACG 歌曲 → 人聲練習庫 (男偽音女：注重音高與節奏)。

從每首歌的完整 GP5 抽出「人聲旋律軌」(Vocal / Voice / 主旋律 / 曲调…) + 歌詞 + 貝斯根音，
切成樂句，產生 vocal_player.html 用的資料；另外產生「暖聲練習」(偽音音階、換聲點八度跳、滑音)。

python -X utf8 vocal2lib.py "<按歌名分类>" -o "<輸出資料夾>"
  → <輸出>/vocal_bundle.html (所有資料內嵌，離線雙擊可用)
python -X utf8 vocal2lib.py dump "<song.gp5>"     # 看人聲軌 / 歌詞對齊
"""
import sys, os, re, glob, json, argparse, statistics, zipfile, math

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gp_reader  # noqa: E402

VOC = re.compile(r'vocal|voice|voive|vox|主旋律|曲调|^旋律$', re.I)
NOT_VOC = re.compile(r'backup|chorus|harmon|bass|guitar|staff 2', re.I)
BASS = re.compile(r'bass|贝斯|貝斯', re.I)
# 原唱是男聲的歌 (資料夾名稱關鍵字)；其他都是女聲 / 女聲 Vocaloid
MALE = ['直到世界的尽头', '好想大声说爱你', '天马座幻想']  # 渐渐被你吸引 = ZARD (女聲)
NAMES = 'C C# D D# E F F# G G# A A# B'.split()
TPQ = 960


def nn(m):
    return NAMES[m % 12] + str(m // 12 - 1)


def tokenize(text):
    """GP5 歌詞 → 音節：空白 / 換行 / '-' 分隔；'+' 代表同一格的空白 (連在一起)。"""
    text = text.replace('\r', ' ').replace('\n', ' ')
    out = []
    for w in text.split(' '):
        if not w:
            continue
        parts = w.split('-')
        for i, p in enumerate(parts):
            if p == '' and i < len(parts) - 1:
                continue
            out.append(p.replace('+', ' ') if p else '')
    return [s for s in out if s != '']


def pick_vocal(s):
    for i, t in enumerate(s.tracks):
        if t.isPercussionTrack:
            continue
        if VOC.search(t.name) and not NOT_VOC.search(t.name):
            return i
    return None


def track_notes(t, highest=True):
    """一軌 → [{t, d, m, tie}] (拍；連結線併進前一個音)。每個 beat 取最高 (人聲) / 最低 (貝斯) 音。"""
    out = []
    for meas in t.measures:
        for v in meas.voices[:1]:
            for b in v.beats:
                ns = [n for n in b.notes if n.type.value != 3]  # 3 = dead
                if not ns:
                    continue
                st = (b.start - TPQ) / TPQ
                du = b.duration.time / TPQ
                pick = (max if highest else min)(ns, key=lambda n: t.strings[n.string - 1].value + n.value)
                m = t.strings[pick.string - 1].value + pick.value
                tie = pick.type.value == 2
                if tie and out and abs(out[-1]['t'] + out[-1]['d'] - st) < 1e-3:
                    out[-1]['d'] = round(out[-1]['d'] + du, 4)
                    continue
                out.append({'t': round(st, 4), 'd': round(du, 4), 'm': m, 'bar': meas.number})
    return out


def attach_lyrics(s, ti, notes):
    ly = s.lyrics
    if not ly or ly.trackChoice != ti + 1 or not ly.lines or not ly.lines[0].lyrics:
        return 0
    line = ly.lines[0]
    syl = tokenize(line.lyrics)
    k = 0
    for n in notes:
        if n['bar'] < line.startingMeasure:
            continue
        if k >= len(syl):
            break
        n['l'] = syl[k]
        k += 1
    return k


def measures_of(s):
    out = []
    for h in s.measureHeaders:
        num, den = h.timeSignature.numerator, h.timeSignature.denominator.value
        out.append({'start': round((h.start - TPQ) / TPQ, 4), 'len': round(num * 4 / den, 4), 'ts': f'{num}/{den}'})
    return out


def phrases(notes, meas, tempo):
    """依休止切樂句：音與音之間空 ≥ 1 拍 (或 ≥ 0.5 拍且這句已 ≥ 2 小節) 就斷；太短的併到下一句；一句最長約 8 小節。"""
    bar = meas[0]['len'] if meas else 4
    groups, cur = [], []
    for i, n in enumerate(notes):
        if cur:
            gap = n['t'] - (cur[-1]['t'] + cur[-1]['d'])
            span = n['t'] - cur[0]['t']
            if gap >= 1 - 1e-6 or (gap >= 0.5 - 1e-6 and span >= 2 * bar) or span >= 8 * bar:
                groups.append(cur)
                cur = []
        cur.append(n)
    if cur:
        groups.append(cur)
    merged = []
    for g in groups:
        if merged and (len(merged[-1]) < 4 or (merged[-1][-1]['t'] + merged[-1][-1]['d'] - merged[-1][0]['t']) < 2):
            if g[-1]['t'] + g[-1]['d'] - merged[-1][0]['t'] <= 10 * bar:
                merged[-1] = merged[-1] + g
                continue
        merged.append(g)
    if len(merged) > 1 and len(merged[-1]) < 4:
        merged[-2] = merged[-2] + merged.pop()
    return merged


def tempo_map(s):
    """[(拍, BPM)]：開頭 s.tempo + 所有軌的 mix table 變速 (同一拍取最後一個)。"""
    ch = {0.0: s.tempo}
    for t in s.tracks:
        for m in t.measures:
            for v in m.voices:
                for b in v.beats:
                    mt = b.effect.mixTableChange if b.effect else None
                    if mt and mt.tempo and mt.tempo.value:
                        ch[round((b.start - TPQ) / TPQ, 4)] = mt.tempo.value
    return sorted(ch.items())


def sec_at(tm, beat):
    """拍 → 秒 (照 tempo map 積分)。"""
    sec = 0.0
    for i, (b0, bpm) in enumerate(tm):
        b1 = tm[i + 1][0] if i + 1 < len(tm) else float('inf')
        if beat <= b0:
            break
        sec += (min(beat, b1) - b0) * 60.0 / bpm
    return sec


def bpm_at(tm, beat):
    v = tm[0][1]
    for b0, bpm in tm:
        if b0 <= beat + 1e-6:
            v = bpm
    return v


def onset_deltas(s, tm):
    """所有軌 (含鼓、人聲) 的起音時間 (GP 時間，0.01 秒)，鼓 / 多軌同時起音重複記 (= 權重)，回傳差分列表。"""
    cnt = {}
    for t in s.tracks:
        w = 2 if t.isPercussionTrack else 1
        for m in t.measures:
            for v in m.voices:
                for b in v.beats:
                    if any(n.type.value == 1 for n in b.notes):  # 1 = normal (不含連結線 / 休止)
                        k = round(sec_at(tm, (b.start - TPQ) / TPQ) * 100)
                        cnt[k] = cnt.get(k, 0) + w
    out, prev = [], 0
    for k in sorted(cnt):
        for _ in range(min(3, cnt[k])):
            out.append(k - prev)
            prev = k
    return out


def bar_index(meas, t):
    k = 0
    for i, m in enumerate(meas):
        if m['start'] <= t + 1e-6:
            k = i
    return k


def build_song(path, folder_name):
    if path.lower().endswith('.gp'):
        return build_song_gp7(path, folder_name)
    gp = gp_reader._patch_pyguitarpro()
    s = gp.parse(path)
    ti = pick_vocal(s)
    if ti is None:
        return None
    t = s.tracks[ti]
    notes = track_notes(t)
    if len(notes) < 20:
        return None
    nly = attach_lyrics(s, ti, notes)
    bass = []
    for bt in s.tracks:
        if BASS.search(bt.name) and not bt.isPercussionTrack:
            bass = track_notes(bt, highest=False)
            break
    tm = tempo_map(s)
    return assemble(path, folder_name, t.name.strip(), notes, nly, bass, measures_of(s), tm, onset_deltas(s, tm))


def assemble(path, folder_name, track_name, notes, nly, bass, meas, tm, on):
    med = statistics.median(n['m'] for n in notes)
    shift = 0
    if med < 57:
        shift = 12 * round((66 - med) / 12)
    elif med > 76:
        shift = -12 * round((med - 66) / 12)
    for n in notes:
        n['m'] += shift
    # 主要速度 = 佔最多拍的速度 (BPM 輸入框 / 百分比按鈕的基準)
    dur = {}
    end = meas[-1]['start'] + meas[-1]['len'] if meas else 0
    for i, (b0, bpm) in enumerate(tm):
        b1 = tm[i + 1][0] if i + 1 < len(tm) else end
        dur[bpm] = dur.get(bpm, 0) + max(0, b1 - b0)
    main_bpm = max(dur, key=dur.get)
    out_ph = []
    for g in phrases(notes, meas, main_bpm):
        a, b = g[0]['t'], g[-1]['t'] + g[-1]['d']
        mi = bar_index(meas, a)
        ms = [x['m'] for x in g]
        leap = max([abs(g[i + 1]['m'] - g[i]['m']) for i in range(len(g) - 1)] or [0])
        out_ph.append({
            'bar': mi + 1, 'from': meas[mi]['start'], 'start': a, 'end': round(b, 4),
            'bpm': bpm_at(tm, meas[mi]['start']), 'sec': round(sec_at(tm, meas[mi]['start']), 3),
            'lo': min(ms), 'hi': max(ms), 'leap': leap,
            'lyr': ''.join(x.get('l', '') for x in g)[:40],
            'n': [[x['t'], x['d'], x['m']] + ([x['l']] if 'l' in x else []) for x in g],
            'bass': [[x['t'], x['d'], x['m']] for x in bass if a - 1e-6 <= x['t'] < b + 1e-6 or (x['t'] < a < x['t'] + x['d'])],
        })
    allm = [n['m'] for n in notes]
    return {
        'name': re.sub(r'^ACG-\s*', '', folder_name),
        'file': os.path.basename(path),
        'track': track_name,
        'tempo': main_bpm,
        'tmap': tm if len(tm) > 1 else None,
        'dir': folder_name,
        'on': on,
        'male': any(k in folder_name for k in MALE),
        'shift': shift,
        'lo': min(allm), 'hi': max(allm), 'med': statistics.median(allm),
        'lyrics': nly > 0,
        'meas': meas,
        'ph': out_ph,
    }


def build_song_gp7(path, folder_name):
    """GP7/8 (.gp)：用 gp_reader 讀音符，歌詞 / 變速直接讀 score.gpif。"""
    song = gp_reader.read_song(path)
    tracks = song['tracks']
    vi = next((i for i, t in enumerate(tracks) if VOC.search(t['name']) and not NOT_VOC.search(t['name'])), None)
    if vi is None:
        return None

    def notes_of(t, highest=True):
        out = []
        for m in t['measures']:
            for b in m['beats']:
                ns = [n for n in b['notes'] if n['type'] != 'dead']
                if b.get('rest') or not ns:
                    continue
                pick = (max if highest else min)(ns, key=lambda n: t['tuning'][n['s'] - 1] + n['f'])
                mm = t['tuning'][pick['s'] - 1] + pick['f']
                if pick['type'] == 'tie' and out and abs(out[-1]['t'] + out[-1]['d'] - b['t']) < 1e-3:
                    out[-1]['d'] = round(out[-1]['d'] + b['dur'], 4)
                    continue
                out.append({'t': round(b['t'], 4), 'd': round(b['dur'], 4), 'm': mm, 'bar': m['num']})
        return out

    vt = tracks[vi]
    notes = notes_of(vt)
    if len(notes) < 20:
        return None
    x = zipfile.ZipFile(path).read('Content/score.gpif').decode('utf-8', 'replace')
    meas = [{'start': round(m['start'], 4), 'len': round(m['len'], 4), 'ts': f"{m['ts'][0]}/{m['ts'][1]}"} for m in vt['measures']]
    # 歌詞：人聲軌的第一行 <Lyrics><Line><Text>…</Text><Offset>n</Offset>
    nly = 0
    tr_xml = re.findall(r'<Track id="\d+">(.*?)</Track>', x, re.S)
    if vi < len(tr_xml):
        mly = re.search(r'<Lyrics[^>]*>\s*<Line>\s*<Text><!\[CDATA\[(.*?)\]\]></Text>\s*<Offset>(\d+)</Offset>', tr_xml[vi], re.S)
        if mly and mly.group(1).strip():
            syl = tokenize(mly.group(1))
            first = int(mly.group(2)) + 1
            for n in notes:
                if n['bar'] < first:
                    continue
                if nly >= len(syl):
                    break
                n['l'] = syl[nly]
                nly += 1
    bass = next((notes_of(t, False) for t in tracks if BASS.search(t['name'])), [])
    tm, on = gp7_tm_on(x, song, meas)
    return assemble(path, folder_name, vt['name'].strip(), notes, nly, bass, meas, tm, on)


def gp7_tm_on(x, song, meas):
    """GP7/8：score.gpif 的變速 → tempo map；所有軌的起音 → 差分列表 (同 onset_deltas)。"""
    tracks = song['tracks']
    tm = {}
    mt = x.split('<MasterTrack>')[1].split('</MasterTrack>')[0] if '<MasterTrack>' in x else ''
    for am in re.finditer(r'<Automation>(.*?)</Automation>', mt, re.S):
        a = am.group(1)
        if '<Type>Tempo</Type>' not in a:
            continue
        bar = int(re.search(r'<Bar>(\d+)</Bar>', a).group(1))
        pos = float(re.search(r'<Position>([\d.]+)</Position>', a).group(1))
        val = float(re.search(r'<Value>([\d.]+)', a).group(1))
        if bar < len(meas):
            tm[round(meas[bar]['start'] + pos * meas[bar]['len'], 4)] = round(val, 3)
    tm = sorted(tm.items()) or [(0.0, song['tempo'])]
    if tm[0][0] > 0:
        tm.insert(0, (0.0, tm[0][1]))
    cnt = {}
    for t in tracks:
        for m in t['measures']:
            for b in m['beats']:
                if not b.get('rest') and any(n['type'] == 'normal' for n in b['notes']):
                    k = round(sec_at(tm, b['t']) * 100)
                    cnt[k] = cnt.get(k, 0) + 1
    on, prev = [], 0
    for k in sorted(cnt):
        for _ in range(min(3, cnt[k])):
            on.append(k - prev)
            prev = k
    return tm, on


def song_timing(path):
    """整首歌 GP 的時間資料 (給 Lick 頁對齊原曲 mp3)：每小節開始的拍、tempo map、所有軌起音差分 (0.01 秒)。"""
    if path.lower().endswith('.gp'):
        song = gp_reader.read_song(path)
        meas = [{'start': round(m['start'], 4), 'len': round(m['len'], 4)} for m in song['tracks'][0]['measures']]
        x = zipfile.ZipFile(path).read('Content/score.gpif').decode('utf-8', 'replace')
        tm, on = gp7_tm_on(x, song, meas)
    else:
        s = gp_reader._patch_pyguitarpro().parse(path)
        meas = measures_of(s)
        tm = tempo_map(s)
        on = onset_deltas(s, tm)
        song = gp_reader.read_song(path)
    pcs, prev = [], 0
    for t, mask in pc_timeline(song, tm):
        k = round(t * 100)
        pcs += [k - prev, mask]
        prev = k
    return {'meas': [m['start'] for m in meas], 'tm': tm, 'on': on, 'pcs': pcs, 'song': song}


def pc_timeline(song, tm, sel=None):
    """每一拍 (拍點後 0.25 拍) 正在響的音級，12 bit (bit p = 音級 p，C=0)；回傳 [(GP 秒, mask)]，沒有音的拍略過。
    鼓軌 gp_reader 已經去掉；sel(軌名) 可以只取某些軌。給 Lick 頁用 chroma 找原曲 mp3 是在第幾小節。"""
    masks = {}
    for t in song['tracks']:
        if sel and not sel(t['name']):
            continue
        for m in t['measures']:
            for b in m['beats']:
                if b.get('rest'):
                    continue
                for n in b['notes']:
                    if n['type'] == 'dead':
                        continue
                    p = (t['tuning'][n['s'] - 1] + n['f']) % 12
                    a, z = b['t'], b['t'] + b['dur']
                    k = math.ceil(a - 0.25 - 1e-6)
                    while k + 0.25 < z - 1e-6:
                        if k + 0.25 >= a - 1e-6:
                            masks[k] = masks.get(k, 0) | (1 << p)
                        k += 1
    return [(sec_at(tm, k + 0.25), masks[k]) for k in sorted(masks)]


AUTO_MIN_NOTES = 350   # 少於這個數 = 伴奏裡其實沒有人聲 (例 木吉他版伴奏)，不收


def build_auto(folder, folder_name, auto_dir):
    """GP 沒有人聲軌：用 vocal_auto.py 扒出來的音符 (auto_dir/<資料夾>.json) + GP 的小節 / 變速 / 起音 / 貝斯。"""
    jp = os.path.join(auto_dir, folder_name + '.json')
    if not os.path.exists(jp):
        return None
    a = json.load(open(jp, encoding='utf-8'))
    meta = a['meta']
    if len(a['notes']) < AUTO_MIN_NOTES or meta['off'] <= -29.5 or meta['off'] >= 59.5:
        print('auto skip', folder_name, len(a['notes']), meta['off'])
        return None
    gp = gp_reader._patch_pyguitarpro()
    path = sorted(glob.glob(os.path.join(folder, '*.gp5')), key=lambda f: ('教学' in f, f))[0]
    s = gp.parse(path)
    tm = tempo_map(s)
    meas = measures_of(s)
    notes = [{'t': t, 'd': d, 'm': m, 'bar': bar_index(meas, t) + 1} for t, d, m in a['notes']]
    bass = []
    for bt in s.tracks:
        if BASS.search(bt.name) and not bt.isPercussionTrack:
            bass = track_notes(bt, highest=False)
            break
    sg = assemble(path, folder_name, '自動扒譜（' + meta['src'] + '）', notes, 0, bass, meas, tm, onset_deltas(s, tm))
    sg['auto'] = True
    sg['male'] = bool(meta.get('male'))
    return sg


# ------------------------------------------------------------------ 暖聲練習
def warmups():
    """男生練偽音的暖聲：音階從 A3 往上爬到 A4 (每次 +1 半音)；歌詞用練習母音。"""
    songs = []

    def mk(name, sub, pattern, vowel, starts, tempo=90, step=None):
        ph = []
        meas = []
        t = 0.0
        for st in starts:
            notes = []
            for k, (off, dur) in enumerate(pattern):  # off = None 是休止；vowel 可給 list (跟 pattern 一一對應)
                if off is not None:
                    notes.append([round(t, 4), dur, st + off, vowel if isinstance(vowel, str) else vowel[k]])
                t += dur
            total = sum(d for _, d in pattern)
            offs = [o for o, _ in pattern if o is not None]
            bars = int(-(-total // 4))
            a = notes[0][0]
            for k in range(bars + 1):
                meas.append({'start': round(a + 4 * k, 4), 'len': 4, 'ts': '4/4'})
            ph.append({'bar': len(meas) - bars, 'from': a, 'start': a, 'end': round(t, 4),
                       'lo': st + min(offs), 'hi': st + max(offs),
                       'leap': max((abs(b - a_) for a_, b in zip(offs, offs[1:])), default=0),
                       'lyr': f'{nn(st)} 起', 'n': notes, 'bass': [[a, 4 * bars, st - 24]]})
            t = a + 4 * (bars + 1)
        return {'name': name, 'sub': sub, 'tempo': tempo, 'male': False, 'shift': 0, 'warm': True,
                'lo': min(p['lo'] for p in ph), 'hi': max(p['hi'] for p in ph), 'med': 0,
                'lyrics': True, 'meas': meas, 'ph': ph, 'file': '', 'track': ''}

    up = list(range(57, 70))  # A3 → A4
    songs.append(mk('暖聲 1｜偽音五音音階', '1-2-3-4-5-4-3-2-1，用「嗚 u」輕輕唱，喉嚨放鬆、不要擠。',
                    [(0, 1), (2, 1), (4, 1), (5, 1), (7, 1), (5, 1), (4, 1), (2, 1), (0, 2)], 'u', up))
    songs.append(mk('暖聲 2｜換聲點八度跳', '1 → 8 → 1：下面用真聲、上面翻成偽音，練換聲不破音。',
                    [(0, 2), (12, 2), (0, 2)], 'a', list(range(52, 62)), tempo=80))
    songs.append(mk('暖聲 3｜偽音長音 (音準穩定)', '每個音撐 4 拍，看音高線保持在綠色範圍內，不要越唱越低。',
                    [(0, 4)], 'i', list(range(64, 77)), tempo=80))
    songs.append(mk('暖聲 4｜三度跳 + 節奏', '八分音符 1-3-5-3-1，咬字清楚、每個音準時進來。',
                    [(0, .5), (4, .5), (7, .5), (4, .5), (0, 1), (0, 1)], 'na', up, tempo=100))
    # 男生練女聲：共鳴 → 閉合 → 換聲 → 套旋律 (偽音太虛、太假時練這組)
    songs.append(mk('暖聲 5｜女聲共鳴「嘿」', '先不出聲像小狗輕喘 5 下（頭暈就停），保持那個小而亮的嘴型，短短地說「嘿」。聲音集中在口腔前面、胸口少震動，脖子不要緊。',
                    [(0, .5), (None, .5)] * 4 + [(0, 2)], '嘿', list(range(55, 61)), tempo=70))
    songs.append(mk('暖聲 6｜嗯→ㄋㄟ（把聲音變實）', '閉嘴「嗯」3 拍，不換氣直接打開成「ㄋㄟ」3 拍。用說話的音量，「ㄋㄟ」要跟「嗯」一樣實；聽到呼呼的氣聲就回到「嗯」重來。',
                    [(0, 3), (0, 3)], ['嗯', 'ㄋㄟ'], list(range(55, 62)), tempo=60))
    songs.append(mk('暖聲 7｜嗚・滑過換聲點', '1-3-5-8-5-3-1 連成一條線，音跟音之間用滑的，不要斷。越高越小聲；會破的地方放慢、再小聲一點。也可以改用彈唇（嘟嘟嘟）。',
                    [(0, 1), (4, 1), (7, 1), (12, 2), (7, 1), (4, 1), (0, 1)], '嗚', list(range(50, 58)), tempo=72))
    songs.append(mk('暖聲 8｜ㄋㄟ・套進旋律', '1-2-3-5-3-2-1 全部唱「ㄋㄟ」，保持暖聲 6 的實感和暖聲 5 的小共鳴。順了之後，把你要唱的那句歌也先用「ㄋㄟ」唱，再換回歌詞。',
                    [(0, 1), (2, 1), (4, 1), (7, 1), (4, 1), (2, 1), (0, 2)], 'ㄋㄟ', list(range(57, 65)), tempo=80))
    return songs


def to_trad(obj):
    try:
        from opencc import OpenCC
    except ImportError:
        print('警告：沒有安裝 opencc-python-reimplemented，簡體字不會轉成繁體')
        return obj
    cc = OpenCC('s2tw')
    for s in obj:
        s['name'] = cc.convert(s['name'])
    return obj


def library(root, outdir, player, auto_dir=None):
    songs, errs = [], 0
    for d in sorted(os.listdir(root)):
        p = os.path.join(root, d)
        if not os.path.isdir(p):
            continue
        cands = (sorted(glob.glob(os.path.join(p, '*.gp5')), key=lambda f: ('教学' in f, f)) +
                 sorted(glob.glob(os.path.join(p, '*.gp')), key=lambda f: ('教学' in f, f)))
        for f in cands:
            try:
                sg = build_song(f, d)
            except Exception as e:  # noqa: BLE001
                print('ERR', f, e)
                errs += 1
                continue
            if sg:
                songs.append(sg)
                break
        else:
            sg = build_auto(p, d, auto_dir) if auto_dir else None
            if sg:
                songs.append(sg)
    songs = to_trad(songs)
    songs.sort(key=lambda s: (bool(s.get('auto')), s['male'], not s['lyrics'], s['name']))
    for i, s in enumerate(songs):
        s['id'] = 'v%03d' % (i + 1)
    wu = warmups()
    for i, s in enumerate(wu):
        s['id'] = 'w%03d' % (i + 1)
    lib = {'songs': wu + songs}
    os.makedirs(outdir, exist_ok=True)
    html = open(player, encoding='utf-8').read()
    data = json.dumps(lib, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    html = html.replace('/*VOCAL_LIB*/', 'window.VOCAL_LIB=' + data + ';')
    out = os.path.join(outdir, 'vocal_bundle.html')
    open(out, 'w', encoding='utf-8').write(html)
    nph = sum(len(s['ph']) for s in songs)
    print(f'{len(songs)} songs ({sum(s["lyrics"] for s in songs)} with lyrics, '
          f'{sum(s["male"] for s in songs)} male, {sum(bool(s.get("auto")) for s in songs)} auto), {nph} phrases, {len(wu)} warmups, {errs} errors -> {out} '
          f'({os.path.getsize(out) // 1024} KB)')
    return out


def dump(path):
    sg = build_song(path, os.path.basename(os.path.dirname(path)))
    if not sg:
        print('沒有人聲軌')
        return
    print(sg['name'], sg['track'], 'tempo', sg['tempo'], 'shift', sg['shift'], 'range', nn(sg['lo']), nn(sg['hi']))
    for p in sg['ph'][:8]:
        print(f"M{p['bar']} {nn(p['lo'])}-{nn(p['hi'])} leap {p['leap']} |",
              ' '.join(f"{nn(n[2])}:{n[3] if len(n) > 3 else ''}/{n[1]:g}" for n in p['n']))


def strip_lyrics(src, dst):
    """公開版 (GitHub Pages)：拿掉 GP 檔帶的歌詞 (受著作權保護)，只留旋律；使用者可在頁面自己貼歌詞 (只存在瀏覽器)。"""
    h = open(src, encoding='utf-8').read()
    i = h.index('window.VOCAL_LIB=') + len('window.VOCAL_LIB=')
    j = h.index(';\n</script>', i)
    lib = json.loads(h[i:j].replace('<\\/', '</'))
    n = 0
    for sg in lib['songs']:
        if sg.get('warm'):
            continue
        if sg.get('lyrics'):
            sg['lyrics'] = False
            sg['lyricsRemoved'] = True
            n += 1
        for p in sg['ph']:
            p['n'] = [x[:3] for x in p['n']]
            p['lyr'] = ''
    data = json.dumps(lib, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    open(dst, 'w', encoding='utf-8').write(h[:i] + data + h[j:])
    print(f'stripped lyrics from {n} songs -> {dst}')


if __name__ == '__main__':
    if len(sys.argv) > 3 and sys.argv[1] == 'strip':
        strip_lyrics(sys.argv[2], sys.argv[3])
        sys.exit()
    if len(sys.argv) > 2 and sys.argv[1] == 'dump':
        dump(sys.argv[2])
        sys.exit()
    ap = argparse.ArgumentParser()
    ap.add_argument('root')
    ap.add_argument('-o', '--out', required=True)
    ap.add_argument('--player', default=os.path.join(HERE, 'vocal_player.html'))
    ap.add_argument('--auto', help='vocal_auto.py 的輸出資料夾 (沒有人聲軌的歌用自動扒譜)')
    a = ap.parse_args()
    library(a.root, a.out, a.player, a.auto)

"""自動扒人聲旋律 (GP 檔沒有人聲軌的歌)：原曲 − 伴奏 → 人聲 → 音高 → 對齊 GP 拍子格 → 音符。

python -X utf8 vocal_auto.py check "<歌曲資料夾>"            # 有 GP 人聲軌的歌：扒完跟譜比對準確度
python -X utf8 vocal_auto.py all "<按歌名分类>" -o "<快取資料夾>"  # 沒有人聲軌的歌全部扒，每首一個 json
需要 numpy + ffmpeg。結果只有音高 / 節奏 (沒有歌詞)，僅供參考。
"""
import sys, os, re, glob, json, subprocess, argparse, statistics
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gp_reader, vocal2lib  # noqa: E402

SR = 22050
HOP = 256          # STFT hop (11.6 ms)
NFFT = 2048
FPS = 100          # 對齊用起音包絡 (10 ms)


# ------------------------------------------------------------------ 音檔
def decode(path):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                       capture_output=True, check=True)
    return np.frombuffer(p.stdout, dtype=np.float32).copy()


def classify(names):
    part = lambda n: re.search(r'无吉他|无贝斯|消吉他|消贝斯|无波奇', n)
    inst = lambda n: re.search(r'伴奏|无人声|消人声|karaoke|instrumental', n, re.I)
    mp3 = [n for n in names if re.search(r'\.(mp3|m4a|wav|flac)$', n, re.I)]
    i = next((n for n in mp3 if re.search(r'无人声|消人声', n)), None) or \
        next((n for n in mp3 if inst(n) and not part(n)), None)
    o = next((n for n in mp3 if '原曲' in n and not inst(n)), None) or \
        next((n for n in mp3 if not inst(n) and not part(n)), None)
    return o, i


def onset_env(x):
    """每 10 ms 起音強度 (跟播放器 alignAudio 一樣)。"""
    F = int(len(x) / SR * FPS)
    b = (np.arange(F) * SR / FPS).astype(int)          # 每格 220.5 點 (不能用 220，否則時間比例差 0.23%)
    d = np.diff(x, prepend=0)
    le = np.log(np.add.reduceat((x * x).astype(np.float64), b) + 1e-9)
    ld = np.log(np.add.reduceat((d * d).astype(np.float64), b) + 1e-9)
    env = np.maximum(0, np.diff(le, prepend=le[0])) + np.maximum(0, np.diff(ld, prepend=ld[0]))
    k = np.ones(51) / 51
    e2 = np.maximum(0, env - np.convolve(env, k, 'same'))
    return np.maximum.reduce([e2, np.roll(e2, 1), np.roll(e2, -1)])


# ------------------------------------------------------------------ 伴奏對齊到原曲 (取樣等級)
def match_inst(o, i):
    """回傳跟原曲對齊、調好音量的伴奏 (同長度)；不同母帶時相減效果會很差 (由 ratio 判斷)。"""
    eo, ei = onset_env(o), onset_env(i)
    n = 1 << int(np.ceil(np.log2(len(eo) + len(ei))))
    xc = np.fft.irfft(np.fft.rfft(eo, n) * np.conj(np.fft.rfft(ei, n)), n)
    lag_f = int(np.argmax(np.concatenate([xc[-len(ei):], xc[:len(eo)]]))) - len(ei)   # 原曲 frame = 伴奏 frame + lag
    lag = lag_f * (SR // FPS)
    # 取樣等級：在幾段 8 秒的片段上做互相關 (±30 ms)
    lags = []
    L = len(o)
    for c in (0.25, 0.5, 0.75):
        a = int(L * c)
        seg_o = o[a:a + 8 * SR]
        b = a - lag
        if b - 700 < 0 or b + 8 * SR + 700 > len(i):
            continue
        seg_i = i[b - 700:b + 8 * SR + 700]
        m = 1 << int(np.ceil(np.log2(len(seg_i) + len(seg_o))))
        cc = np.fft.irfft(np.fft.rfft(seg_i, m) * np.conj(np.fft.rfft(seg_o, m)), m)[:1401]
        lags.append(lag + 700 - int(np.argmax(cc)))
    if lags:
        lag = int(np.median(lags))
    out = np.zeros_like(o)
    src0, dst0 = max(0, -lag), max(0, lag)
    n2 = min(len(i) - src0, len(o) - dst0)
    if n2 > 0:
        out[dst0:dst0 + n2] = i[src0:src0 + n2]
    g = float(np.dot(o, out) / (np.dot(out, out) + 1e-9))
    return out * g, lag, (max(lags) - min(lags) if lags else None)


# ------------------------------------------------------------------ 人聲音高 (頻譜相減 + 頻域 YIN)
def vocal_pitch(o, inst, alpha=1.1, power=2, spread=1, thr=0.5, fmin=70, fmax=1100, blo=80):
    """回傳每個 HOP 的 (MIDI 或 0, 人聲能量 dB) 與人聲比例 ratio (相減後能量 / 原曲能量)。"""
    win = np.hanning(NFFT).astype(np.float32)
    wac = np.fft.irfft(np.abs(np.fft.rfft(win, NFFT * 2)) ** 2)[:NFFT]
    tmin, tmax = int(SR / fmax), int(SR / fmin)
    nfr = 1 + (len(o) - NFFT) // HOP
    mids, dbs = np.zeros(nfr, np.float32), np.full(nfr, -120, np.float32)
    eo = er = 0.0
    for c0 in range(0, nfr, 2000):
        c1 = min(nfr, c0 + 2000)
        idx = np.arange(c0, c1)[:, None] * HOP + np.arange(NFFT)[None, :]
        Fo = np.fft.rfft(o[idx] * win, NFFT * 2, axis=1)
        Fi = np.fft.rfft(inst[idx] * win, NFFT * 2, axis=1) if inst is not None else None
        Ao = np.abs(Fo)
        if Fi is not None:
            Ai = np.abs(Fi)
            # 伴奏的頻譜稍微抹寬一點 (容許母帶 / 相位的小差異) 再當作遮罩
            if spread:
                Ai = np.maximum.reduce([Ai, np.roll(Ai, 1, 1), np.roll(Ai, -1, 1)])
            M = np.clip(1 - alpha * Ai / (Ao + 1e-9), 0, 1) ** power
        else:
            M = np.ones_like(Ao)
        # 人聲頻帶 (80 Hz ~ 5 kHz)
        f = np.fft.rfftfreq(NFFT * 2, 1 / SR)
        band = ((f > blo) & (f < 5000)).astype(np.float32)
        V = Ao * M * band
        eo += float((Ao ** 2).sum())
        er += float((V ** 2).sum())
        dbs[c0:c1] = 10 * np.log10((V ** 2).sum(1) + 1e-12)
        r = np.fft.irfft(V ** 2, NFFT * 2, axis=1)[:, :tmax + 2] / wac[:tmax + 2]
        dfn = 2 * (r[:, :1] - r)                       # 差分函數 d(tau)
        cs = np.cumsum(dfn[:, 1:], axis=1)
        cm = np.ones_like(dfn)
        cm[:, 1:] = dfn[:, 1:] * np.arange(1, dfn.shape[1]) / (cs + 1e-12)
        seg = cm[:, tmin:tmax + 1]
        for k in range(len(seg)):
            row = seg[k]
            below = np.nonzero(row < thr)[0]
            if len(below) == 0:
                continue
            t = below[0]
            while t + 1 < len(row) and row[t + 1] < row[t]:
                t += 1
            tau = t + tmin
            if 1 <= tau < cm.shape[1] - 1:
                a, b, c = cm[k, tau - 1], cm[k, tau], cm[k, tau + 1]
                den = a - 2 * b + c
                tau = tau + (0.5 * (a - c) / den if den else 0)
            mids[c0 + k] = 69 + 12 * np.log2(SR / tau / 440)
    return mids, dbs, er / (eo + 1e-12)


# ------------------------------------------------------------------ GP ↔ 錄音 對齊
def gp_onsets(on):
    return np.cumsum(np.array(on, dtype=np.float64)) / 100.0


def align_gp(env, g):
    """開頭偏移 off、速度比例 k：錄音秒 = off + k × GP 秒。FFT 互相關。"""
    F = len(env)
    best = (-1, 0, 1)
    allsc = []
    for k in np.arange(0.98, 1.0201, 0.002):
        pos = np.round(k * g * FPS).astype(int)
        T = np.zeros(pos.max() + 1)
        np.add.at(T, pos, 1)
        n = 1 << int(np.ceil(np.log2(F + len(T) + 6000)))
        xc = np.fft.irfft(np.fft.rfft(env, n) * np.conj(np.fft.rfft(T, n)), n)
        # 偏移 -30 s ~ +60 s
        sc = np.concatenate([xc[-3000:], xc[:6001]])
        offs = np.arange(-3000, 6001)
        allsc.append(sc)
        j = int(np.argmax(sc))
        if sc[j] > best[0]:
            best = (sc[j], offs[j] / FPS, k)
    a = np.concatenate(allsc)
    conf = (best[0] - a.mean()) / (a.std() + 1e-9)
    # 細搜 k
    s0, off, k0 = best
    bb = (-1, off, k0)
    for k in np.arange(k0 - 0.002, k0 + 0.00201, 0.0002):
        for o in np.arange(off - 0.05, off + 0.0501, 0.005):
            j = np.round((o + k * g) * FPS).astype(int)
            j = j[(j >= 0) & (j < F)]
            s = env[j].sum()
            if s > bb[0]:
                bb = (s, o, k)
    return bb[1], bb[2], float(conf)


def bar_refine(env, g, meas, tm, off, k):
    """每小節 ±0.12 s 微調 (5 小節中位數平滑) → 回傳每小節開頭的錄音秒數。"""
    F = len(env)
    starts = [vocal2lib.sec_at(tm, m['start']) for m in meas]
    ds = []
    for i, s0 in enumerate(starts):
        s1 = starts[i + 1] if i + 1 < len(starts) else s0 + 3
        sel = g[(g >= s0 - (s1 - s0)) & (g <= s1 + (s1 - s0))]
        if len(sel) < 4:
            ds.append(None)
            continue
        best, bd = -1, 0
        for d in np.arange(-0.12, 0.1201, 0.01):
            j = np.round((off + k * sel + d) * FPS).astype(int)
            j = j[(j >= 0) & (j < F)]
            s = env[j].sum()
            if s > best + 1e-9 or (abs(s - best) <= 1e-9 and abs(d) < abs(bd)):
                best, bd = s, d
        ds.append(bd)
    fill = [d if d is not None else 0 for d in ds]
    sm = [float(np.median(fill[max(0, i - 2):i + 3])) for i in range(len(fill))]
    return [off + k * s + d for s, d in zip(starts, sm)]


# ------------------------------------------------------------------ 量化成音符
def transcribe(mids, dbs, meas, bar_audio, grid=0.25):
    """GP 每 16 分音符一格：格中間 60% 的有聲比例 ≥ 50% → 音高 = 中位數。同音高相連的格合併 (能量回升 ≥ 3 dB 就斷)。"""
    t_frame = (np.arange(len(mids)) * HOP + NFFT / 2) / SR
    peak = np.percentile(dbs, 99)
    gate = peak - 25
    voiced = (mids > 0) & (dbs > gate)
    slots = []   # (beat, len, midi|None, energy)
    for mi, m in enumerate(meas):
        a0 = bar_audio[mi]
        a1 = bar_audio[mi + 1] if mi + 1 < len(bar_audio) else a0 + (bar_audio[mi] - bar_audio[mi - 1] if mi else 2)
        nslot = int(round(m['len'] / grid))
        for s in range(nslot):
            ta = a0 + (a1 - a0) * (s / nslot)
            tb = a0 + (a1 - a0) * ((s + 1) / nslot)
            w = tb - ta
            i0, i1 = np.searchsorted(t_frame, ta + 0.2 * w), np.searchsorted(t_frame, tb - 0.2 * w)
            if i1 <= i0:
                i1 = i0 + 1
            i0, i1 = min(i0, len(dbs)), min(i1, len(dbs))
            v = voiced[i0:i1]
            e = float(dbs[i0:i1].max()) if i1 > i0 else -120.0
            if len(v) and v.mean() >= 0.5:
                slots.append([m['start'] + s * grid, grid, float(np.median(mids[i0:i1][v[:len(mids[i0:i1])]])), e])
            else:
                slots.append([m['start'] + s * grid, grid, None, e])
    # 八度錯誤：跟附近有聲格的中位數差 > 9 半音就移八度
    vals = [s[2] for s in slots if s[2] is not None]
    if not vals:
        return []
    for i, s in enumerate(slots):
        if s[2] is None:
            continue
        near = [x[2] for x in slots[max(0, i - 16):i + 17] if x[2] is not None]
        med = float(np.median(near))
        while s[2] - med > 9:
            s[2] -= 12
        while med - s[2] > 9:
            s[2] += 12
    for s in slots:
        if s[2] is not None:
            s[2] = int(round(s[2]))
    # 單獨一格、前後不同音高且前後同音 → 當成滑音雜訊，跟著前後
    for i in range(1, len(slots) - 1):
        p, c, n = slots[i - 1][2], slots[i][2], slots[i + 1][2]
        if c is not None and p is not None and p == n and c != p:
            slots[i][2] = p
    notes = []
    for i, s in enumerate(slots):
        if s[2] is None:
            continue
        prev = slots[i - 1] if i else None
        new = (not notes or prev is None or prev[2] != s[2] or
               abs(notes[-1]['t'] + notes[-1]['d'] - s[0]) > 1e-6 or
               (s[3] - prev[3] >= 3 and (i < 2 or slots[i - 2][3] >= prev[3])))
        if new:
            notes.append({'t': round(s[0], 4), 'd': s[1], 'm': s[2]})
        else:
            notes[-1]['d'] = round(notes[-1]['d'] + s[1], 4)
    # 前後都是休止的單格音 → 丟掉
    out = []
    for n in notes:
        if n['d'] <= grid + 1e-6:
            before = any(abs(x['t'] + x['d'] - n['t']) < 1e-6 for x in notes)
            after = any(abs(n['t'] + n['d'] - x['t']) < 1e-6 for x in notes)
            if not before and not after:
                continue
        out.append(n)
    return out


# ------------------------------------------------------------------ 一首歌
def gp_info(folder):
    """GP 的小節 / 變速 / 起音 / (有的話) 人聲軌音符。"""
    gp = gp_reader._patch_pyguitarpro()
    cands = sorted(glob.glob(os.path.join(folder, '*.gp5')), key=lambda f: ('教学' in f, f))
    if not cands:
        return None
    path = cands[0]
    s = gp.parse(path)
    tm = vocal2lib.tempo_map(s)
    meas = vocal2lib.measures_of(s)
    ti = vocal2lib.pick_vocal(s)
    vnotes = vocal2lib.track_notes(s.tracks[ti]) if ti is not None else None
    bass = []
    for bt in s.tracks:
        if vocal2lib.BASS.search(bt.name) and not bt.isPercussionTrack:
            bass = vocal2lib.track_notes(bt, highest=False)
            break
    on = vocal2lib.onset_deltas(s, tm)
    if ti is not None:  # 比對用：起音不要含人聲軌 (缺人聲的歌本來就沒有)
        pass
    return {'path': path, 'tm': tm, 'meas': meas, 'vnotes': vnotes, 'bass': bass, 'on': on, 'tempo': s.tempo}


# 沒有人聲的純演奏曲 (不扒) / 原唱是男聲 (音域放低)
INSTRUMENTAL = ['名侦探柯南', '超级玛丽', '十代のテーマ']
MALE_AUTO = ['前前前世', 'Butter-Fly', '奇迹再现']


def pick_source(names):
    """扒人聲用哪個檔：這裡的「伴奏」是去掉吉他、保留人聲的練習伴奏，比原曲更好扒；
    「无吉他 / 消吉他」同理；「无人声 / 消人声」沒有人聲不能用。"""
    mp3 = [n for n in names if re.search(r'\.(mp3|m4a|wav|flac)$', n, re.I)]
    novoc = lambda n: re.search(r'无人声|消人声|無人聲', n)
    for pat in (r'无吉他|消吉他|無吉他', r'伴奏'):
        c = [n for n in mp3 if re.search(pat, n) and not novoc(n) and not re.search(r'无贝斯|消贝斯', n)]
        if c:
            return c[0]
    c = [n for n in mp3 if not novoc(n) and not re.search(r'无贝斯|消贝斯|无波奇', n)]
    return c[0] if c else None


def run_song(folder, info=None, log=print):
    info = info or gp_info(folder)
    if not info:
        return None, 'no gp5'
    d = os.path.basename(folder)
    if any(k in d for k in INSTRUMENTAL):
        return None, 'instrumental'
    src = pick_source(os.listdir(folder))
    if not src:
        return None, 'no mp3'
    x = decode(os.path.join(folder, src))
    env = onset_env(x)
    g = gp_onsets(info['on'])
    off, k, conf = align_gp(env, g)
    bar_audio = bar_refine(env, g, info['meas'], info['tm'], off, k)
    male = any(m in d for m in MALE_AUTO)
    mids, dbs = melody_pitch(x, lo=45 if male else 55, hi=79 if male else 86)
    notes = transcribe(mids, dbs, info['meas'], bar_audio)
    meta = {'src': src, 'off': round(off, 3), 'k': round(k, 5), 'conf': round(conf, 1), 'notes': len(notes), 'male': male}
    log('  ' + json.dumps(meta, ensure_ascii=False))
    return notes, meta


def compare(auto, ref):
    """以 16 分音符格比較：GP 人聲有音的格裡，扒到同音高 (允許八度) 的比例；扒到但 GP 沒音的比例。"""
    def grid(ns):
        d = {}
        for n in ns:
            for q in range(int(round(n['d'] / 0.25))):
                d[round(n['t'] / 0.25) + q] = n['m']
        return d
    A, R = grid(auto), grid(ref)
    hit = sum(1 for q, m in R.items() if q in A and A[q] == m)
    pc = sum(1 for q, m in R.items() if q in A and (A[q] - m) % 12 == 0)
    cov = sum(1 for q in R if q in A)
    extra = sum(1 for q in A if q not in R)
    on_r = {round(n['t'] / 0.25) for n in ref}
    on_a = {round(n['t'] / 0.25) for n in auto}
    return {'slots': len(R), 'found': round(cov / len(R), 2), 'exact': round(hit / len(R), 2), 'pitchclass': round(pc / len(R), 2),
            'extra': round(extra / max(1, len(A)), 2), 'onset_recall': round(len(on_r & on_a) / len(on_r), 2)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['check', 'all'])
    ap.add_argument('path')
    ap.add_argument('-o', '--out')
    ap.add_argument('--only', help='只跑資料夾名稱含這個字的')
    a = ap.parse_args()
    if a.cmd == 'check':
        info = gp_info(a.path)
        notes, meta = run_song(a.path, info)
        ref = [dict(n, m=n['m']) for n in info['vnotes']]
        # GP 人聲軌可能寫高 / 低八度：比較時用 pitchclass 也看
        print(os.path.basename(a.path), json.dumps(compare(notes, ref)))
        return
    os.makedirs(a.out, exist_ok=True)
    for d in sorted(os.listdir(a.path)):
        p = os.path.join(a.path, d)
        if not os.path.isdir(p) or (a.only and a.only not in d):
            continue
        info = gp_info(p)
        if not info or info['vnotes']:
            continue
        print('==', d, flush=True)
        try:
            notes, meta = run_song(p, info)
        except Exception as e:  # noqa: BLE001
            print('  ERR', e)
            continue
        if not notes:
            print('  skip', meta)
            continue
        json.dump({'dir': d, 'meta': meta, 'notes': [[n['t'], n['d'], n['m']] for n in notes]},
                  open(os.path.join(a.out, d + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)



# ------------------------------------------------------------------ 主旋律音高 (諧波加總 salience + 連續性追蹤)
def melody_pitch(x, lo=55, hi=86, step=0.2, nh=8, decay=0.8, jump=0.35, blo=150):
    """混音裡的主旋律 (人聲) 音高：每格把 f0 的 1~nh 倍頻能量加權加總，再用動態規劃找連續的路徑 (換音高要付代價)。
    回傳 (每 HOP 的 MIDI (0 = 無聲), 能量 dB)。"""
    win = np.hanning(NFFT).astype(np.float32)
    N2 = NFFT * 2
    f = np.fft.rfftfreq(N2, 1 / SR)
    band = ((f > blo) & (f < 5000)).astype(np.float32)
    cands = np.arange(lo, hi + 1e-6, step)
    f0 = 440 * 2 ** ((cands - 69) / 12)
    H = np.arange(1, nh + 1)
    bins = np.round(f0[:, None] * H[None, :] / (SR / N2)).astype(int)
    bins = np.clip(bins, 1, len(f) - 2)
    w = (decay ** (H - 1)).astype(np.float32)
    nfr = 1 + (len(x) - NFFT) // HOP
    S = np.zeros((nfr, len(cands)), np.float32)
    dbs = np.full(nfr, -120, np.float32)
    for c0 in range(0, nfr, 1500):
        c1 = min(nfr, c0 + 1500)
        idx = np.arange(c0, c1)[:, None] * HOP + np.arange(NFFT)[None, :]
        A = np.abs(np.fft.rfft(x[idx] * win, N2, axis=1)).astype(np.float32) * band
        dbs[c0:c1] = 10 * np.log10((A ** 2).sum(1) + 1e-12)
        A = np.sqrt(A)                                  # 壓縮動態，讓高次諧波也有份量
        A = np.maximum.reduce([A, np.roll(A, 1, 1), np.roll(A, -1, 1)])
        S[c0:c1] = (A[:, bins] * w).sum(2)
    # 每格正規化到 0~1 (最大值)，再動態規劃
    mx = S.max(1, keepdims=True) + 1e-9
    Sn = S / mx
    nC = len(cands)
    win_s = int(round(3 / step))                         # 一格最多移 3 半音不扣大分
    score = Sn[0].copy()
    back = np.zeros((nfr, nC), np.int32)
    offs = np.arange(-win_s, win_s + 1)
    cost = jump * np.abs(offs) * step / 3               # 3 半音 → jump
    big = jump * 1.5
    for t in range(1, nfr):
        pad = np.concatenate([np.full(win_s, -1e9), score, np.full(win_s, -1e9)])
        M = np.lib.stride_tricks.sliding_window_view(pad, 2 * win_s + 1) - cost[None, :]  # (nC, 2w+1)
        j = M.argmax(1)
        loc = M[np.arange(nC), j]
        g = score.argmax()
        far = score[g] - big
        use_far = far > loc
        back[t] = np.where(use_far, g, np.arange(nC) + offs[j])
        score = np.where(use_far, far, loc) + Sn[t]
    path = np.zeros(nfr, np.int32)
    path[-1] = score.argmax()
    for t in range(nfr - 1, 0, -1):
        path[t - 1] = back[t, path[t]]
    sal = S[np.arange(nfr), path]
    mids = cands[path].astype(np.float32)
    # 無聲：路徑上的 salience 太低
    thr = np.percentile(sal, 30)
    mids[sal < thr] = 0
    return mids, dbs


if __name__ == '__main__':
    main()

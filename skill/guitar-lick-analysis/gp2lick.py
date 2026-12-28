"""Guitar Pro → LICK 資料 → 互動播放頁面。

用法：
  python gp2lick.py single <檔案.gp5|.gp> [--track N] [--bars 21-24] [--title 名稱] -o out.html
  python gp2lick.py embed  <lick.js|lick.json> -o out.html      # 手寫的 LICK (看圖分析用)
  python gp2lick.py library <根目錄> -o <輸出資料夾>              # 整批：每首歌的 Lick练习/*.gp5
  python gp2lick.py dump <檔案> [--track N] [--bars a-b]          # 只印 LICK JSON

LICK 格式說明見 SKILL.md。
"""
import base64, os, re, sys, json, glob, argparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gp_reader import read_song

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
DUR_NAME = {1: '全音', 2: '二分', 4: '四分', 8: '八分', 16: '十六分', 32: '三十二分', 64: '六十四分'}
STD = [64, 59, 55, 50, 45, 40]
TUNING_NAME = {(64, 59, 55, 50, 45, 40): '標準調音', (64, 59, 55, 50, 45, 38): 'Drop D',
               (63, 58, 54, 49, 44, 39): '降半音 (Eb)', (62, 57, 53, 48, 43, 38): '降全音 (D)',
               (62, 57, 53, 48, 43, 36): 'Drop C'}
TECH_TIPS = {
    'slide': ('滑音', '滑的時候手指要一直壓緊琴弦，只撥第一個音；目標格要準，先慢慢滑、再加快。'),
    'hammer': ('搥弦', '用指尖垂直、快速地「敲」在琴格後方，力道要夠才有音量；先壓住的手指不要放開。'),
    'pull': ('勾弦', '手指離開時往地板方向「勾」一下琴弦，像左手撥弦；下一個音的手指要先壓好。'),
    'bend': ('推弦', '用 3 指推，1、2 指在後面同一弦上幫忙出力；先彈出目標音記住音高，推到一樣高才算準。'),
    'vib': ('抖音', '手腕轉動帶動手指上下推動琴弦，幅度和速度要平均，不要只用手指抖。'),
    'pm': ('悶音 PM', '右手掌側面輕靠在琴橋上，靠太裡面會完全沒音高，靠太外面又悶不住；聲音要短、厚、有顆粒。'),
    'harm': ('泛音', '自然泛音：左手輕觸琴衍正上方，不要壓下去；人工 / 捏泛音：右手拇指側面在撥弦後立刻擦到琴弦。'),
    'dead': ('死音 x', '左手手指輕放在弦上不壓到底，撥出來只有「喳」的打擊聲，用來做節奏。'),
    'ghost': ('幽靈音', '撥得很輕、偏悶，重點是節奏位置，不是音量。'),
    'trem': ('輪撥', '手腕放鬆、小幅度快速上下撥，用節拍器從慢速練，保持每一下平均。'),
    'tap': ('點弦', '右手中指或食指像搥弦一樣點在琴格上，點完往下或往上勾弦，讓左手的音響起。'),
    'chord': ('和弦刷奏', '刷弦時手腕放鬆，只刷到譜上的弦；不用的弦用左手手指側面消音。'),
    'double': ('雙音', '兩條弦同時壓穩，撥弦範圍只限這兩條，其他弦用左手消音。'),
    'letring': ('延音 let ring', '按住的音讓它一直響，換下一個音時手指不要碰到還在響的弦。'),
    'staccato': ('斷奏', '撥完馬上放鬆左手 (或用右手掌) 止音，聲音要短促。'),
    'accent': ('重音 >', '標 > 的音撥重一點、清楚一點，其他音維持一般音量，做出強弱對比。'),
}
TECH_ORDER = ['slide', 'hammer', 'pull', 'bend', 'vib', 'pm', 'harm', 'dead', 'ghost', 'trem', 'tap',
              'chord', 'double', 'letring', 'staccato', 'accent']


def pname(m):
    return NAMES[m % 12]


def dur_name(b):
    n = DUR_NAME.get(b['val'], '?')
    if b['dot']:
        n = '附點' + n
    e, _ = b['tup']
    if e == 3:
        n = '三連音' + n
    elif e != 1:
        n = f'{e}連音' + n
    return n


def harm_pitch(h, f):
    """泛音實際音高：回傳比空弦高幾個半音。"""
    if h == 'natural':
        return {12: 12, 7: 19, 19: 19, 5: 24, 24: 24, 4: 28, 9: 28, 16: 28, 3: 31}.get(f, f + 12)
    if h == 'pinch':
        return f + 19
    return f + 12


# ------------------------------------------------------------------ build
def pick_track(song, track):
    if track is not None:
        return song['tracks'][track]
    best = None
    for t in song['tracks']:
        n = sum(len(b['notes']) for m in t['measures'] for b in m['beats'])
        if n and (best is None or n > best[0]):
            best = (n, t)
            break  # 第一個有音符的軌
    return best[1] if best else song['tracks'][0]


def build_lick(song, track=None, bars=None, title=None, sub=None, extra_notes=None, src=None):
    tr = pick_track(song, track)
    meas = tr['measures']
    if bars:
        a, b = bars
        meas = [m for m in meas if a <= m['num'] <= b]
    if not meas:
        raise ValueError('沒有小節')
    off = meas[0]['start']
    tuning = tr['tuning']
    nstr = len(tuning)

    # ---- swing (triplet feel) 時間換算
    def swing_map(t, m):
        if m['triplet'] == 'none':
            return t
        unit = 1.0 if m['triplet'] == '8' else 0.5
        base = (t // unit) * unit
        fr = (t - base) / unit
        fr2 = fr * 4 / 3 if fr <= 0.5 else 2 / 3 + (fr - 0.5) * 2 / 3
        return base + fr2 * unit

    events, rests, chords = [], [], []
    measures_out = []
    for i, m in enumerate(meas):
        ms = round(m['start'] - off, 6)
        measures_out.append({'start': ms, 'len': m['len'], 'ts': f"{m['ts'][0]}/{m['ts'][1]}", 'num': m['num']})
        for b in m['beats']:
            t0 = round(b['t'] - off, 6)
            t1 = round(t0 + b['dur'], 6)
            ts, te = swing_map(t0 - ms, m) + ms, swing_map(t1 - ms, m) + ms if t1 - ms < m['len'] - 1e-6 else t1
            ts, te = round(ts, 5), round(te, 5)
            if b['chord']:
                chords.append([b['chord'], ts])
            if b['rest'] or not b['notes']:
                rests.append({'t': ts, 'dur': te - ts, 'name': dur_name(b) + '休止'})
                continue
            for n in b['notes']:
                events.append(dict(n, t=ts, dur=te - ts, bname=dur_name(b), nb=len(b['notes'])))
    total = round(sum(m['len'] for m in meas), 6)
    events.sort(key=lambda e: (e['t'], e['s']))

    # ---- voices (同一條弦上的連奏串)
    voices, last = [], {}
    for e in events:
        s, f, t, dur = e['s'], e['f'], e['t'], e['dur']
        if e['type'] == 'tie':
            if s in last:
                v, pe = last[s]
                v['n'].append({'t': t, 'f': pe['f'], 'k': 'tie'})
                v['end'] = max(v['end'], t + dur * (0.5 if e['staccato'] else 1))
                last[s] = (v, dict(pe, t=t, dur=dur, hammer=e['hammer'] or pe['hammer'] and False,
                                   slides=e['slides']))
            continue
        prev = last.get(s)
        legato = False
        if prev and e['type'] != 'dead':
            v, pe = prev
            contiguous = abs(pe['t'] + pe['dur'] - t) < 0.03
            legato = contiguous and (pe['hammer'] or 'legatoSlideTo' in pe['slides'] or 'shiftSlideTo' in pe['slides'])
        note = {'t': t, 'f': f, 'bn': e['bname']}
        if e['harm']:
            note['hp'] = harm_pitch(e['harm'], f)
        if e['bend'] and max(p[1] for p in e['bend']) > 0:
            note['bp'] = [[round(p[0] * dur, 4), round(p[1], 2)] for p in e['bend']]
        if legato:
            v, pe = prev
            if 'legatoSlideTo' in pe['slides'] or 'shiftSlideTo' in pe['slides']:
                note['k'] = 'slide'
                if 'shiftSlideTo' in pe['slides']:
                    note['rp'] = 1
            elif e['tap']:
                note['k'] = 'tap'
            else:
                note['k'] = 'hammer' if f >= pe['f'] else 'pull'
            v['n'].append(note)
        else:
            v = {'s': s, 'n': []}
            if e['pm']:
                v['pm'] = 1
            if e['type'] == 'dead':
                v['dead'] = 1
            if e['harm']:
                v['harm'] = e['harm']
            vel = 1.0
            if e['ghost']:
                vel = 0.35
            elif e['accent']:
                vel = 1.25
            if vel != 1.0:
                v['vel'] = vel
            if e['nb'] >= 3:
                v['sd'] = round(0.009 * (nstr - s), 4)  # 刷弦：低音弦先響
            g = e['grace']
            if g:
                v['n'].append({'t': round(t - min(0.12, g['dur']), 4), 'f': g['f'], 'k': 'grace'})
                note['k'] = 'slide' if g['trans'] == 'slide' else ('hammer' if f >= g['f'] else 'pull') \
                    if g['trans'] in ('hammer', 'smooth', 'none') else 'pick'
            elif 'intoFromBelow' in e['slides'] or 'intoFromAbove' in e['slides']:
                gf = max(1, f - 3) if 'intoFromBelow' in e['slides'] else f + 3
                v['n'].append({'t': round(t - 0.12, 4), 'f': gf, 'k': 'grace'})
                note['k'] = 'slide'
            else:
                note['k'] = 'tap' if e['tap'] else 'pick'
            v['n'].append(note)
            voices.append(v)
        if e['vib'] and 'vib' not in v:
            v['vib'] = round(t + min(0.25, dur * 0.3), 4)
        if e['trem']:
            x = t + e['trem']
            while x < t + dur - 1e-6:
                v['n'].append({'t': round(x, 4), 'f': f, 'k': 'pick', 'tr': 1})
                x += e['trem']
        for so in ('outDownwards', 'outUpwards'):
            if so in e['slides']:
                v['n'].append({'t': round(t + dur * 0.55, 4), 'f': max(0, f - 4) if so == 'outDownwards' else f + 4,
                               'k': 'slide', 'out': 1})
        end = t + dur
        if e['staccato'] or v.get('dead'):
            end = t + min(dur * 0.5, 0.25)
        v['end'] = round(end, 4)
        if e['letRing']:
            v['lr'] = 1
        last[s] = (v, e)
    # let ring：延到同弦下一個音
    for v in voices:
        if v.get('lr'):
            nxt = min([w['n'][0]['t'] for w in voices if w['s'] == v['s'] and w['n'][0]['t'] > v['n'][0]['t']] + [total])
            v['end'] = round(max(v['end'], min(nxt, v['end'] + 3)), 4)
            del v['lr']
            v['letring'] = 1

    assign_fingers(voices)
    rows = build_rows(voices, rests, measures_out, chords, tuning)
    for v in voices:
        for n in v['n']:
            n.pop('bn', None)
    techs = {}
    for r in rows:
        for t in r['tech']:
            techs[t] = techs.get(t, 0) + 1

    # ---- chips / notes
    bpm = round(song['tempo'])
    tsset = []
    for m in measures_out:
        if m['ts'] not in tsset:
            tsset.append(m['ts'])
    tname = TUNING_NAME.get(tuple(tuning), ' '.join(pname(x) for x in tuning))
    chips = [f'♩ = {bpm}', ' · '.join(tsset) + f' · {len(measures_out)} 小節', tname]
    if bars:
        chips.append(f'原曲第 {bars[0]}–{bars[1]} 小節')
    if tr['name']:
        chips.append('音軌 ' + tr['name'])
    if any(m['triplet'] != 'none' for m in meas):
        chips.append('Swing (三連音感)')
    chord_names = []
    for c, _ in chords:
        if c not in chord_names:
            chord_names.append(c)
    if chord_names:
        chips.append('和弦 ' + ' '.join(chord_names[:8]))

    notes = []
    if extra_notes:
        notes.append({'h': '這段在練什麼', 'p': extra_notes})
    notes.append({'h': '節奏', 'p': rhythm_note(events, rests, bpm, measures_out)})
    tk = [t for t in TECH_ORDER if t in techs][:3]
    if tk:
        notes.append({'h': '技巧重點', 'p': '<br>'.join(f'<b>{TECH_TIPS[t][0]}</b>：{TECH_TIPS[t][1]}' for t in tk)})
    notes.append({'h': '音階與把位', 'p': scale_note(voices, tuning, chord_names)})
    if tuple(tuning) != tuple(STD):
        notes.append({'h': '調音', 'p': f'這段用 <b>{tname}</b>（6→1 弦：{" ".join(pname(x) for x in reversed(tuning))}），彈之前先調好音。'})
    notes.append({'h': '指法說明', 'p': '圓圈裡的手指是程式依「一指一格、少換把位」自動排的建議，GP 檔裡沒有指法；順手的話可以照自己的方式。'})

    lick = {
        'title': title or song['title'] or 'Lick',
        'sub': sub or '',
        'chips': chips, 'bpm': bpm, 'total': total, 'measures': measures_out,
        'swing': any(m['triplet'] != 'none' for m in meas),
        'chords': [[c, round(t, 4)] for c, t in dedupe_chords(chords)],
        'tuning': tuning, 'voices': voices, 'rows': rows, 'notes': notes,
    }
    if src:
        lick['src'] = src
    return lick


def dedupe_chords(chords):
    out = []
    for c, t in chords:
        if not out or out[-1][0] != c:
            out.append((c, t))
    return out


# ------------------------------------------------------------------ fingering
def assign_fingers(voices):
    groups = {}
    for vi, v in enumerate(voices):
        for ni, n in enumerate(v['n']):
            groups.setdefault(round(n['t'], 3), []).append((vi, ni))
    keys = sorted(groups)
    P = range(1, 23)
    INF = 1e9

    def fretted(g):
        out = []
        for vi, ni in g:
            n = voices[vi]['n'][ni]
            if n['f'] > 0 and not voices[vi].get('dead'):
                out.append(n['f'])
        return out

    def gcost(fs, p):
        c = 0
        for f in fs:
            if p <= f <= p + 3:
                c += 0 if f - p < 3 else 0.2
            elif f == p + 4:
                c += 2
            else:
                c += 20 + 3 * (p - f if f < p else f - p - 3)
        return c

    seq = [(k, fretted(groups[k])) for k in keys]
    seq = [x for x in seq if x[1]]
    if not seq:
        for v in voices:
            for n in v['n']:
                n['fg'] = 0
        return
    best = {p: gcost(seq[0][1], p) for p in P}
    back = []
    for k, fs in seq[1:]:
        slide = any(voices[vi]['n'][ni]['k'] == 'slide' for vi, ni in groups[k])
        nb, bk = {}, {}
        for p in P:
            gc = gcost(fs, p)
            cand = min(((best[q] + (0 if q == p else (1 + 0.5 * abs(p - q)) * (0.3 if slide else 1)), q) for q in P))
            nb[p], bk[p] = cand[0] + gc, cand[1]
        back.append(bk)
        best = nb
    p = min(best, key=best.get)
    pos = [p]
    for bk in reversed(back):
        p = bk[p]
        pos.append(p)
    pos.reverse()
    posmap = {k: pos[i] for i, (k, _) in enumerate(seq)}
    for k in keys:
        p = posmap.get(k)
        for vi, ni in groups[k]:
            n = voices[vi]['n'][ni]
            if n['f'] == 0 or voices[vi].get('dead') and n['f'] == 0:
                n['fg'] = 0
            elif p is None:
                n['fg'] = 1
            else:
                n['fg'] = max(1, min(4, n['f'] - p + 1))
            n['pos'] = p or 0
    # 滑音、輪撥、延音：手指跟著前一個音
    for v in voices:
        for i, n in enumerate(v['n']):
            if i and n['k'] in ('slide', 'tie') or n.get('tr'):
                n['fg'] = v['n'][i - 1]['fg']
            if n.get('bp') and n['fg'] in (1, 2) and n['f'] >= 3:
                n['fg'] = 3  # 推弦習慣用 3 指 (1、2 指輔助)
    for v in voices:
        for n in v['n']:
            n.pop('pos', None)


# ------------------------------------------------------------------ rows
def tech_of(v, n, i):
    t = []
    k = n['k']
    if k == 'slide':
        t.append('slide')
    elif k in ('hammer', 'pull'):
        t.append(k)
    elif k == 'tap':
        t.append('tap')
    if n.get('bp'):
        t.append('bend')
    if v.get('pm'):
        t.append('pm')
    if v.get('harm'):
        t.append('harm')
    if v.get('dead'):
        t.append('dead')
    if v.get('vel', 1) < 0.5:
        t.append('ghost')
    if v.get('vel', 1) > 1.1 and i == 0:
        t.append('accent')
    if n.get('tr') or (i + 1 < len(v['n']) and v['n'][i + 1].get('tr')):
        t.append('trem')
    if v.get('vib') is not None and abs(v['vib'] - n['t']) < 0.6:
        t.append('vib')
    if v.get('letring'):
        t.append('letring')
    return t


def tab_token(v, n, i):
    f = n['f']
    if v.get('dead'):
        return 'x'
    if v.get('harm'):
        return f'<{f}>' if v['harm'] == 'natural' else f"{f}({'P.H.' if v['harm'] == 'pinch' else 'A.H.'})"
    k = n['k']
    if k == 'tie':
        return f'({f})'
    s = str(f)
    if n.get('bp'):
        top = max(p[1] for p in n['bp'])
        s = f'{f}b{f + round(top)}' if abs(top - round(top)) < 0.01 else f'{f}b(+{top})'
        if n['bp'][-1][1] < top - 0.01:
            s += f'r{f}'
    if i > 0 and k in ('slide', 'hammer', 'pull', 'tap'):
        pf = v['n'][i - 1]['f']
        sym = {'slide': '/' if f > pf else '\\', 'hammer': 'h', 'pull': 'p', 'tap': 't'}[k]
        s = sym + s
    if k == 'grace':
        s = f'({f})'
    return s


def build_rows(voices, rests, measures, chords, tuning):
    items = []  # (anchor, voice, note, idx)
    for v in voices:
        for i, n in enumerate(v['n']):
            if n.get('tr') or n.get('out'):
                continue
            anchor = n['t']
            if n['k'] == 'grace' and i + 1 < len(v['n']):
                anchor = v['n'][i + 1]['t']
            items.append((anchor, v, n, i))
    items.sort(key=lambda x: (x[0], x[1]['s'], x[2]['t']))
    rows = []
    for mi, m in enumerate(measures):
        num, den = (int(x) for x in m['ts'].split('/'))
        unit = 1.5 if den == 8 and num % 3 == 0 else 4 / den
        k = 0
        while k * unit < m['len'] - 1e-6:
            b0 = m['start'] + k * unit
            b1 = min(b0 + unit, m['start'] + m['len'])
            its = [x for x in items if b0 - 1e-4 <= x[0] < b1 - 1e-4]
            rs = [r for r in rests if b0 - 1e-4 <= r['t'] < b1 - 1e-4]
            row = {'m': mi + 1, 'b': str(k + 1), 'from': round(b0, 4), 'to': round(b1, 4)}
            ch = [c for c, t in chords if b0 - 1e-4 <= t < b1 - 1e-4]
            if ch:
                row['chord'] = ch[0]
            if not its:
                sustained = any(v['n'][0]['t'] < b0 and v['end'] > b0 + 0.05 for v in voices)
                row.update(sf='—', note='（延音）' if sustained else '休止',
                           rh='延長上一個音' if sustained else (rs[0]['name'] if rs else '休止'),
                           tech=[], fg='' if sustained else '右手或左手止音', rest=not sustained)
                rows.append(row)
                k += 1
                continue
            row['from'] = round(min(b0, min(x[2]['t'] for x in its)), 4)
            # group by anchor time
            groups = {}
            for x in its:
                groups.setdefault(round(x[0], 4), []).append(x)
            sf_tokens, names, techs, fgs, last_s = [], [], [], [], None
            for gt in sorted(groups):
                g = groups[gt]
                main = [x for x in g if x[2]['k'] != 'grace']
                strings = sorted({x[1]['s'] for x in main}) or sorted({x[1]['s'] for x in g})
                if len(strings) >= 2:
                    toks = '·'.join(tab_token(x[1], x[2], x[3]) for x in sorted(main, key=lambda x: x[1]['s']))
                    sf_tokens.append(f"{'·'.join(str(s) for s in strings)}弦 {toks}")
                    nm = '/'.join(note_name(x[1], x[2], tuning) for x in sorted(main, key=lambda x: -x[1]['s']))
                    names.append(nm)
                    techs.append('chord' if len(strings) >= 3 else 'double')
                    last_s = None
                else:
                    for x in sorted(g, key=lambda x: x[2]['t']):
                        tok = tab_token(x[1], x[2], x[3])
                        if x[1]['s'] != last_s:
                            tok = f"{x[1]['s']}弦 {tok}"
                        sf_tokens.append(tok)
                        last_s = x[1]['s']
                        if x[2]['k'] == 'tie':
                            names.append('(' + note_name(x[1], x[2], tuning) + ')')
                        elif x[2]['k'] != 'grace':
                            names.append(note_name(x[1], x[2], tuning))
                for x in g:
                    techs += tech_of(x[1], x[2], x[3])
                    if x[1].get('harm') == 'natural':
                        fgs.append((x[2]['f'], -1, x[1]['s']))
                    elif x[2]['f'] > 0 and not x[1].get('dead'):
                        fgs.append((x[2]['f'], x[2]['fg'], x[1]['s']))
                    elif x[2]['f'] == 0 and not x[1].get('dead'):
                        fgs.append((0, 0, x[1]['s']))
            sf_tokens, names = squash(sf_tokens), squash(names)
            if len(names) > 10:
                names = names[:10] + ['…']
            row['sf'] = ' '.join(sf_tokens)
            row['note'] = ' – '.join(names)
            row['rh'] = rhythm_text(its, rs)
            seen = []
            for t in techs:
                if t not in seen:
                    seen.append(t)
            row['tech'] = seen
            row['fg'] = finger_text(fgs)
            rows.append(row)
            k += 1
    return rows


def squash(tokens):
    """連續相同的項目合併成「X ×n」。"""
    out = []
    for t in tokens:
        if out and out[-1][0] == t:
            out[-1][1] += 1
        else:
            out.append([t, 1])
    return [f'{t} ×{c}' if c > 1 else t for t, c in out]


def note_name(v, n, tuning):
    if v.get('dead'):
        return 'x'
    if v.get('harm'):
        return pname(tuning[v['s'] - 1] + n.get('hp', n['f'])) + '(泛)'
    nm = pname(tuning[v['s'] - 1] + n['f'])
    if n.get('bp'):
        top = max(p[1] for p in n['bp'])
        nm += '→' + pname(tuning[v['s'] - 1] + n['f'] + round(top))
    return nm


def rhythm_text(its, rs):
    ev = {}
    for x in its:
        n = x[2]
        if n['k'] in ('grace',) or n.get('tr') or n.get('out'):
            continue
        ev.setdefault(round(n['t'], 4), n.get('bn', ''))
    for r in rs:
        ev.setdefault(round(r['t'], 4), r['name'])
    seq = [ev[t] for t in sorted(ev) if ev[t]]
    out = []
    for s in seq:
        if out and out[-1][0] == s:
            out[-1][1] += 1
        else:
            out.append([s, 1])
    txt = ' + '.join(f'{s} ×{c}' if c > 1 else s for s, c in out)
    if not txt and any(x[2]['k'] == 'tie' for x in its):
        txt = '延音（連結線，不重撥）'
    if any(x[2]['k'] == 'grace' for x in its):
        txt += '（前面有倚音）'
    if any(x[2].get('tr') for x in its) or any(x[1]['n'][min(x[3] + 1, len(x[1]['n']) - 1)].get('tr') for x in its):
        txt += '，輪撥'
    return txt or '—'


def finger_text(fgs):
    seen, out = set(), []
    for f, fg, s in fgs:
        key = (f, fg, s)
        if key in seen:
            continue
        seen.add(key)
        out.append(f'{s}弦空弦' if f == 0 else f'{s}弦{f}格輕觸' if fg == -1 else f'{s}弦{f}格→{fg}指')
    if len(out) > 6:
        out = out[:6] + ['…']
    return '、'.join(out)


def rhythm_note(events, rests, bpm, measures):
    names = {}
    for e in events:
        names[e['bname']] = names.get(e['bname'], 0) + 1
    top = sorted(names.items(), key=lambda x: -x[1])[:3]
    parts = [f'速度 ♩ = {bpm}，主要節奏是' + '、'.join(f'<b>{n}</b>' for n, _ in top) + '。']
    if any('三連音' in n for n in names):
        parts.append('有三連音：一拍平均分三份，數「1-trip-let」。')
    fastest = min((e['dur'] for e in events), default=1)
    nps = bpm / 60 / fastest if fastest > 0 else 0
    if nps >= 6:
        parts.append(f'最快大約每秒 {nps:.0f} 個音，先用 {round(bpm * 0.6)} 左右練穩再加速。')
    else:
        parts.append(f'可以先用 {round(bpm * 0.7)} 左右的速度練，指法固定後再回到原速。')
    if rests:
        parts.append('休止符要確實止音（左手放鬆或右手掌輕靠琴弦）。')
    return ''.join(parts)


SCALES = {'大調五聲音階': [0, 2, 4, 7, 9], '小調五聲音階': [0, 3, 5, 7, 10], '大調音階': [0, 2, 4, 5, 7, 9, 11],
          '自然小調音階': [0, 2, 3, 5, 7, 8, 10], '藍調音階': [0, 3, 5, 6, 7, 10]}


def scale_note(voices, tuning, chord_names):
    pcs = {}
    frets = []
    for v in voices:
        if v.get('dead'):
            continue
        for n in v['n']:
            m = tuning[v['s'] - 1] + n.get('hp', n['f'])
            w = 1 if n['k'] != 'grace' else 0.3
            pcs[m % 12] = pcs.get(m % 12, 0) + w
            if n['f'] > 0:
                frets.append(n['f'])
    if not pcs:
        return '—'
    first = None
    for v in sorted(voices, key=lambda v: v['n'][0]['t']):
        if not v.get('dead'):
            first = (tuning[v['s'] - 1] + v['n'][0].get('hp', v['n'][0]['f'])) % 12
            break
    best = None
    tot = sum(pcs.values())
    for name, iv in SCALES.items():
        for r in range(12):
            st = {(r + i) % 12 for i in iv}
            cov = sum(w for p, w in pcs.items() if p in st) / tot
            score = cov - 0.02 * len(iv) + (0.03 if r == first else 0) + 0.02 * pcs.get(r, 0) / tot
            if best is None or score > best[0]:
                best = (score, name, r, cov)
    _, name, r, cov = best
    used = '、'.join(NAMES[p] for p in sorted(pcs, key=lambda p: -pcs[p]))
    txt = f'用到的音：{used}。'
    if cov > 0.92:
        txt += f'最接近 <b>{NAMES[r]} {name}</b>。'
    else:
        txt += f'大部分在 {NAMES[r]} {name}裡，另外有幾個經過音 / 半音。'
    if frets:
        frets.sort()
        lo, hi = frets[len(frets) // 10], frets[-1 - len(frets) // 10]
        txt += f'主要在 <b>{lo}–{hi} 格</b>。'
    if chord_names:
        txt += '和弦進行：' + ' → '.join(chord_names[:8]) + '。'
    return txt


# ------------------------------------------------------------------ page output
def page_html(embed_js=None):
    html = open(os.path.join(HERE, 'player.html'), encoding='utf-8').read()
    if embed_js is not None:
        html = html.replace('/*@@EMBED@@*/', embed_js)
    return html


def lick_from_file(path, track=None, bars=None, title=None, sub=None, extra=None):
    song = read_song(path)
    lick = build_lick(song, track=track, bars=bars, title=title, sub=sub, extra_notes=extra,
                      src=os.path.basename(path))
    return lick


def parse_bars(s):
    if not s:
        return None
    a, b = s.split('-')
    return int(a), int(b)


# ------------------------------------------------------------------ library (整批)
LNAME = re.compile(r'_(L\d+)_(.+?)_m(\d+)-(\d+)$')


def md_sections(md_path):
    """HushXPro练习说明.md：### L1_前奏_雙音（小節 8-11，135 BPM） 底下的條列說明。"""
    out = {}
    if not os.path.exists(md_path):
        return out
    cur = None
    for line in open(md_path, encoding='utf-8-sig'):
        mm = re.match(r'###\s+(L\d+)_', line)
        if mm:
            cur = mm.group(1)
            out[cur] = []
            continue
        if line.startswith('#'):
            cur = None
            continue
        if cur and line.startswith('- '):
            t = line[2:].strip()
            t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
            out[cur].append(t)
    return {k: '<br>'.join(v) for k, v in out.items() if v}


def song_display(folder):
    n = folder.strip()
    n = re.sub(r'^ACG-\s*', '', n)
    parts = n.split('-', 1)
    if len(parts) == 2:
        return parts[0].strip(), parts[1].strip()
    return '', n


TRAD_FIX = {'絃': '弦'}  # OpenCC s2tw 的台灣異體字，改回播放器其他地方用的字


def to_trad(obj):
    """把 JSON 物件裡的簡體中文轉繁體 (OpenCC s2tw；python -m pip install opencc-python-reimplemented)。"""
    try:
        from opencc import OpenCC
    except ImportError:
        print('警告：沒有安裝 opencc-python-reimplemented，簡體字不會轉成繁體')
        return obj
    s = OpenCC('s2tw').convert(json.dumps(obj, ensure_ascii=False))
    for a, b in TRAD_FIX.items():
        s = s.replace(a, b)
    return json.loads(s)


def course_files(folder):
    """課程資料夾 (每課一個 GP 檔，例：001空弦练习.gp5 / .gp)：同名只取一個 (優先 .gp5)。
    回傳 [(顯示名稱, 路徑)]，依課號排序。檔名只有「019.1gp5」這種的，借同課號的 .gp 檔名。"""
    stems = {}
    for p in glob.glob(os.path.join(folder, '*.gp5')) + glob.glob(os.path.join(folder, '*.gp')):
        stem, ext = os.path.splitext(os.path.basename(p))
        if stem not in stems or ext == '.gp5':
            stems[stem] = p
    def num(s):
        m = re.match(r'\s*(\d+(?:\.\d+)?)', s)
        return m.group(1) if m else ''
    res = []
    for stem, p in stems.items():
        n = num(stem)
        rest = stem[len(n):].strip()
        if re.fullmatch(r'gp\d?', rest, re.I):  # 019.1gp5 → 借同課號另一個檔的名稱 (內容重複的之後會去掉)
            alt = [s for s in stems if s != stem and num(s) == n]
            rest = alt[0][len(n):].strip() if alt else rest
        rest = re.sub(r'(?<=[一-鿿+])(?=[A-Za-z])', ' ', rest)  # 中英文之間空一格
        res.append((f'{n} {rest}'.strip(), p, float(n) if n else 9999.0))
    res.sort(key=lambda x: (x[2], os.path.splitext(x[1])[1] != '.gp5', x[0]))
    return [(name, p) for name, p, _ in res]


def split_course(meas_notes, nums, seg=8, min_full=13):
    """整課太長時切段：去掉頭尾空小節，每 seg 小節一段 (最後不足 4 小節併到前一段)。"""
    idx = [i for i, c in enumerate(meas_notes) if c]
    if not idx:
        return None, []
    a, b = idx[0], idx[-1]
    full = (nums[a], nums[b])
    n = b - a + 1
    if n < min_full:
        return full, []
    segs, i = [], a
    while i <= b:
        j = min(i + seg - 1, b)
        if b - j < 4 and j < b:
            j = b
        segs.append((nums[i], nums[j]))
        i = j + 1
    return full, segs


def build_course(folder, series, prefix, start, errors):
    """一個課程資料夾 → 多個 song 條目 (一課一條；長的課再切 8 小節一段)。"""
    songs, seen = [], set()
    for k, (name, p) in enumerate(course_files(folder)):
        try:
            song = read_song(p)
            # 多軌 (例：020 八度滑音 有 Clean / Drive / Bass)：主軌取音符最多的吉他軌，其他吉他軌各加一條「整課」
            gts = [(sum(len(b['notes']) for m in t['measures'] for b in m['beats']), i)
                   for i, t in enumerate(song['tracks']) if 'bass' not in t['name'].lower()]
            gts = sorted([g for g in gts if g[0]], reverse=True) or [(0, 0)]
            ti = gts[0][1]
            tr = song['tracks'][ti]
            cnt = [sum(len(b['notes']) for b in m['beats']) for m in tr['measures']]
            sig = (song['tempo'], tuple(cnt))
            if sig in seen:  # 內容一樣的重複檔
                continue
            seen.add(sig)
            full, segs = split_course(cnt, [m['num'] for m in tr['measures']])
            if not full:
                continue
            licks, entries = [], []
            parts = [('整課', full, ti)] + [(f'第 {x}–{y} 小節', (x, y), ti) for x, y in segs]
            parts += [(f'整課（{song["tracks"][i]["name"]}）', None, i) for _, i in gts[1:]]
            for lab, rng, t in parts:
                lk = build_lick(song, track=t, bars=rng, title=f'{name}・{lab}',
                                sub=f'{series}，{name}' + ('' if lab == '整課' else f'（{lab}）'),
                                src=os.path.basename(p))
                lk['chips'] = [c for c in lk['chips'] if not c.startswith(('原曲', '音軌 '))]
                licks.append(lk)
                entries.append({'name': lab, 'bars': f'm{rng[0]}-{rng[1]}' if rng else f"{len(lk['measures'])} 小節", 'bpm': lk['bpm'],
                                'tech': sorted({t for r in lk['rows'] for t in r['tech']})})
            songs.append((f'{prefix}{start + len(songs):03d}', {'song': name, 'series': series, 'licks': licks}, entries))
        except Exception as e:
            errors.append((p, repr(e)))
    return songs


def full_song_timing(folder, errors):
    """歌曲資料夾裡的整首 GP (跟人聲練習庫同一個選法：.gp5 優先、不要教學版) 的時間資料；沒有就回 None。"""
    import vocal2lib
    cands = (sorted(glob.glob(os.path.join(folder, '*.gp5')), key=lambda f: ('教学' in f, f)) +
             sorted(glob.glob(os.path.join(folder, '*.gp')), key=lambda f: ('教学' in f, f)))
    for f in cands:
        try:
            return vocal2lib.song_timing(f)
        except Exception as e:  # noqa: BLE001
            errors.append((f, 'song_timing ' + repr(e)))
    return None


def orig_pos(tmg, bar, total):
    """Lick (= 整首 GP 的第 bar 小節開始，2026-12-03 檢查 695/696 個 Lick 音符完全對得上) 在整首 GP 的時間：
    [[Lick 的拍, GP 秒, BPM], …]，第一個是開頭，之後是 Lick 範圍內的變速點。"""
    import vocal2lib
    if not 1 <= bar <= len(tmg['meas']):
        return None
    b0, tm = tmg['meas'][bar - 1], tmg['tm']
    out = [[0, round(vocal2lib.sec_at(tm, b0), 3), vocal2lib.bpm_at(tm, b0)]]
    for b, bpm in tm:
        if b0 + 1e-6 < b < b0 + total - 1e-6:
            out.append([round(b - b0, 4), round(vocal2lib.sec_at(tm, b), 3), bpm])
    return out


def build_library(root, outdir, extras=None, courses=None, extra_groups=None):
    os.makedirs(os.path.join(outdir, 'data'), exist_ok=True)
    index, errors, bundle = [], [], {}
    groups = ([('課件', extras)] if extras else []) + [(g[0], g[1:]) for g in (extra_groups or [])]
    for gi, (gname, paths) in enumerate(groups, 1):  # 手寫 / 看圖分析的 lick (.json)，放在最前面的「課件」分類 (k001、k002…)
        ex = []
        for pth in paths:
            lk = json.load(open(pth, encoding='utf-8'))
            sc = lk.get('score')
            if sc and not sc.startswith('data:'):  # 原譜圖片 (相對於 .json)：嵌成 data URI，頁面直接顯示原圖、不畫五線譜
                ip = os.path.join(os.path.dirname(os.path.abspath(pth)), sc)
                mime = 'image/png' if ip.lower().endswith('.png') else 'image/jpeg'
                lk['score'] = f"data:{mime};base64,{base64.b64encode(open(ip, 'rb').read()).decode()}"
            ex.append(lk)
        key = f'k{gi:03d}'
        bundle[key] = {'song': gname, 'series': '課件', 'licks': ex}
        with open(os.path.join(outdir, 'data', key + '.json'), 'w', encoding='utf-8') as fp:
            json.dump(bundle[key], fp, ensure_ascii=False, separators=(',', ':'))
        index.append({'id': key, 'series': '課件', 'song': gname,
                      'licks': [{'name': lk['title'], 'bars': f"{len(lk.get('measures') or []) or round(lk['total'] / (lk.get('beatsPerBar') or 4))} 小節",
                                 'bpm': lk['bpm'], 'tech': sorted({t for r in lk['rows'] for t in r.get('tech', [])})} for lk in ex]})
    for ci, (cdir, cname) in enumerate(courses or []):  # 課程資料夾：一課一條，id b001、c001…
        for key, data, entries in build_course(cdir, cname, 'bcdefghij'[ci], 1, errors):
            bundle[key] = data
            with open(os.path.join(outdir, 'data', key + '.json'), 'w', encoding='utf-8') as fp:
                json.dump(data, fp, ensure_ascii=False, separators=(',', ':'))
            index.append({'id': key, 'series': cname, 'song': data['song'], 'licks': entries, 'course': 1})
    folders =sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)))
    sid = 0
    for d in folders:
        lickdir = os.path.join(root, d, 'Lick练习')
        files = glob.glob(os.path.join(lickdir, '*.gp5')) + glob.glob(os.path.join(lickdir, '*.gp'))
        if not files:
            continue
        files.sort(key=lambda p: int(re.search(r'_L(\d+)_', os.path.basename(p)).group(1))
                   if re.search(r'_L(\d+)_', os.path.basename(p)) else 999)
        series, song = song_display(d)
        md = md_sections(os.path.join(root, d, 'HushXPro练习说明.md'))
        sid += 1
        key = f's{sid:03d}'
        licks, entries = [], []
        tmg = full_song_timing(os.path.join(root, d), errors)
        for f in files:
            base = os.path.splitext(os.path.basename(f))[0]
            mm = LNAME.search(base)
            lname = f'{mm.group(1)} {mm.group(2)}' if mm else base
            bars = f'm{mm.group(3)}-{mm.group(4)}' if mm else ''
            try:
                lick = lick_from_file(f, title=f'{song}・{lname}',
                                      sub=f'{series + "・" if series else ""}{song}，{lname.split(" ", 1)[-1]}' +
                                          (f'（原曲第 {mm.group(3)}–{mm.group(4)} 小節）' if mm else ''),
                                      extra=md.get(mm.group(1)) if mm else None)
                if mm:
                    lick['chips'] = [c for c in lick['chips'] if not c.startswith('原曲')] + \
                                    [f'原曲第 {mm.group(3)}–{mm.group(4)} 小節']
                lick['chips'] = [c for c in lick['chips'] if not c.startswith('音軌 ')]
                if mm and tmg:
                    tp = orig_pos(tmg, int(mm.group(3)), lick['total'])
                    if tp:
                        lick['orig'] = tp
                licks.append(lick)
                entries.append({'name': lname, 'bars': bars, 'bpm': lick['bpm'],
                                'tech': sorted({t for r in lick['rows'] for t in r['tech']})})
            except Exception as e:
                errors.append((f, repr(e)))
            data = {'song': song, 'series': series, 'licks': licks}
        if tmg and any('orig' in lk for lk in licks):
            data['dir'] = d          # 原始資料夾名稱 (對 mp3 用，不轉繁體)
            data['on'] = tmg['on']   # 整首 GP 所有軌的起音差分 (0.01 秒)，原曲自動對齊用
            data['pcs'] = tmg['pcs']  # 整首每拍在響的音級 [秒差分 (0.01 秒), 12 bit, …]，chroma 找小節用
        bundle[key] = data
        with open(os.path.join(outdir, 'data', key + '.json'), 'w', encoding='utf-8') as fp:
            json.dump(data, fp, ensure_ascii=False, separators=(',', ':'))
        index.append({'id': key, 'series': series, 'song': song, 'licks': entries, **({'dir': d} if 'dir' in data else {})})
    # 簡體 (歌名、課名、說明) → 繁體：整包 JSON 轉一次再重寫 data/*.json
    dirs = {k: v['dir'] for k, v in bundle.items() if 'dir' in v}
    index, bundle = to_trad(index), to_trad(bundle)
    for e in index:
        if e['id'] in dirs:
            e['dir'] = dirs[e['id']]
    for key, data in bundle.items():
        if key in dirs:
            data['dir'] = dirs[key]
        with open(os.path.join(outdir, 'data', key + '.json'), 'w', encoding='utf-8') as fp:
            json.dump(data, fp, ensure_ascii=False, separators=(',', ':'))
    with open(os.path.join(outdir, 'data', 'index.json'), 'w', encoding='utf-8') as fp:
        json.dump(index, fp, ensure_ascii=False, separators=(',', ':'))
    with open(os.path.join(outdir, 'index.html'), 'w', encoding='utf-8') as fp:
        fp.write(page_html())  # 搭配 data/*.json (本機 http server 或可附檔發佈時)
    # 單一檔案版：所有資料內嵌，可以直接發佈成 Artifact
    lib = json.dumps({'index': index, 'songs': bundle}, ensure_ascii=False, separators=(',', ':')).replace('</', '<' + chr(92) + '/')
    with open(os.path.join(outdir, 'bundle.html'), 'w', encoding='utf-8') as fp:
        fp.write(page_html('window.LICK_LIB=' + lib + ';'))
    return index, errors


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['single', 'embed', 'library', 'dump'])
    ap.add_argument('path')
    ap.add_argument('-o', '--out')
    ap.add_argument('--track', type=int)
    ap.add_argument('--bars')
    ap.add_argument('--title')
    ap.add_argument('--sub')
    ap.add_argument('--extra', nargs='*', help='library：額外放進「課件」分類的 LICK .json')
    ap.add_argument('--extra-group', nargs='+', action='append', metavar='NAME_OR_JSON',
                    help='library：課件裡另一組 (k002、k003…)，第一個是名稱，後面是 .json，例 --extra-group 樂理 examples/theory_*.json')
    ap.add_argument('--course', nargs=2, action='append', metavar=('DIR', 'NAME'),
                    help='library：課程資料夾 (每課一個 GP 檔) 做成一個分類，例 --course "D:/.../GTP曲谱" 基礎課')
    a = ap.parse_args()
    if a.cmd in ('single', 'dump'):
        lick = lick_from_file(a.path, track=a.track, bars=parse_bars(a.bars), title=a.title, sub=a.sub)
        js = json.dumps(lick, ensure_ascii=False, separators=(',', ':'))
        if a.cmd == 'dump':
            print(json.dumps(lick, ensure_ascii=False, indent=1))
            return
        html = page_html('window.LICK_EMBED=' + js + ';')
        html = html.replace('<title>Lick 練習庫</title>', f'<title>{lick["title"]}</title>', 1)
        open(a.out, 'w', encoding='utf-8').write(html)
        print('wrote', a.out, len(html), 'bytes')
    elif a.cmd == 'embed':
        src = open(a.path, encoding='utf-8').read().strip()
        if a.path.endswith('.json'):
            src = 'window.LICK_EMBED=' + src + ';'
        title = re.search(r"title\s*:\s*['\"]([^'\"]+)", src) or re.search(r'"title"\s*:\s*"([^"]+)', src)
        html = page_html(src)
        if title:
            html = html.replace('<title>Lick 練習庫</title>', f'<title>{title.group(1)}</title>', 1)
        open(a.out, 'w', encoding='utf-8').write(html)
        print('wrote', a.out, len(html), 'bytes')
    else:
        index, errors = build_library(a.path, a.out, a.extra, a.course, a.extra_group)
        n = sum(len(s['licks']) for s in index)
        print(f'{len(index)} songs, {n} licks, {len(errors)} errors')
        for f, e in errors[:20]:
            print('ERR', f, e)


if __name__ == '__main__':
    main()

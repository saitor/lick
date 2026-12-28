"""吉他 Lick 練習庫 → 電鋼琴練習頁 (同一批歌曲 / 課程 / 課件)。

用法：
  python -X utf8 piano2lib.py <bundle.html 或 index.html> -o <輸出資料夾> [--player piano_player.html]

讀 gp2lick.py library 產生的 bundle.html (或已發佈的 PWA index.html) 裡的 window.LICK_LIB，
把每個 Lick 的吉他 voices 轉成鋼琴音符 (實際音高、時間)，去掉弦 / 格 / 吉他指法等只跟吉他有關的資料，
輸出：
  piano_bundle.html   電鋼琴練習頁 (資料內嵌、去掉 doctype 的版本，給 make_pwa.py --piano)

吉他技巧 → 鋼琴：
  撥弦 / 搥 / 勾 / 點弦 / 滑音到的音  → 各彈一個音 (搥勾滑標成圓滑線 leg)
  延音 (tie)                           → 延長前一個音，不重彈
  推弦 / 回弦 (bp)                     → 音高每變一個半音以上就彈一個新音 (推到的音標 bend)；預推直接彈推到的音
  倚音                                 → 倚音 (grace)
  幽靈音 (vel < 0.5)                   → 輕彈 (soft)
  重音 (vel > 1.1，第一個撥的音)       → 重音 > (acc，flag 32)
  死音 x                               → 去掉 (沒有音高)
  泛音                                 → 彈泛音的實際音高 (hp)
  往外滑出 (out)                       → 前一個音提早結束
音符格式：[拍, 長度(拍), MIDI(吉他實際音高), 旗標]  旗標 1 倚音、2 輕彈、4 圓滑(接前一個音)、8 推弦改彈、16 滑音改彈
鋼琴頁預設彈「吉他譜上的音高」(= 實際音高 + 12)，頁面上可以改八度。
"""
import argparse, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
F_GRACE, F_SOFT, F_LEG, F_BEND, F_SLIDE, F_ACC = 1, 2, 4, 8, 16, 32


def load_lib(path):
    t = open(path, encoding='utf-8').read()
    p = 'window.LICK_LIB='
    i = t.index(p) + len(p)
    j = t.index(';</script>', i)
    return json.loads(t[i:j].replace('<\\/', '</'))


def voice_notes(v, tune):
    """一條 voice (同一條弦只撥一次的連續音) → 鋼琴音符 list"""
    if v.get('dead'):
        return []
    base = tune[v['s'] - 1]
    soft = (v.get('vel') or 1) < 0.5
    acc = (v.get('vel') or 1) > 1.1     # 重音 >：只標第一個撥的音
    ns = v['n']
    out, cur = [], None
    for i, n in enumerate(ns):
        nxt = ns[i + 1]['t'] if i + 1 < len(ns) else v['end']
        if n.get('out'):               # 往外滑出：前一個音在這裡結束
            if cur:
                cur['e'] = min(cur['e'], n['t'])
            continue
        m0 = base + (n['hp'] if n.get('hp') is not None else n['f'])
        k = n.get('k', 'pick')
        if n.get('bp'):
            pts = n['bp']
        elif k == 'bend':
            pts = [[0, 0], [0.25, n.get('st') or 2]]
        else:
            pts = [[0, 0]]
        segs = []
        for dt, sem in pts:
            tt = n['t'] + dt
            if segs and tt >= nxt - 1e-6:
                break
            s = int(round(sem))
            if not segs or s != segs[-1][1]:
                segs.append((tt, s))
        for j, (tt, s) in enumerate(segs):
            m = m0 + s
            if j == 0 and k == 'tie' and cur and cur['m'] == m:
                continue                # 延音：不重彈
            f = 0
            if soft:
                f |= F_SOFT
            if j == 0 and k == 'grace':
                f |= F_GRACE
            if acc and j == 0 and (k == 'pick' or i == 1 and ns[0].get('k') == 'grace'):
                f |= F_ACC
            if cur and (j > 0 or k in ('slide', 'hammer', 'pull', 'tap', 'tie')):
                f |= F_LEG
            if j > 0 or s:
                f |= F_BEND
            if j == 0 and k == 'slide':
                f |= F_SLIDE
            if cur:
                cur['e'] = min(cur['e'], tt)
            cur = {'t': tt, 'e': v['end'], 'm': m, 'f': f}
            out.append(cur)
    # 推弦推到的音太短 (< 0.15 拍，例 推上去馬上換下一個音)：鋼琴上會變成兩個黏在一起的音，拿掉，前一個音延長
    res = []
    for o in out:
        if o['f'] & F_BEND and o['e'] - o['t'] < 0.15 and res and abs(res[-1]['e'] - o['t']) < 1e-6:
            res[-1]['e'] = o['e']
            continue
        res.append(o)
    return [o for o in res if o['e'] - o['t'] > 0.005]


def lick_piano(lk):
    tune = lk.get('tuning') or [64, 59, 55, 50, 45, 40]
    ps = []
    for v in lk['voices']:
        ps += voice_notes(v, tune)
    # 同一時間同一個音 (例 和弦重複) 只留一個
    ps.sort(key=lambda o: (o['t'], o['m']))
    uniq = []
    for o in ps:
        if uniq and abs(uniq[-1]['t'] - o['t']) < 0.01 and uniq[-1]['m'] == o['m']:
            uniq[-1]['e'] = max(uniq[-1]['e'], o['e'])
            continue
        uniq.append(o)
    r = lambda x: round(x, 4)
    meas = lk.get('measures')
    if not meas:
        bpb = lk.get('beatsPerBar') or 4
        meas, s = [], 0
        while s < lk['total'] - 1e-6:
            meas.append({'start': s, 'len': min(bpb, lk['total'] - s), 'ts': f'{bpb}/4'})
            s += bpb
    chips = [c for c in (lk.get('chips') or [])
             if not re.search(r'Drop|調音|标准|標準|降半音|降全音|Open |音軌|弦', c)]
    sub = '。'.join(s for s in (lk.get('sub') or '').split('。') if s and not re.search(r'指板|弦|格|撥|手指', s))
    if sub and not sub.endswith('。') and (lk.get('sub') or '').endswith('。'):
        sub += '。'
    rhy = next((n['p'] for n in (lk.get('notes') or []) if n.get('h') == '節奏'), '')
    out = {
        'title': lk['title'], 'sub': sub, 'chips': chips, 'bpm': lk['bpm'], 'total': lk['total'],
        'meas': [[r(m['start']), r(m['len']), m.get('ts', '4/4')] for m in meas],
        'chords': lk.get('chords') or [],
        'p': [[r(o['t']), r(o['e'] - o['t']), o['m'], o['f']] for o in uniq],
        'rows': [[x.get('m'), x.get('b'), r(x.get('from', 0)), r(x.get('to', 0)), x.get('chord') or '',
                  x.get('note') or '', x.get('rh') or '', 1 if x.get('rest') else 0] for x in (lk.get('rows') or [])],
    }
    for k in ('swing', 'swing16', 'flats'):
        if lk.get(k):
            out[k] = 1
    if lk.get('tripletMeasures'):
        out['tm'] = lk['tripletMeasures']
    if lk.get('orig'):
        out['orig'] = lk['orig']
    if rhy:
        out['rhy'] = rhy
    return out


def convert(lib):
    songs = {}
    for sid, s in lib['songs'].items():
        d = {k: s[k] for k in ('song', 'series', 'dir', 'on', 'pcs') if k in s}
        d['licks'] = [lick_piano(lk) for lk in s['licks']]
        songs[sid] = d
    index = []
    for e in lib['index']:
        e2 = {k: v for k, v in e.items() if k != 'licks'}
        e2['licks'] = [{'name': l['name'], 'bars': l['bars'], 'bpm': l['bpm']} for l in e['licks']]
        index.append(e2)
    return {'index': index, 'songs': songs}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('src', help='gp2lick.py library 的 bundle.html，或 PWA 的 index.html')
    ap.add_argument('-o', '--out', required=True)
    ap.add_argument('--player', default=os.path.join(HERE, 'piano_player.html'))
    a = ap.parse_args()
    lib = convert(load_lib(a.src))
    os.makedirs(a.out, exist_ok=True)
    js = json.dumps(lib, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    page = open(a.player, encoding='utf-8').read().replace('/*@@EMBED@@*/', 'window.PIANO_LIB=' + js + ';')
    p = os.path.join(a.out, 'piano_bundle.html')
    open(p, 'w', encoding='utf-8', newline='\n').write(page)
    nl = sum(len(s['licks']) for s in lib['songs'].values())
    nn = sum(len(l['p']) for s in lib['songs'].values() for l in s['licks'])
    empty = [(sid, l['title']) for sid, s in lib['songs'].items() for l in s['licks'] if not l['p']]
    print(f'{len(lib["index"])} songs, {nl} licks, {nn} notes, {len(empty)} empty, {os.path.getsize(p) / 1e6:.1f} MB → {p}')
    for e in empty[:10]:
        print('  沒有音：', *e)


if __name__ == '__main__':
    main()

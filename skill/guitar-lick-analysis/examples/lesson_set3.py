"""課件第 14 句起 (2026-12-07 使用者傳來的譜圖照片)。做法和 lesson_set2.py 一樣 (共用它的 n() / song())。

  python -X utf8 examples/lesson_set3.py            # 在 <SKILL> 執行 → examples/lesson3_01.json …
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import gp2lick  # noqa: E402
from lesson_set2 import n, song  # noqa: E402

LICKS = []


def lick(title, bpm, bars, chords, sub, what, notes, chips=()):
    LICKS.append((title, bpm, bars, chords, sub, what, notes, chips))


# ---- 1. C → G → C 勾弦下行 (譜上標十六分 swing；照課件第 1、2 句的讀法彈直的十六分)
lick('C → G 勾弦下行樂句', 90, 3, [('C', 0), ('G', 4), ('F', 6), ('C', 8)],
     'C 大調五聲音階 (C D E G A) 在 1～3 弦 5～9 格：每弦「8 格勾 5 格」一路往低音弦走，第 2 小節用帶倚音的雙音 (C + A、E + G) 點出 F 和 G 的和弦音，最後回到 C。',
     '勾弦 (p) 要勾出聲音、不要只是放開手指；第 1 小節最後的 D 用延音線連到第 2 小節再往下滑出；第 2 小節雙音的倚音 (8→10、7→9) 要和另一條弦一起撥，第 2 個雙音短一點 (斷奏)。', [
    # 第 1 小節 (C)
    n(0, .25, 1, 8, h=1), n(.25, .25, 1, 5), n(.5, .25, 2, 8, h=1), n(.75, .25, 2, 5),
    n(1, .25, 1, 5), n(1.25, .25, 2, 8, h=1), n(1.5, .25, 2, 5), n(1.75, .25, 3, 7),
    n(2, .25, 2, 8, h=1), n(2.25, .25, 2, 5), n(2.5, .25, 3, 7, h=1), n(2.75, .25, 3, 5),
    n(3, .5, 3, 9, gr=(7, 'hammer')), n(3.5, .25, 2, 8), n(3.75, 1.25, 3, 7, out='down'),
    # 第 2 小節 (G，第 3 拍 F)
    n(6, .5, 2, 10, gr=(8, 'hammer')), n(6, .5, 1, 8),
    n(6.5, .25, 2, 8), n(6.5, .25, 1, 8),
    n(7, .5, 3, 9, gr=(7, 'hammer'), h=1), n(7, .5, 2, 8), n(7.5, .5, 3, 7),
    # 第 3 小節 (C)
    n(8, 1.5, 3, 5), n(9.5, .25, 4, 7, h=1), n(9.75, .25, 4, 5),
    n(10, .25, 3, 5), n(10.25, .25, 3, 5), n(10.5, .25, 3, 7, sl=1), n(10.75, .25, 3, 9)],
    ['十六分音符彈直的 (不搖擺)'])


# ---- 2. C → G → F 十六分節奏樂句 (同樣的 swing 記號，照直的十六分)
G = lambda *a, **k: dict(n(*a, **k), ghost=1)   # 幽靈音 (7)
S = lambda *a, **k: dict(n(*a, **k), stac=1)    # 斷奏 (音符上的點)
A = lambda *a, **k: dict(n(*a, **k), acc=1)     # 重音 >


def riff(t):  # 一拍：3 弦 5、5，4 弦 7、5 (四個音都撥，譜上沒有圓滑線)；3 弦 5 (C) 重音
    return [A(t, .25, 3, 5), A(t + .25, .25, 3, 5), n(t + .5, .25, 4, 7), n(t + .75, .25, 4, 5)]


def beat2(t):  # 八分 3 弦 5 + 幽靈音 (7) + 3 弦 5；兩個 3 弦 5 重音
    return [A(t, .5, 3, 5), G(t + .5, .25, 4, 7), A(t + .75, .25, 3, 5)]


lick('C → G → F 十六分節奏樂句', 90, 5, [('C', 0), ('G', 4), ('F', 6), ('C', 8), ('G', 12), ('F', 14), ('C', 16)],
     'C 大調五聲音階在 3、4 弦 5～7 格的十六分音符節奏型 (C C A G)，夾幽靈音和十六分休止；第 2、4 小節換到 F 時用倚音帶出 3 弦 9 格的 E 和 2 弦 8 格的 G，最後 3 弦 7→8→7 滑音再勾到 5 格的 C 收尾。',
     '十六分音符要平均 (譜上標十六分 swing，這裡照課件第 1、2 句彈直的)；(7) 是幽靈音，輕輕碰出悶悶的聲音就好；第 1、3 小節第 3 拍開頭有十六分休止，右手空一下再進來。'
     '第 4 小節最後 7→8→7 滑音很快 (三十二分音符)，接著勾到 5 格，最後往下滑出。'
     '標 > 的是重音：每個 3 弦 5 格的 C，和換到 F 時的 9、8、7 格要撥重一點，其他音放輕，做出律動。', [
    # 第 1 小節 (C)
    *riff(0), *beat2(1), A(2.25, .25, 3, 5), n(2.5, .25, 4, 7), n(2.75, .25, 4, 5), *riff(3),
    # 第 2 小節 (G → F)
    *riff(4), *beat2(5), A(6, .5, 3, 9, gr=(7, 'hammer')), dict(S(6.5, .5, 2, 8), acc=1),
    A(7, .25, 3, 7, gr=(9, 'hammer'), h=1), n(7.25, .25, 3, 5), n(7.5, .25, 4, 7), n(7.75, .25, 4, 5),
    # 第 3 小節 (C) = 第 1 小節
    *riff(8), *beat2(9), A(10.25, .25, 3, 5), n(10.5, .25, 4, 7), n(10.75, .25, 4, 5), *riff(11),
    # 第 4 小節 (G → F)
    *riff(12), *beat2(13), A(14, .5, 3, 9, gr=(7, 'hammer')), dict(S(14.5, .5, 2, 8), acc=1),
    A(15, .75, 3, 7, gr=(9, 'hammer'), sl=1), n(15.75, .125, 3, 8, sl=1), n(15.875, .125, 3, 7, h=1),
    # 第 5 小節 (C)
    n(16, 4, 3, 5, out='down')],
    ['十六分音符彈直的 (不搖擺)'])


FLATS = {2}  # 第 4 小節的 E♭


def build():
    out = []
    for i, (title, bpm, bars, chords, sub, what, notes, chips) in enumerate(LICKS, 1):
        lk = gp2lick.build_lick(song(title, bpm, bars, notes, chords), title=title, sub=sub, extra_notes=what)
        # 和弦落在延音線上時 song() 會移到下一個音，改回譜上的位置
        lk['chords'] = [[c, float(t)] for c, t in chords]
        for r in lk['rows']:
            r['chord'] = next((c for c, t in chords if abs(t - ((int(r['m']) - 1) * 4 + int(str(r['b'])[0]) - 1)) < 1e-6), None)
        if i in FLATS:  # 五線譜 / 逐拍表的黑鍵寫降記號 (E♭ 不寫 D#)
            lk['flats'] = True
            fl = {'C#': 'D♭', 'D#': 'E♭', 'F#': 'G♭', 'G#': 'A♭', 'A#': 'B♭'}
            for r in lk['rows']:
                for a, b in fl.items():
                    r['note'] = (r.get('note') or '').replace(a, b)
        lk['chips'] = [c for c in lk['chips'] if not c.startswith('音軌')] + list(chips)
        lk['notes'] = [x for x in lk['notes'] if x['h'] != '指法說明'] + [
            {'h': '指法說明', 'p': '圓圈裡的手指是程式依「一指一格、少換把位」排的建議，譜上沒有標指法；順手的話可以照自己的方式。'}]
        p = os.path.join(HERE, f'lesson3_{i:02d}.json')
        with open(p, 'w', encoding='utf-8') as fp:
            json.dump(lk, fp, ensure_ascii=False, indent=1)
        out.append(p)
        print(f'{i:2d} {title}  {len(notes)} 音  {lk["total"]} 拍  {sorted({t for r in lk["rows"] for t in r["tech"]})}')
    return out


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    build()

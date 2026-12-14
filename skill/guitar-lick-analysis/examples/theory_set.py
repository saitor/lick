"""樂理課件 (2026-12-14)：四度圈找音、C 大調順階三和弦、C 小調音階、小三和弦、七和弦琶音。

使用者給的是指板圖 / 練習表 (沒有節奏的譜)，這裡照圖上的位置排成可以播放的練習：
節奏是練習用的建議 (四分 / 八分 / 三連音)，位置都照原圖 (原圖不放網站)。
做成課件裡的另一組 `k002` (gp2lick.py library 用 `--extra-group 樂理 examples/theory_*.json`)。

  python -X utf8 examples/theory_set.py            # 在 <SKILL> 執行 → examples/theory_01.json …

指板圖的讀法：圖上最上面一條線 = 1 弦；圓點畫在弦上、兩條琴格線中間 = 那一格。
圖裡畫到指板外面 (1 弦上方) 的點，是同一個指型照 G→B 弦的規則延伸，這裡改成 1 弦上同音高的格數。
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import gp2lick  # noqa: E402
from lesson_set2 import n, song  # noqa: E402

OPEN = {1: 64, 2: 59, 3: 55, 4: 50, 5: 45, 6: 40}
PC = {'C': 0, 'Db': 1, 'D': 2, 'Eb': 3, 'E': 4, 'F': 5, 'Gb': 6, 'G': 7, 'Ab': 8, 'A': 9, 'Bb': 10, 'B': 11}
LICKS = []
CHIP = '樂理練習：位置照指板圖，節奏是建議'


def lick(title, bpm, bars, chords, sub, what, notes, chips=()):
    LICKS.append((title, bpm, bars, chords, sub, what, notes, [CHIP] + list(chips)))


def pitch(sf):
    return OPEN[sf[0]] + sf[1]


def up_down(shapes, t0=0.0, step=.5, top_repeat=False):
    """每個指型：低→高一次、高→低一次 (最高音不重複)，一個接一個"""
    out, t = [], t0
    for sh in shapes:
        sh = sorted(sh, key=pitch)
        seq = sh + (sh[::-1] if top_repeat else sh[-2::-1])
        for s, f in seq:
            out.append(n(t, step, s, f))
            t += step
    return out, t


# ---- 1、2. 四度圈：每條弦找根音
KEYS = ['C', 'F', 'Bb', 'Eb', 'Ab', 'Db', 'Gb', 'B', 'E', 'A', 'D', 'G']
ORDER = [6, 5, 4, 3, 2, 1, 1, 2, 3, 4, 5, 6]


def root_fret(s, key):
    f = (PC[key] - OPEN[s]) % 12
    return f or 12


for part, keys in ((1, KEYS[:6]), (2, KEYS[6:])):
    notes, chords = [], []
    for ki, key in enumerate(keys):
        t0 = ki * 12
        chords.append((key, t0))
        for i, s in enumerate(ORDER):
            notes.append(n(t0 + i, 1, s, root_fret(s, key)))
    lick(f'四度圈找根音 ({"→".join(keys)})', 80, 18, chords,
         f'沿著四度圈 ({" → ".join(KEYS)}) 每個調 3 小節：從 6 弦往上在每條弦找到根音，到 1 弦再一路回到 6 弦。這一句是第 {part} 段的 6 個調。',
         '每條弦的根音都在 1～12 格裡找 (空弦的音改按 12 格)。邊彈邊唸音名；熟了之後不看指板、用節拍器 ♩=60 起慢慢加快。'
         '找音的規則：6 弦和 1 弦同一格；6 弦 → 4 弦、5 弦 → 3 弦都是往高 2 格的八度；3 弦 → 1 弦、4 弦 → 2 弦往高 3 格。',
         notes, ['四分音符', '每個調 3 小節'])

# ---- 3. C 大調順階三和弦 (1～3 弦，原位)
TRI = [('C', (5, 5, 3)), ('Dm', (7, 6, 5)), ('Em', (9, 8, 7)), ('F', (10, 10, 8)), ('G', (12, 12, 10)),
       ('Am', (14, 13, 12)), ('Bdim', (16, 15, 13)), ('C', (17, 17, 15))]
notes, chords = [], []
for i, (c, (g3, g2, g1)) in enumerate(TRI):
    t0 = i * 4
    chords.append((c, t0))
    last = i == len(TRI) - 1
    for s, f in ((3, g3), (2, g2), (1, g1)):
        notes.append(n(t0, 4 if last else 2, s, f))
    if not last:
        for k, (s, f) in enumerate(((3, g3), (2, g2), (1, g1), (2, g2))):
            notes.append(n(t0 + 2 + k * .5, .5, s, f))
lick('C 大調順階三和弦 (1～3 弦)', 70, 8, chords,
     'C 大調的七個順階三和弦 (I C、ii Dm、iii Em、IV F、V G、vi Am、vii° Bdim) 都用 1～3 弦的原位 (根音在 3 弦)，一路往上，最後回到高八度的 C。',
     '每個和弦先刷 3 條弦 (兩拍)，再照 3 → 2 → 1 → 2 弦分解。只刷 3 條弦、其他弦不要出聲；注意大三和弦 (C F G)、小三和弦 (Dm Em Am)、減三和弦 (Bdim) 的形狀差在哪。Bdim 很不穩定，聽它怎麼解決回 C。',
     notes, ['每個和弦 1 小節：刷 2 拍 + 八分分解'])

# ---- 4、5. C 小調音階 (自然小調 R 2 ♭3 4 5 ♭6 ♭7)
BOX = [  # 三條弦一組、同一把位
    [(5, 3), (5, 5), (5, 6), (4, 3), (4, 5), (4, 6), (3, 3), (3, 5)],
    [(6, 8), (6, 10), (6, 11), (5, 8), (5, 10), (5, 11), (4, 8), (4, 10)],
    [(3, 5), (3, 7), (3, 8), (2, 6), (2, 8), (2, 9), (1, 6), (1, 8)],
    [(4, 10), (4, 12), (4, 13), (3, 10), (3, 12), (3, 13), (2, 11), (2, 13)]]
DIAG = [  # 一弦三音、斜著往高把位走
    [(6, 8), (5, 5), (5, 6), (5, 8), (4, 5), (4, 6), (4, 8), (3, 5)],
    [(5, 15), (4, 12), (4, 13), (4, 15), (3, 12), (3, 13), (3, 15), (2, 13)],
    [(4, 10), (3, 7), (3, 8), (3, 10), (2, 8), (2, 9), (2, 11), (1, 8)],
    [(3, 5), (2, 3), (2, 4), (2, 6), (1, 3), (1, 4), (1, 6), (1, 8)]]
MIN_WHAT = ('C 自然小調 = C D E♭ F G A♭ B♭ C (R 2 ♭3 4 5 ♭6 ♭7)。每個位置上行 8 個音、下行 7 個音，一拍兩個八分音符。'
            '彈的時候唸級數，記住 R、♭3、5 (小三和弦的音) 在每個位置的哪裡。')
for title, shapes, sub in (
        ('C 小調音階：三條弦一組', BOX, 'C 自然小調的 4 個位置，每個位置用 3 條弦就彈完一個八度：5～3 弦 3 格、6～4 弦 8 格、3～1 弦 5 格、4～2 弦 10 格。'),
        ('C 小調音階：一弦三音', DIAG, 'C 自然小調的 4 個斜向位置，一條弦彈 3 個音 (根音那條弦 1 個)：6 弦 8 格、5 弦 15 格、4 弦 10 格、3 弦 5 格起音。')):
    notes, t = [], 0.0
    for sh in shapes:
        seq = sorted(sh, key=pitch)
        for s, f in seq + seq[-2::-1]:
            notes.append(n(t, .5, s, f))
            t += .5
        t += .5  # 每個位置最後休息半拍 (湊滿 2 小節)
    lick(title, 70, 8, [('Cm', 0)], sub, MIN_WHAT, notes, ['八分音符', '每個位置 2 小節'])

# ---- 6. C 小三和弦：斜向分解
TRIADS = [[(6, 8), (5, 6), (4, 5), (3, 5), (2, 4), (1, 3)],
          [(6, 15), (5, 15), (4, 13), (3, 12), (2, 13), (1, 11)]]
T = 1 / 3
notes, t = [], 0.0
for sh in TRIADS:
    seq = sorted(sh, key=pitch)
    for s, f in seq + seq[-2::-1]:
        notes.append(n(t, T, s, f))
        t += T
    t = round(t + T, 6)
notes.append(n(8, 2, 5, 15))
lick('C 小三和弦：斜向分解', 70, 3, [('Cm', 0)],
     'C 小三和弦 (C E♭ G = R ♭3 5) 從 6 弦斜著一路彈到 1 弦：第一個從 6 弦 8 格的 C 開始、第二個從 6 弦 15 格的 G 開始，每條弦一個音。',
     '一拍三個音 (三連音)，上行 6 個、下行 5 個。R 和 5 常在相鄰兩條弦的同一格，♭3 在它下一條弦低 1～2 格；記住這個斜線的形狀，就能在任何位置找到小三和弦。',
     notes, ['三連音'])

# ---- 7～12. 七和弦琶音 (每個指型 R 3 5 7 R 上行、7 5 3 下行)
ARP = {
    ('maj7', 1): [[(6, 8), (5, 7), (5, 10), (4, 9), (4, 10)], [(5, 3), (4, 2), (4, 5), (3, 4), (3, 5)],
                  [(4, 10), (3, 9), (3, 12), (2, 12), (2, 13)], [(3, 5), (2, 5), (2, 8), (1, 7), (1, 8)]],
    ('maj7', 2): [[(6, 8), (5, 7), (4, 5), (3, 4), (3, 5)], [(5, 15), (4, 14), (3, 12), (2, 12), (2, 13)],
                  [(4, 10), (3, 9), (2, 8), (1, 7), (1, 8)], [(3, 5), (2, 5), (1, 3), (1, 7), (1, 8)]],
    ('m7', 1): [[(6, 8), (6, 11), (5, 10), (4, 8), (4, 10)], [(5, 3), (5, 6), (4, 5), (3, 3), (3, 5)],
                [(4, 10), (4, 13), (3, 12), (2, 11), (2, 13)], [(3, 5), (3, 8), (2, 8), (1, 6), (1, 8)]],
    ('m7', 2): [[(6, 8), (5, 6), (4, 5), (4, 8), (3, 5)], [(5, 15), (4, 13), (3, 12), (3, 15), (2, 13)],
                [(4, 10), (3, 8), (2, 8), (2, 11), (1, 8)], [(3, 5), (2, 4), (1, 3), (1, 6), (1, 8)]],
    ('m7b5', 1): [[(6, 8), (6, 11), (5, 9), (4, 8), (4, 10)], [(5, 3), (5, 6), (4, 4), (3, 3), (3, 5)],
                  [(4, 10), (4, 13), (3, 11), (2, 11), (2, 13)], [(3, 5), (3, 8), (2, 7), (1, 6), (1, 8)]],
    ('m7b5', 2): [[(6, 8), (5, 6), (4, 4), (4, 8), (3, 5)], [(5, 15), (4, 13), (3, 11), (3, 15), (2, 13)],
                  [(4, 10), (3, 8), (2, 7), (2, 11), (1, 8)], [(3, 5), (2, 4), (1, 2), (1, 6), (1, 8)]],
}
INFO = {'maj7': ('Cmaj7', '大七和弦', 'C E G B (R 3 5 7)', '明亮、柔和，爵士和抒情常用'),
        'm7': ('Cm7', '小七和弦', 'C E♭ G B♭ (R ♭3 5 ♭7)', '小調的溫暖感，放克、R&B 常用'),
        'm7b5': ('Cm7♭5', '半減七和弦', 'C E♭ G♭ B♭ (R ♭3 ♭5 ♭7)', '小調 ii 級，常接到 V7')}
ROOTS = {1: '6 弦 8 格、5 弦 3 格、4 弦 10 格、3 弦 5 格', 2: '6 弦 8 格、5 弦 15 格、4 弦 10 格、3 弦 5 格'}
for (q, part), shapes in ARP.items():
    name, zh, tones, feel = INFO[q]
    notes, t = [], 0.0
    for sh in shapes:
        seq = sorted(sh, key=pitch)
        for s, f in seq + seq[-2:0:-1]:  # R 3 5 7 R 7 5 3 = 8 個八分音符
            notes.append(n(t, .5, s, f))
            t += .5
    s, f = sorted(shapes[0], key=pitch)[0]
    notes.append(n(t, 4, s, f))
    shape = '同一把位 (一條弦 1～2 個音)' if part == 1 else '斜向 (往高把位延伸)'
    lick(f'{name} 琶音 {part}：{shape.split(" ")[0]}', 80, 5, [(name, 0)],
         f'{name} {zh} = {tones}。4 個指型，根音分別在 {ROOTS[part]}；指型{shape}。{feel}。',
         '每個指型一小節：R → 3 → 5 → 7 → R 上行、7 → 5 → 3 下行，八分音符。先記住兩個根音 (R) 的位置，其他音都在根音附近；'
         '換指型時手要先看下一個根音。熟了以後試試跟著和弦進行 (例如 Cmaj7 → Am7 → Dm7 → G7) 只彈和弦音。',
         notes, ['八分音符', '每個指型 1 小節'])


FLATS = {1, 4, 5, 6, 9, 10, 11, 12}  # 降記號調 / C 小調


def build():
    out = []
    for i, (title, bpm, bars, chords, sub, what, notes, chips) in enumerate(LICKS, 1):
        lk = gp2lick.build_lick(song(title, bpm, bars, notes, chords), title=title, sub=sub, extra_notes=what)
        if i in FLATS:
            lk['flats'] = True  # 五線譜黑鍵寫成降記號 (E♭、B♭…)
        lk['chords'] = [[c, float(t)] for c, t in chords]
        for r in lk['rows']:
            r['chord'] = next((c for c, t in chords if abs(t - ((int(r['m']) - 1) * 4 + int(str(r['b'])[0]) - 1)) < 1e-6), None)
        lk['chips'] = [c for c in lk['chips'] if not c.startswith('音軌')] + list(chips)
        lk['notes'] = [x for x in lk['notes'] if x['h'] != '指法說明'] + [
            {'h': '指法說明', 'p': '圓圈裡的手指是程式依「一指一格、少換把位」排的建議，原圖沒有標指法；順手的話可以照自己的方式。'}]
        p = os.path.join(HERE, f'theory_{i:02d}.json')
        with open(p, 'w', encoding='utf-8') as fp:
            json.dump(lk, fp, ensure_ascii=False, indent=1)
        out.append(p)
        print(f'{i:2d} {title}  {len(notes)} 音  {lk["total"]} 拍')
    return out


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    build()

"""Guitar Pro 讀檔器：.gp3/.gp4/.gp5 (PyGuitarPro) 與 .gp (GP7/8, zip + score.gpif)。
輸出統一的中間格式 (dict)，給 gp2lick.py 使用。

song = {
  title, tempo, tracks:[{name, tuning:[1弦..6弦 MIDI], measures:[measure]}]
}
measure = {num, start(拍), len(拍), ts:(n,d), triplet:'none'|'8'|'16', marker,
           beats:[{t, dur, val(1/2/4/8/16/32), dot, tup:(enters,times), rest, chord, text,
                   notes:[note]}]}
note = {s(1=最高音弦), f, type:'normal'|'tie'|'dead', hammer, slides:[...], bend:[(pos0~1, 半音)],
        vib, pm, harm:None|'natural'|'artificial'|'pinch'|'tap'|'semi', ghost, accent, staccato,
        letRing, trem(拍)|None, grace:None|{f, dur(拍), trans:'none'|'slide'|'hammer'|'bend'}, tap}
時間單位：四分音符 = 1 拍，第一小節開頭 = 0。
"""
import os, zipfile, xml.etree.ElementTree as ET

SLIDE_NAMES = {1: 'shiftSlideTo', 2: 'legatoSlideTo', 4: 'outDownwards', 8: 'outUpwards',
               16: 'intoFromBelow', 32: 'intoFromAbove'}


def _patch_pyguitarpro():
    import guitarpro
    from guitarpro import iobase

    def _dec(b):
        for enc in ('utf-8', 'gbk', 'big5', 'shift_jis'):
            try:
                return b.decode(enc)
            except UnicodeDecodeError:
                pass
        return b.decode('latin-1')

    def _rbs(self, count):
        size = self.readU8()
        return _dec(self.data.read(count)[:size])

    def _ris(self):
        count = self.readI32()
        return _dec(self.data.read(count))

    iobase.GPFileBase.readByteSizeString = _rbs
    iobase.GPFileBase.readIntSizeString = _ris
    return guitarpro


def read_song(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in ('.gp3', '.gp4', '.gp5'):
        return _tidy(_read_pgp(path))
    if ext == '.gp':
        return _tidy(_read_gpif(path))
    if ext == '.gpx':
        raise ValueError('.gpx (Guitar Pro 6) 不支援：請用 Guitar Pro 另存成 .gp5 或 .gp')
    raise ValueError('不支援的副檔名：' + ext)


def _tidy(song):
    """時間四捨五入到 1e-6 拍，和弦內的音由 1 弦排到 6 弦。"""
    for t in song['tracks']:
        for m in t['measures']:
            m['start'] = round(m['start'], 6)
            for b in m['beats']:
                b['t'] = round(b['t'], 6)
                b['dur'] = round(b['dur'], 6)
                b['notes'].sort(key=lambda n: n['s'])
    return song


# ---------------------------------------------------------------- GP3/4/5
def _read_pgp(path):
    gp = _patch_pyguitarpro()
    s = gp.parse(path)
    tempo = s.tempo
    tracks = []
    for tr in s.tracks:
        if tr.isPercussionTrack:
            continue
        tuning = [x.value for x in tr.strings]
        measures = []
        for m in tr.measures:
            mh = m.header
            start = (mh.start - 960) / 960
            ts = (mh.timeSignature.numerator, mh.timeSignature.denominator.value)
            tf = str(mh.tripletFeel).split('.')[-1]
            mm = {'num': mh.number, 'start': start, 'len': ts[0] * 4 / ts[1], 'ts': ts,
                  'triplet': {'eighth': '8', 'sixteenth': '16'}.get(tf, 'none'),
                  'marker': mh.marker.title if mh.marker else None, 'beats': [],
                  'repeatClose': mh.repeatClose}
            for b in m.voices[0].beats:
                st = str(b.status).split('.')[-1]
                if st == 'empty':
                    continue
                d = b.duration
                beat = {'t': (b.start - 960) / 960, 'dur': d.time / 960, 'val': d.value, 'dot': d.isDotted,
                        'tup': (d.tuplet.enters, d.tuplet.times), 'rest': st == 'rest' or not b.notes,
                        'chord': (b.effect.chord.name if b.effect.chord and b.effect.chord.name else None),
                        'text': getattr(b.text, 'value', b.text) if b.text else None, 'notes': []}
                if b.effect.mixTableChange and b.effect.mixTableChange.tempo and b.start == 960:
                    tempo = b.effect.mixTableChange.tempo.value
                for n in b.notes:
                    e = n.effect
                    nt = str(n.type).split('.')[-1]
                    note = {'s': n.string, 'f': n.value, 'type': nt if nt in ('tie', 'dead') else 'normal',
                            'hammer': bool(e.hammer), 'slides': [str(x).split('.')[-1] for x in (e.slides or [])],
                            'bend': [(p.position / 12, p.value / 2) for p in e.bend.points] if e.bend else [],
                            'vib': bool(e.vibrato) or bool(b.effect.vibrato), 'pm': bool(e.palmMute),
                            'harm': None, 'ghost': bool(e.ghostNote), 'accent': bool(e.accentuatedNote or e.heavyAccentuatedNote),
                            'staccato': bool(e.staccato), 'letRing': bool(e.letRing), 'trem': None, 'grace': None,
                            'tap': False}
                    if e.harmonic:
                        note['harm'] = {'NaturalHarmonic': 'natural', 'ArtificialHarmonic': 'artificial',
                                        'PinchHarmonic': 'pinch', 'TappedHarmonic': 'tap',
                                        'SemiHarmonic': 'semi'}.get(type(e.harmonic).__name__, 'natural')
                    if e.tremoloPicking:
                        note['trem'] = 4 / e.tremoloPicking.duration.value
                    if e.grace:
                        g = e.grace
                        note['grace'] = {'f': g.fret, 'dur': 4 / g.duration if g.duration else 0.125,
                                         'trans': str(g.transition).split('.')[-1]}
                    beat['notes'].append(note)
                if beat['notes']:
                    beat['rest'] = False
                mm['beats'].append(beat)
            measures.append(mm)
        tracks.append({'name': tr.name, 'tuning': tuning, 'measures': measures})
    return {'title': s.title, 'tempo': tempo, 'tracks': tracks}


# ---------------------------------------------------------------- GP7/8 (.gp)
NOTE_VALUES = {'Whole': 1, 'Half': 2, 'Quarter': 4, 'Eighth': 8, '16th': 16, '32nd': 32, '64th': 64, '128th': 128}


def _ids(text):
    return [int(x) for x in (text or '').split()]


def _props(el):
    d = {}
    if el is None:
        return d
    for p in el.findall('Property'):
        child = list(p)
        d[p.get('name')] = child[0] if child else p
    return d


def _read_gpif(path):
    z = zipfile.ZipFile(path)
    root = ET.fromstring(z.read('Content/score.gpif'))
    title = (root.findtext('Score/Title') or '').strip()
    tempo = 120
    for a in root.findall('MasterTrack/Automations/Automation'):
        if a.findtext('Type') == 'Tempo':
            tempo = float(a.findtext('Value').split()[0])
            break
    by = lambda tag, child: {int(e.get('id')): e for e in root.findall(f'{tag}/{child}')}
    bars, voices, beats, notes, rhythms = (by('Bars', 'Bar'), by('Voices', 'Voice'), by('Beats', 'Beat'),
                                            by('Notes', 'Note'), by('Rhythms', 'Rhythm'))
    master = root.findall('MasterBars/MasterBar')
    tracks = []
    for ti, tr in enumerate(root.findall('Tracks/Track')):
        tun = None
        itype = (tr.findtext('InstrumentSet/Type') or '').lower()
        if 'drum' in itype or 'perc' in itype or itype == 'voice':
            continue
        for p in tr.iter('Property'):
            if p.get('name') == 'Tuning':
                tun = _ids(p.findtext('Pitches'))
        if not tun:
            continue  # 不是有弦的樂器 (鼓等)
        nstr = len(tun)
        tuning = list(reversed(tun))  # gpif 由低音弦開始 → 1 弦在前
        chords = {}
        for item in tr.iter('Item'):
            if item.get('id') is not None and item.get('name'):
                chords[item.get('id')] = item.get('name')
        measures, start = [], 0.0
        for mi, mb in enumerate(master):
            n, d = (int(x) for x in mb.findtext('Time').split('/'))
            ln = n * 4 / d
            tf = mb.findtext('TripletFeel') or 'NoTripletFeel'
            rep = mb.find('Repeat')
            mm = {'num': mi + 1, 'start': start, 'len': ln, 'ts': (n, d),
                  'triplet': '8' if 'Triplet8th' in tf else '16' if 'Triplet16th' in tf else 'none',
                  'marker': mb.findtext('Section/Text'), 'beats': [],
                  'repeatClose': int(rep.get('count')) - 1 if rep is not None and rep.get('end') == 'true' else -1}
            bar_ids = _ids(mb.findtext('Bars'))
            bar = bars.get(bar_ids[ti]) if ti < len(bar_ids) else None
            vids = _ids(bar.findtext('Voices')) if bar is not None else []
            t = start
            if vids and vids[0] >= 0:
                for bid in _ids(voices[vids[0]].findtext('Beats')):
                    be = beats[bid]
                    rh = rhythms[int(be.find('Rhythm').get('ref'))]
                    val = NOTE_VALUES.get(rh.findtext('NoteValue'), 4)
                    dot = rh.find('AugmentationDot')
                    ndot = int(dot.get('count')) if dot is not None else 0
                    tup = rh.find('PrimaryTuplet')
                    tp = (int(tup.get('num')), int(tup.get('den'))) if tup is not None else (1, 1)
                    dur = 4 / val * (1.5 if ndot == 1 else 1.75 if ndot >= 2 else 1) * tp[1] / tp[0]
                    grace = be.findtext('GraceNotes')
                    bprops = _props(be.find('Properties'))
                    beat = {'t': t, 'dur': dur, 'val': val, 'dot': ndot > 0, 'tup': tp, 'rest': True,
                            'chord': chords.get(be.findtext('Chord')) if be.findtext('Chord') else None,
                            'text': be.findtext('FreeText'), 'notes': []}
                    trem = be.findtext('Tremolo')
                    for nid in _ids(be.findtext('Notes')):
                        ne = notes[nid]
                        pr = _props(ne.find('Properties'))
                        sidx = int(pr['String'].text) if 'String' in pr else 0
                        fret = int(pr['Fret'].text) if 'Fret' in pr else 0
                        tie = ne.find('Tie')
                        slides = []
                        if 'Slide' in pr:
                            fl = int(pr['Slide'].text)
                            slides = [nm for bit, nm in SLIDE_NAMES.items() if fl & bit]
                        bend = []
                        if 'Bended' in pr:
                            g = lambda k, dv=0: float(pr[k].text) if k in pr else dv
                            o, dst = g('BendOriginValue'), g('BendDestinationValue')
                            mid = g('BendMiddleValue', None) if 'BendMiddleValue' in pr else None
                            bend = [(g('BendOriginOffset', 0) / 100, o / 50)]
                            if mid is not None:
                                bend.append((g('BendMiddleOffset1', 50) / 100, mid / 50))
                                bend.append((g('BendMiddleOffset2', 50) / 100, mid / 50))
                            bend.append((g('BendDestinationOffset', 100) / 100, dst / 50))
                        harm = None
                        if 'HarmonicType' in pr:
                            ht = (pr['HarmonicType'].text or '').lower()
                            harm = 'natural' if 'natural' in ht else 'artificial' if 'artificial' in ht else \
                                   'pinch' if 'pinch' in ht else 'tap' if 'tap' in ht else 'semi' if 'semi' in ht else 'natural'
                        art = ne.findtext('Accent')
                        art = int(art) if art and art.strip().isdigit() else 0  # bit 1 斷奏、4 重音、8 強音
                        note = {'s': nstr - sidx, 'f': fret,
                                'type': 'tie' if tie is not None and tie.get('destination') == 'true' else
                                        'dead' if 'Muted' in pr else 'normal',
                                'hammer': 'HopoOrigin' in pr, 'slides': slides, 'bend': bend,
                                'vib': ne.find('Vibrato') is not None, 'pm': 'PalmMuted' in pr, 'harm': harm,
                                'ghost': ne.find('AntiAccent') is not None,
                                'accent': bool(art & 12),
                                'staccato': bool(art & 1), 'letRing': ne.find('LetRing') is not None,
                                # <Tremolo>1/2</Tremolo> = 八分 (0.5 拍)、1/4 = 十六分、1/8 = 三十二分
                                'trem': (int(trem.split('/')[0]) / int(trem.split('/')[1])) if trem else None,
                                'grace': None,
                                'tap': 'Tapped' in pr}
                        beat['notes'].append(note)
                    if beat['notes']:
                        beat['rest'] = False
                    if grace:  # GP7 的倚音是獨立的 beat：併到下一個 beat 的音上
                        beat['isGrace'] = True
                    else:
                        t += dur
                    mm['beats'].append(beat)
            # 把 grace beat 轉成下一個音的 grace 屬性
            out, pend = [], None
            for b in mm['beats']:
                if b.get('isGrace'):
                    pend = b
                    continue
                if pend and b['notes']:
                    for gn in pend['notes']:
                        for n2 in b['notes']:
                            if n2['s'] == gn['s']:
                                n2['grace'] = {'f': gn['f'], 'dur': 0.125,
                                               'trans': 'slide' if gn['slides'] else 'hammer' if gn['hammer'] else 'none'}
                pend = None
                out.append(b)
            mm['beats'] = out
            measures.append(mm)
            start += ln
        tracks.append({'name': (tr.findtext('Name') or '').strip(), 'tuning': tuning, 'measures': measures})
    return {'title': title, 'tempo': tempo, 'tracks': tracks}


if __name__ == '__main__':
    import sys, json
    sys.stdout.reconfigure(encoding="utf-8")
    s = read_song(sys.argv[1])
    print(s['title'], s['tempo'])
    for i, t in enumerate(s['tracks']):
        nn = sum(len(b['notes']) for m in t['measures'] for b in m['beats'])
        print(i, t['name'], t['tuning'], len(t['measures']), 'bars', nn, 'notes')

"""Read-only audit of band.py parts. Usage: python -B audit.py <feel> [keys csv]"""
import sys, json, os, collections, time
MAKE = r'C:\Halo\products\moodalboard\sound\make'
sys.path.insert(0, MAKE)
import band

feel = sys.argv[1]
keys = [int(k) for k in sys.argv[2].split(',')] if len(sys.argv) > 2 else [0, 4, 9]
data = json.load(open(os.path.join(MAKE, '..', 'charts', feel + '.json'), encoding='utf-8'))
F = band.FEELS[feel]
fams = F.get('families') or [{}]
DRUMS = ('drums', 'drums80', 'tamb', 'congas')
BASS = ('bass', 'ebass', 'ubass')
KS = (band.HORN_STACCATO, band.HORN_SUSTAIN)
agg = collections.defaultdict(lambda: [0, 0.0, None])     # key -> [count, worst, example]


def note(kind, fam, part, worst, ex):
    a = agg[(kind, fam, part)]
    a[0] += 1
    if a[2] is None or worst > a[1]:
        a[1], a[2] = worst, ex


lineup = collections.defaultdict(set)
t0 = time.time()
for mode in data['modes']:
    for chart in mode['charts']:
        ch = band.parse(chart['bars'])
        nb = len(ch)
        for key in keys:
            for fi in range(len(fams)):
                tempo, beats, parts = band.build(feel, chart['bars'], key, passes=2, mode_semis=mode['semis'], variant=fi)
                fam = band.family(feel, fi)
                tag = '%s/%s key%d' % (mode['id'], chart['name'], key)
                for name, notes in parts.items():
                    if notes:
                        lineup[fi].add(name)
                    if not notes:
                        continue
                    # B: lengths, starts
                    for s, l, n, v in notes:
                        if l <= 0:
                            note('ZEROLEN', fi, name, 0, '%s beat %.3f' % (tag, s))
                        if s < 0:
                            note('NEGSTART', fi, name, -s, '%s beat %.3f' % (tag, s))
                    # A: same-pitch overlap (second pass region so the loop join is included)
                    by = collections.defaultdict(list)
                    for s, l, n, v in notes:
                        by[n].append((s, l))
                    for n, lst in by.items():
                        if name == 'horns' and n in KS:
                            continue
                        lst.sort()
                        for (s1, l1), (s2, l2) in zip(lst, lst[1:]):
                            ov = s1 + l1 - s2
                            if s2 - s1 < 1e-9 and name in DRUMS:
                                note('DRUM-DOUBLE', fi, name, 0, '%s beat %.3f note %d' % (tag, s2 % beats, n))
                            elif ov > 1e-6 and name not in DRUMS:
                                note('OVERLAP', fi, name, ov, '%s note %d: %.3f+%.3f then %.3f (bar %d)' % (tag, n, s1 % beats, l1, s2 % beats, int((s1 % beats) // 4)))
                    if name in BASS:
                        seq = sorted(notes)
                        for (s1, l1, n1, v1), (s2, l2, n2, v2) in zip(seq, seq[1:]):
                            if abs(n2 - n1) > 12:
                                note('LEAP', fi, name, abs(n2 - n1), '%s %d->%d at beat %.2f->%.2f' % (tag, n1, n2, s1 % beats, s2 % beats))
                        for s, l, n, v in notes:
                            if not 28 <= n <= 55:
                                note('RANGE', fi, name, n, '%s note %d beat %.2f' % (tag, n, s))
                    if name == 'horns':
                        real = [x for x in notes if x[2] not in KS]
                        if not real:
                            note('KS-ONLY', fi, name, 0, tag)
                        seq = sorted(notes)
                        cur, cur_t = None, None
                        for s, l, n, v in seq:
                            if n in KS:
                                cur, cur_t = n, s
                                continue
                            # keyswitches at the same instant sort before (12/18 < real notes) so check the gap
                            if cur is None:
                                note('KS-NONE-BEFORE', fi, name, 0, '%s beat %.3f' % (tag, s))
                                continue
                            gap = s - cur_t
                            if gap < 0.03:
                                note('KS-TOO-CLOSE', fi, name, 0.03 - gap, '%s beat %.3f gap %.3f' % (tag, s % beats, gap))
                            if l >= 0.6 and cur == band.HORN_STACCATO:
                                note('KS-STACC-OVER-HELD', fi, name, l, '%s beat %.3f len %.2f' % (tag, s % beats, l))
                            if l <= 0.35 and cur == band.HORN_SUSTAIN:
                                note('KS-SUST-OVER-SHORT', fi, name, l, '%s beat %.3f len %.2f' % (tag, s % beats, l))
                        # a keyswitch later than a note that starts at the same time
                        for s, l, n, v in seq:
                            if n in KS:
                                for s2, l2, n2, v2 in seq:
                                    if n2 not in KS and 0 <= s - s2 < 0.03:
                                        note('KS-AFTER-NOTE', fi, name, s - s2, '%s ks %.3f note %.3f' % (tag, s, s2))
                    # E: grid
                    amount, unit = fam['swing']
                    if name not in ():
                        for s, l, n, v in notes[:len(notes) // 2]:
                            if name == 'horns' and n in KS:
                                continue
                            fr = s % 1.0
                            d3 = min(abs(fr - x) for x in (0, 1 / 3, 2 / 3, 1))
                            d2 = min(abs(fr - x) for x in (0, .5, 1))
                            d4 = min(abs(fr - x) for x in (0, .25, .5, .75, 1))
                            trip = (feel, fi) in (('soul', 5), ('country', 5), ('blues', 2))
                            shuf = unit == 1.0 and amount > 0.6
                            if trip and d3 > 0.05:
                                note('OFF-TRIPLET-GRID', fi, name, d3, '%s beat %.3f note %d' % (tag, s, n))
                            if shuf and d3 > 0.09 and not trip:
                                note('OFF-SHUFFLE-GRID', fi, name, d3, '%s beat %.3f note %d' % (tag, s, n))
                    # F: held note running past a chord change
                    if name not in DRUMS and name not in BASS:
                        sl = band.slots(ch)
                        for s, l, n, v in notes[:len(notes) // 2]:
                            if name == 'horns' and n in KS:
                                continue
                            i = int((s + 0.06) // 2) % len(sl)
                            end = s + l
                            j = int((s + 0.06) // 2) + 1
                            while j * 2.0 < end - 0.35:
                                a_, b_ = sl[i], sl[j % len(sl)]
                                if (a_[2], a_[3]) != (b_[2], b_[3]):
                                    tones = {(key + b_[2] + x) % 12 for x in band.COMP[b_[3]]} | {(key + b_[2]) % 12, (key + b_[2] + band.chord_tones(b_[3])[1]) % 12}
                                    kind = 'SMEAR-common-tone' if n % 12 in tones else 'SMEAR-CLASH'
                                    note(kind, fi, name, end - j * 2.0, '%s note %d beat %.2f len %.2f; chord changes at %.1f' % (tag, n, s, l, (j * 2.0) % beats))
                                    break
                                j += 1
                # H: raw wrap check
                song = band.Song(key, mode['semis'], fi)
                song.fam = fam['index']
                for name, fn in F['parts'].items():
                    raw = band.swing(fn(ch, song).notes, *fam['swing'])
                    for s, l, n, v in raw:
                        if s >= beats:
                            note('WRAPPED', fi, name, s - beats, '%s beat %.3f note %d' % (tag, s, n))

print('feel', feel, 'keys', keys, 'time %.1fs' % (time.time() - t0))
print('line-ups (parts that ever play):')
for fi in range(len(fams)):
    print('  fam %d %-18s tempo %s swing %s : %s' % (fi, fams[fi].get('name', ''), band.family(feel, fi)['tempo'], tuple(round(x, 3) for x in band.family(feel, fi)['swing']), ' '.join(n for n in F['parts'] if n in lineup[fi])))
for (kind, fi, part), (cnt, worst, ex) in sorted(agg.items()):
    print('%-20s fam %d %-8s x%-6d worst %.3f  e.g. %s' % (kind, fi, part, cnt, worst, ex))

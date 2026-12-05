"""Every pitched note the band plays must be a note of the mode, or a note of a chord the chart itself puts outside the mode.
Also: nothing below the instruments' reach, no empty parts.   python check_parts.py"""
import json
import os
import sys

import zlib

import band

HERE = os.path.dirname(os.path.abspath(__file__))
bad = 0
total = 0
for feel in band.FEELS:
    path = os.path.join(HERE, '..', 'charts', feel + '.json')
    if not os.path.isfile(path):
        print('no charts exported for', feel, '(run: node charts.js %s)' % feel)
        continue
    data = json.load(open(path, encoding='utf-8'))
    for mode in data['modes']:
        for chart in mode['charts']:
            for key, variant in [(k, v) for k in range(12) for v in range(len(band.FEELS[feel].get('families') or [0]))]:   # every family, every key
                tempo, beats, parts = band.build(feel, chart['bars'], key, passes=1, mode_semis=mode['semis'], variant=variant)
                allowed = {(key + s) % 12 for s in mode['semis']}
                for row in band.parse(chart['bars']):                 # a chord the chart itself takes outside the mode brings its own notes
                    for r, q, pedal in row:
                        allowed |= {(key + r + i) % 12 for i in band.COMP[q]} | {(key + r) % 12, (key + r + band.chord_tones(q)[1]) % 12, (key + r + band.chord_tones(q)[2]) % 12}
                for name, notes in parts.items():
                    total += len(notes)
                    if not notes and name not in band.FEELS[feel].get('sits_out', ()):
                        bad += 1
                        print('EMPTY', feel, mode['id'], chart['name'], name)
                    if name in ('drums', 'drums80', 'tamb', 'congas', 'perc'):       # unpitched: their keys choose a sound, not a note
                        continue
                    for s, l, n, v in notes:
                        if name == 'horns' and n in (band.HORN_STACCATO, band.HORN_SUSTAIN):
                            continue
                        if n % 12 not in allowed:
                            bad += 1
                            if bad < 15:
                                print('OUTSIDE', feel, mode['id'], chart['name'], 'key', key, name, 'beat %.2f note %d' % (s, n))
                        if name in ('bass', 'ebass') and not 28 <= n <= 55:
                            bad += 1
                            if bad < 15:
                                print('RANGE', feel, mode['id'], chart['name'], 'key', key, 'bass note', n)
                        if s < 0 or s >= beats:
                            bad += 1
                            if bad < 15:
                                print('TIME', feel, mode['id'], chart['name'], name, s)
print('%d notes checked across every chart and key: %s' % (total, 'all inside the mode and in range' if not bad else '%d PROBLEMS' % bad))
sys.exit(1 if bad else 0)

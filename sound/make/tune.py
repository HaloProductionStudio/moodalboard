"""Balance a band by measurement before a long batch.

  python tune.py rock            plays one A Dorian chart through the band, keeps each instrument (in ../.work, this PC only)
  python tune.py rock mix        no Kontakt: mixes those again with the levels now in render.py and prints the result

Prints how the finished mix's energy is spread: sub (35-150 Hz), low-mid (150-400), mid (400-3000), high (5 kHz up).
The Funk mix Ryan approved by ear reads about: sub 0.33, low-mid 0.50, mid 0.18.
"""
import json
import os
import sys
import zlib

import numpy as np
from scipy import signal

import band
import render

SR = render.SR
WORK = os.path.join(render.HERE, '..', '.work')


def shares(mix):
    m = mix.mean(axis=0)
    out = []
    for lo, hi in ((35, 150), (150, 400), (400, 3000), (5000, 16000)):
        sos = signal.butter(4, [lo, hi], btype='band', fs=SR, output='sos')
        out.append(float((signal.sosfilt(sos, m) ** 2).mean() / (m ** 2).mean()))
    return out


def main(feel, mix_only):
    data = json.load(open(os.path.join(render.CHARTS, feel + '.json'), encoding='utf-8'))
    mode = next(m for m in data['modes'] if m['id'] == 'dorian')
    os.makedirs(WORK, exist_ok=True)
    for chart in mode['charts'][:3]:
        tag = os.path.join(WORK, 'tune_%s_%s_' % (feel, render.slug(chart['name'])))
        tempo, beats, parts = band.build(feel, chart['bars'], 9, passes=2, mode_semis=mode['semis'], variant=zlib.crc32(chart['name'].encode()))
        one = int(round(beats * 60.0 / tempo * SR))
        n = 2 * one + SR
        stems = {}
        if mix_only:
            for name in render.BANDS[feel]:
                stems[name] = np.load(tag + name + '.npy').astype(np.float64)
        else:
            if 'players' not in globals():
                globals()['players'] = render.open_band(feel)
            for name, plugin in players.items():
                up = render.SHIFT.get(render.BANDS[feel][name][0], 0)
                msgs = [(bytes([0xB0, 123, 0]), 0.0)] + [(bytes([st, note + up, v]), t) for (t, st, note, v) in band.to_events(parts[name], tempo) if t < n / SR]
                a = np.asarray(plugin(msgs, duration=n / SR, sample_rate=SR, num_channels=2, buffer_size=render.BUF, reset=False), dtype=np.float64)[:, :n]
                stems[name] = a
                np.save(tag + name + '.npy', a.astype(np.float32))
        mix = render.mixdown(stems, feel)[:, one:2 * one]
        sh = shares(mix)
        print('%-22s level %.3f | sub %.2f low-mid %.2f mid %.2f high %.3f | %s' % (chart['name'], render.rms(mix), sh[0], sh[1], sh[2], sh[3],
              '  '.join('%s %.2f' % (k, v[1]) for k, v in render.BANDS[feel].items())), flush=True)


if __name__ == '__main__':
    main(sys.argv[1], 'mix' in sys.argv[2:])

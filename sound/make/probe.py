"""What does a saved Kontakt setup actually do?   python probe.py <patch> [low high step]

Plays one key at a time and prints, for each key that sounds: peak, how long it rings (to -20 dB), where its energy
sits (Hz) and its pitch. Use it before writing a part for a new instrument: which keys are mapped, which octave it
sounds in, whether notes sustain or die away, where a drum or a keyswitch lives."""
import sys

import numpy as np

import kload

SR = 48000
name = sys.argv[1]
lo, hi, step = (int(x) for x in sys.argv[2:5]) if len(sys.argv) >= 5 else (24, 96, 3)
plugin = kload.open_patch(name, SR, 512)
gap = 1.2
keys = list(range(lo, hi + 1, step))
msgs = []
for i, k in enumerate(keys):
    msgs += [(bytes([0x90, k, 96]), 0.2 + i * gap), (bytes([0x80, k, 0]), 0.2 + i * gap + 0.8)]
a = np.asarray(plugin(msgs, duration=0.5 + len(keys) * gap, sample_rate=SR, num_channels=2, buffer_size=512, reset=False), dtype=np.float64).mean(axis=0)
if np.abs(a).max() < 1e-4:
    kload.pump(10)
    a = np.asarray(plugin(msgs, duration=0.5 + len(keys) * gap, sample_rate=SR, num_channels=2, buffer_size=512, reset=False), dtype=np.float64).mean(axis=0)
print('%s: overall peak %.4f' % (name, np.abs(a).max()))
for i, k in enumerate(keys):
    seg = a[int((0.2 + i * gap) * SR):int((0.2 + (i + 1) * gap) * SR)]
    pk = float(np.abs(seg).max())
    if pk < 1e-4:
        continue
    env = np.abs(seg)
    win = 480
    e = np.array([env[j:j + win].max() for j in range(0, len(env) - win, win)])
    ring = next((j for j in range(int(e.argmax()), len(e)) if e[j] < e.max() * 0.1), len(e)) * win / SR
    sp = np.abs(np.fft.rfft(seg[:SR // 2] * np.hanning(SR // 2)))
    fr = np.fft.rfftfreq(SR // 2, 1 / SR)
    cen = float((sp * fr).sum() / sp.sum())
    f0 = float(fr[sp.argmax()])
    print('  key %3d  peak %.3f  rings %.2fs  centre %5.0f Hz  strongest %6.1f Hz  (key pitch would be %6.1f)' % (k, pk, ring, cen, f0, 440 * 2 ** ((k - 69) / 12)))

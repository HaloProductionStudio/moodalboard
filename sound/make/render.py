"""Bounce a MoodalBoard backing track: band.py writes the parts, Kontakt plays them, this mixes them into one loop.

  python render.py funk "1:m7 | 4:9 | 1:m7 | 4:9" A two-chord

Nothing opens on screen and no audio device is touched: Kontakt runs inside this script (see kload.py).
Only the finished mix is written. Under the Native Instruments licence a mix of drums, bass and keys is a music production
and may be shipped; single instruments on their own and raw samples may not, so no stems are kept.

The chart is played twice and the second time through is what is kept, so every note that rings over the bar line
at the end is already ringing at the start: the file loops with no seam.
"""
import os
import subprocess
import sys
import wave

import numpy as np

import band
import kload

SR = 48000
BUF = 512
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'tracks')
KEYS = {'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8, 'Ab': 8, 'A': 9, 'A#': 10, 'Bb': 10, 'B': 11}

# which saved Kontakt setup plays each part, how loud it sits against the drums (by average level, not peak),
# and where it sits left to right (-1 to 1)
BANDS = {
    'funk': {'drums': ('funk_drums', 1.00, 0.0), 'bass': ('funk_bass', 0.85, 0.0), 'clav': ('funk_clav', 0.55, -0.30),
             'horns': ('funk_horns', 0.60, 0.12), 'rhodes': ('funk_rhodes', 0.32, 0.18), 'organ': ('funk_organ', 0.26, 0.38)},
}
# Some instruments are played from written pitch, not sounding pitch. The Scarbee bass sounds an octave below the key pressed
# (as bass guitar music is written) and is silent below its low C: found 2026-12-04 when every low A came out as nothing.
SHIFT = {'funk_bass': 12}
WORK = os.path.join(HERE, '..', '.work')       # single instruments, kept on this PC only so a mix can be redone without waiting for Kontakt; never shipped
LOUD = 0.16                                    # average level of the finished mix (about -16 dB), before the peaks are rounded off


def rms(a):
    return float(np.sqrt((a ** 2).mean()))


def playing_level(a):
    """Average level counted only over the moments the part is sounding, so horns that rest for two bars are balanced
    by how loud their hits are, not by how seldom they play."""
    env = np.abs(a).max(axis=0)
    on = env > env.max() * 0.03
    return float(np.sqrt((a[:, on] ** 2).mean())) if on.any() else 0.0


def mixdown(stems, feel):
    """stems = {part: (2, n) array}. Balance by average level, sum, bring up to a sensible loudness and round the peaks off."""
    ref = playing_level(stems['drums'])
    n = max(a.shape[1] for a in stems.values())
    mix = np.zeros((2, n))
    for name, a in stems.items():
        _, level, pan = BANDS[feel][name]
        g = level * ref / max(playing_level(a), 1e-9)
        left, right = min(1.0, 1.0 - pan), min(1.0, 1.0 + pan)
        mix[0, :a.shape[1]] += a[0] * g * left
        mix[1, :a.shape[1]] += a[1] * g * right
    mix *= LOUD / max(rms(mix), 1e-9)
    mix = np.tanh(mix * 1.4) / np.tanh(1.4)    # a soft ceiling: the loudest kick-and-bass hits are rounded, not chopped
    return mix * min(1.0, 0.89 / float(np.abs(mix).max()))


def bounce(feel, key, charts, remix=False):
    """charts = [(bars, slug)]. Each instrument's Kontakt is started once and plays every chart in turn.
    remix=True reuses the single instruments from the last bounce (same parts, new balance) instead of starting Kontakt."""
    key_pc = KEYS[key]
    jobs = []
    for bars, slug in charts:
        tempo, beats, parts = band.build(feel, bars, key_pc, passes=2)
        one = int(round(beats * 60.0 / tempo * SR))            # samples in one time through the chart
        jobs.append({'bars': bars, 'slug': slug, 'tempo': tempo, 'parts': parts, 'one': one, 'n': 2 * one + SR, 'stems': {}, 'peaks': {}})
    os.makedirs(WORK, exist_ok=True)
    stem_path = lambda j, name: os.path.join(WORK, '%s_%s_%s_%s.npy' % (feel, key.replace('#', 's'), j['slug'], name))
    for name, (patch, gain, pan) in BANDS[feel].items():
        if remix and all(os.path.isfile(stem_path(j, name)) for j in jobs):
            for j in jobs:
                j['stems'][name] = np.load(stem_path(j, name))
                j['peaks'][name] = float(np.abs(j['stems'][name]).max())
            continue
        plugin = kload.open_patch(patch, SR, BUF)
        for j in jobs:
            n = j['n']
            up = SHIFT.get(patch, 0)
            msgs = [(bytes([st, note + up, v]), t) for (t, st, note, v) in band.to_events(j['parts'][name], j['tempo']) if t < n / SR]
            a = np.asarray(plugin(msgs, duration=n / SR, sample_rate=SR, num_channels=2, buffer_size=BUF, reset=False), dtype=np.float64)[:, :n]
            peak = float(np.abs(a).max())
            j['peaks'][name] = peak
            if peak < 1e-4:
                raise SystemExit('%s (%s) rendered silence: is its instrument loaded? Run kload.py again.' % (name, patch))
            # every written note must be heard: an instrument is silent outside its range, and nothing else reports it
            mute = 0
            env = np.abs(a).max(axis=0)
            for (beat, length, note, vel) in j['parts'][name]:
                i = int(beat * 60.0 / j['tempo'] * SR)
                if note + up >= 24 and i + 2400 < n and env[i:i + int(0.1 * SR)].max() < 1e-4 and env[max(0, i - 2400):i].max() < 1e-4:
                    mute += 1
            if mute:
                print('WARNING: %s played %d notes that made no sound in %s (outside what the instrument can play?)' % (name, mute, j['slug']), flush=True)
            j['stems'][name] = a
            np.save(stem_path(j, name), a.astype(np.float32))
            kload.pump(1.5)                                    # let the last notes die before the next chart
        del plugin
    os.makedirs(OUT, exist_ok=True)
    made = []
    for j in jobs:
        one, mix = j['one'], mixdown(j['stems'], feel)
        loop = mix[:, one:2 * one]                             # the second time through
        first = mix[:, :one]
        name = '%s_%s_%s' % (feel, key.replace('#', 's'), j['slug'])
        base = os.path.join(OUT, name)
        pcm = (np.clip(loop.T, -1, 1) * 32767).astype('<i2')
        with wave.open(base + '.wav', 'wb') as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(pcm.tobytes())
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', base + '.wav', '-c:a', 'libvorbis', '-q:a', '5', base + '.ogg'], check=True)
        # how well does it loop? the join (end of the file into its start) should be no rougher than the music around it
        seam = float(np.abs(loop[:, 0] - loop[:, -1]).max())
        typical = float(np.percentile(np.abs(np.diff(loop, axis=1)), 99.9))
        same = float(np.corrcoef(first[0, SR // 2:], loop[0, SR // 2:])[0, 1])
        print('bounced %-32s %.2f s  %d bpm  level %.3f  peak %.2f' % (name, one / SR, j['tempo'], rms(loop), float(np.abs(loop).max())), flush=True)
        print('   loop join step %.4f (largest ordinary step %.4f)   first pass vs second pass match %.3f' % (seam, typical, same), flush=True)
        made.append({'file': name + '.ogg', 'bars': j['bars'], 'bpm': j['tempo'], 'seconds': round(one / SR, 3)})
    return made


if __name__ == '__main__':
    if len(sys.argv) < 5:
        raise SystemExit(__doc__)
    bounce(sys.argv[1], sys.argv[3], [(sys.argv[2], sys.argv[4])])

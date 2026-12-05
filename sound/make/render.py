"""Bounce MoodalBoard backing tracks: band.py writes the parts, Kontakt plays them, this mixes each chart into one loop.

  node charts.js funk                 write out every chart the app has for the feel   (once, and after the app's charts change)
  python render.py funk               every mood, every chart, all 12 keys             (hundreds of loops; safe to stop and run again)
  python render.py funk --modes dorian --keys 9      just A Dorian
  python render.py funk --redo        bounce again even where a file exists (after a part or the mix has changed)
  python render.py --index            only rebuild the list the app reads

Nothing opens on screen and no audio device is touched: Kontakt runs inside this script (see kload.py).
Every instrument of the band is started once and stays up for the whole run; starting them is the slow part.
Only the finished mix is written. Under the Native Instruments licence a mix of a whole band is a music production
and may be shipped; single instruments on their own and raw samples may not, so no stems are kept.

The chart is played twice and the second time through is what is kept, so every note that rings over the bar line
at the end is already ringing at the start: the file loops with no seam.
"""
import json
import os
import re
import subprocess
import sys
import time
import zlib

import numpy as np
from scipy import signal

from pedalboard import Reverb

import band
import kload

SR = 48000
BUF = 512
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'tracks')
CHARTS = os.path.join(HERE, '..', 'charts')

# which saved Kontakt setup plays each part, how loud it sits against the drums (by level while playing, not peak),
# and where it sits left to right (-1 to 1)
BANDS = {
    'funk': {'drums': ('funk_drums', 1.00, 0.0), 'bass': ('funk_bass', 0.85, 0.0), 'clav': ('funk_clav', 0.55, -0.30),
             'horns': ('funk_horns', 0.60, 0.12), 'rhodes': ('funk_rhodes', 0.32, 0.18), 'organ': ('funk_organ', 0.26, 0.38), 'congas': ('congas', 0.36, -0.40)},
    'jazz': {'drums': ('jazz_drums', 1.00, 0.0), 'bass': ('jazz_bass', 0.62, 0.0), 'ebass': ('funk_bass', 0.80, 0.0), 'piano': ('jazz_piano', 0.80, -0.12),
             'rhodes': ('funk_rhodes', 0.55, -0.12)},
    'rock': {'drums': ('rock_drums', 1.00, 0.0), 'drums80': ('rock80_drums', 1.00, 0.0), 'bass': ('funk_bass', 0.72, 0.0),
             'gtr': ('g_rhythmrock', 0.70, -0.60), 'gtr2': ('g_rock', 0.62, 0.60)},
    'metal': {'drums': ('metal_drums', 1.00, 0.0), 'bass': ('rock_bass', 0.70, 0.0), 'gtr': ('g_rhythmrock', 0.72, -0.70), 'gtr2': ('g_rock', 0.72, 0.70)},
    'soul': {'drums': ('soul_drums', 1.00, 0.0), 'tamb': ('tamb', 0.34, 0.20), 'congas': ('congas', 0.40, -0.35), 'bass': ('funk_bass', 0.90, 0.0),
             'piano': ('rock_piano', 0.46, -0.20), 'wurli': ('soul_wurli', 0.55, -0.25), 'rhodes': ('funk_rhodes', 0.30, 0.25), 'organ': ('soul_organ', 0.28, 0.35),
             'vibes': ('vibes', 0.30, 0.30), 'guitar': ('g_funk', 0.36, 0.40), 'strings': ('soul_strings', 0.34, 0.15), 'horns': ('funk_horns', 0.50, -0.10)},
    'jamband': {'drums': ('jam_drums', 1.00, 0.0), 'bass': ('funk_bass', 0.85, 0.0), 'organ': ('jam_organ', 0.36, 0.30), 'piano': ('jam_piano', 0.48, -0.28)},
    'blues': {'drums': ('blues_drums', 1.00, 0.0), 'bass': ('jazz_bass', 0.55, 0.0), 'piano': ('rock_piano', 0.62, -0.25), 'organ': ('soul_organ', 0.28, 0.30),
              'horns': ('funk_horns', 0.34, 0.12)},
    'jamaica': {'drums': ('funk_drums', 1.00, 0.0), 'bass': ('funk_bass', 0.80, 0.0), 'ubass': ('jazz_bass', 0.36, 0.0), 'organ': ('jam_organ', 0.44, 0.30),
                'piano': ('rock_piano', 0.72, -0.25), 'horns': ('funk_horns', 0.42, 0.10)},
    'country': {'drums': ('blues_drums', 1.00, 0.0), 'bass': ('jazz_bass', 0.46, 0.0), 'ebass': ('rock_bass', 0.52, 0.0), 'guitar': ('ct_guitar', 0.62, -0.30),
                'piano': ('rock_piano', 0.52, 0.28), 'pad': ('soul_strings', 0.20, 0.15), 'organ': ('soul_organ', 0.24, 0.30)},
}
# Some instruments are played from written pitch, not sounding pitch. The Scarbee bass sounds an octave below the key pressed
# (as bass guitar music is written) and is silent below its low C: found 2026-12-04 when every low A came out as nothing.
SHIFT = {'funk_bass': 12, 'jazz_bass': 12, 'rock_bass': 12}     # the factory Jazz Upright is written an octave up as well (measured: key 45 sounds 55 Hz)
# Tone for each instrument of each feel, applied before the balance. The moves and their numbers come from published mixing
# practice (sources in ../RESEARCH-mixing.md): high-pass everything that is not kick or bass at 80 Hz; high-pass the kit at
# 30-45 Hz for rock and 60-80 Hz for metal; cut a kick's boxiness somewhere in 200-450 Hz and lift its click at 3-4 kHz
# (and 7-8 kHz under fast double kick); let kick and bass own different parts of the bottom; give a bass a band-limited
# layer of grit (300 Hz - 3 kHz) so it can be heard on small speakers. Sampled kits come with a kick built to impress on
# its own, which is why the kit's bottom is trimmed ('lows': how much of everything under 150 Hz is kept).
# Feels with no entry (funk, jazz, soul) were balanced before this existed and are left as they were.
TONE = {
    ('rock', 'drums'): [('hp', 40), ('lows', 0.45), ('peak', 220, -3, 1.2), ('peak', 3500, 3, 0.8), ('peak', 8000, 2.5, 0.7)],
    ('rock', 'drums80'): [('hp', 40), ('lows', 0.45), ('peak', 220, -3, 1.2), ('peak', 3500, 3, 0.8), ('peak', 8000, 2.5, 0.7)],
    ('rock', 'bass'): [('hp', 35), ('lows', 0.8), ('peak', 120, 2, 0.8), ('lp', 4000)],      # warm: round bottom, no clank
    ('rock', 'gtr'): [('hp', 85), ('lp', 8000)],
    ('rock', 'gtr2'): [('hp', 85), ('lp', 8000)],
    ('metal', 'gtr'): [('hp', 90), ('peak', 240, -2, 1.0), ('peak', 750, -3, 0.8), ('peak', 6000, 3, 0.8), ('lp', 10000)],
    ('metal', 'gtr2'): [('hp', 90), ('peak', 240, -2, 1.0), ('peak', 750, -3, 0.8), ('peak', 6000, 3, 0.8), ('lp', 10000)],
    ('metal', 'drums'): [('hp', 75), ('lows', 0.28), ('peak', 340, -5, 1.0), ('peak', 3600, 4, 0.8), ('peak', 7200, 3, 0.8)],
    ('metal', 'bass'): [('hp', 60), ('lows', 0.7), ('lp', 7500), ('peak', 300, -3, 1.0), ('peak', 2500, 3, 0.8), ('grit', 0.45)],
    # Jazz (Ryan, 2026-12-05: "some real loud bass on this jazz track"). Measured: the low end was coming from the kit's
    # bass drum as much as from the upright, so both are trimmed under 150 Hz and the upright gets some definition instead.
    ('jazz', 'drums'): [('hp', 40), ('lows', 0.45)],
    ('jazz', 'bass'): [('hp', 45), ('lows', 0.5), ('peak', 900, 2, 0.8)],
    ('blues', 'drums'): [('hp', 40), ('lows', 0.7), ('peak', 3500, 2, 0.8)],
    ('blues', 'bass'): [('hp', 40)],
    ('blues', 'piano'): [('hp', 80)],
    ('blues', 'organ'): [('hp', 80)],
    ('jamband', 'drums'): [('hp', 40), ('lows', 0.6), ('peak', 3500, 2, 0.8)],
    ('jamband', 'organ'): [('hp', 80)],
    ('jamband', 'piano'): [('hp', 80)],
    ('soul', 'guitar'): [('hp', 150)],
    ('soul', 'vibes'): [('hp', 200)],
    ('soul', 'tamb'): [('hp', 400)],
    ('soul', 'congas'): [('hp', 100)],
    ('soul', 'piano'): [('hp', 100)],
    ('jamaica', 'drums'): [('hp', 40), ('lows', 0.8), ('peak', 3500, 2, 0.8), ('peak', 8000, 4, 0.7)],
    ('jamaica', 'bass'): [('hp', 35), ('lp', 700)],                    # thick, the highs rolled right off
    ('jamaica', 'ubass'): [('hp', 40)],
    ('jamaica', 'organ'): [('hp', 100)],
    ('jamaica', 'piano'): [('hp', 150)],
    ('country', 'drums'): [('hp', 40), ('lows', 0.6), ('peak', 3500, 2, 0.8), ('peak', 8000, 3, 0.7)],
    ('country', 'bass'): [('hp', 40)],
    ('country', 'ebass'): [('hp', 40), ('lows', 0.8)],
    ('country', 'guitar'): [('hp', 90), ('peak', 6000, 3, 0.7)],
    ('country', 'piano'): [('hp', 100)],
    ('country', 'pad'): [('hp', 150)],
    ('country', 'organ'): [('hp', 100)],
}
MASTER_HP = {'metal': 45, 'rock': 30, 'blues': 30, 'jamband': 30, 'country': 30, 'jamaica': 30, 'soul': 30}     # the whole mix is filtered under this (Hz)
# Feels whose families are dealt out in turn down each mood's list of charts (so every mood gets the full variety), rather than
# picked from the chart's name. Feels bounced before this existed keep the old way so their files still match.
SPREAD = {'rock', 'metal', 'blues', 'country', 'jamaica', 'jazz', 'soul', 'funk'}
# The room each family is mixed in, where the research names one (../RESEARCH-soul.md, -country-roots.md, -rock-metal.md).
#   verb: (size of the space 0-1, how much of it is heard); dry: the parts kept out of it (a bass is never sent to an echo chamber);
#   presence: a lift at 5 kHz in dB (Motown mixed bright for radio); lp: roll the top off above this (Stax and Hi are dark);
#   width: 1 = as panned, 0 = mono (the 1960s rooms were mixed in mono); gain: per-part level changes for this family only.
FAMILY_MIX = {
    ('soul', 0): {'verb': (0.45, 0.28), 'dry': ('bass',), 'presence': 2.0, 'width': 0.6, 'gain': {'bass': 1.1}},
    ('soul', 1): {'verb': (0.30, 0.14), 'dry': ('bass',), 'lp': 9000, 'width': 0.5, 'gain': {'bass': 0.85, 'guitar': 1.2}},
    ('soul', 2): {'verb': (0.50, 0.24), 'dry': ('bass', 'drums'), 'gain': {'bass': 0.85, 'wurli': 1.25, 'organ': 0.75}},
    ('soul', 3): {'verb': (0.15, 0.07), 'dry': ('bass',), 'lp': 8000, 'width': 0.5, 'gain': {'drums': 1.0}},
    ('soul', 4): {'verb': (0.55, 0.24), 'dry': ('bass',)},
    ('soul', 5): {'verb': (0.50, 0.24), 'dry': ('bass', 'drums')},
    ('funk', 1): {'gain': {'organ': 2.4, 'bass': 0.8}},                                     # The Meters: sparse and dry, the organ a lead voice
    ('funk', 3): {'gain': {'horns': 1.25, 'organ': 1.8, 'bass': 0.8}},                                     # Tower of Power: the driest of all, horns forward
    ('blues', 0): {'verb': (0.30, 0.12), 'dry': ('bass',), 'width': 0.6},      # Chess: one hard room, near mono
    ('blues', 1): {'verb': (0.35, 0.12), 'dry': ('bass',)},
    ('blues', 2): {'verb': (0.45, 0.18), 'dry': ('bass',)},                    # slow blues: a short plate on most things
    ('blues', 3): {'verb': (0.30, 0.10), 'dry': ('bass',)},
    ('blues', 4): {'verb': (0.35, 0.12), 'dry': ('bass',)},
    ('blues', 5): {'verb': (0.35, 0.12), 'dry': ('bass',), 'gain': {'bass': 0.8}},
    ('blues', 6): {'verb': (0.35, 0.12), 'dry': ('bass',)},
    ('jazz', 0): {'verb': (0.30, 0.10), 'dry': ('bass',), 'gain': {'bass': 0.6}},
    ('jazz', 1): {'verb': (0.30, 0.10), 'dry': ('bass',), 'gain': {'bass': 0.5, 'piano': 1.15}},
    ('jazz', 2): {'verb': (0.30, 0.10), 'dry': ('bass',), 'gain': {'bass': 0.5}},
    ('jazz', 3): {'verb': (0.30, 0.10), 'dry': ('bass',), 'gain': {'bass': 0.45, 'piano': 1.1}},
    ('jazz', 5): {'gain': {'rhodes': 1.6, 'ebass': 0.62}},
    ('jazz', 4): {'verb': (0.45, 0.16), 'dry': ('bass',), 'gain': {'bass': 0.6}},
    ('jazz', 6): {'verb': (0.30, 0.10), 'dry': ('bass',), 'gain': {'bass': 0.9}},
    ('rock', 0): {'verb': (0.25, 0.08), 'dry': ('bass', 'gtr', 'gtr2')},
    ('rock', 1): {'verb': (0.25, 0.08), 'dry': ('bass', 'gtr', 'gtr2')},
    ('rock', 4): {'verb': (0.25, 0.08), 'dry': ('bass', 'gtr', 'gtr2')},
    ('rock', 2): {'verb': (0.55, 0.24), 'dry': ('bass', 'gtr', 'gtr2')},
    ('rock', 3): {'verb': (0.55, 0.24), 'dry': ('bass', 'gtr', 'gtr2')},
    ('rock', 5): {'verb': (0.55, 0.24), 'dry': ('bass', 'gtr', 'gtr2')},
    ('jamaica', 0): {'verb': (0.35, 0.12), 'dry': ('bass',)},
    ('jamaica', 1): {'verb': (0.35, 0.12), 'dry': ('bass',)},
    ('jamaica', 2): {'verb': (0.35, 0.12), 'dry': ('bass',)},
    ('jamaica', 3): {'verb': (0.40, 0.14), 'dry': ('bass',), 'width': 0.7},
    ('jamaica', 4): {'verb': (0.40, 0.18), 'dry': ('ubass',), 'width': 0.5},
    ('country', 0): {'verb': (0.45, 0.20), 'dry': ('bass', 'ebass')},
    ('country', 1): {'verb': (0.45, 0.22), 'dry': ('bass', 'ebass'), 'width': 0.7, 'gain': {'bass': 0.8}},
    ('country', 2): {'verb': (0.45, 0.22), 'dry': ('bass', 'ebass'), 'width': 0.7, 'gain': {'bass': 0.8}},
    ('country', 3): {'verb': (0.20, 0.08), 'dry': ('bass', 'ebass'), 'gain': {'ebass': 0.85}},
    ('country', 4): {'verb': (0.40, 0.14), 'dry': ('bass', 'ebass', 'drums'), 'gain': {'ebass': 0.7}},
    ('country', 5): {'verb': (0.55, 0.26), 'dry': ('bass', 'ebass')},
    ('country', 6): {'verb': (0.35, 0.14), 'dry': ('bass', 'ebass')},
}
LOUD = 0.16                                    # average level of the finished mix (about -16 dB), before the peaks are rounded off


LOW_BAND = signal.butter(2, 150, btype='low', fs=SR, output='sos')


def peaking(freq, gain_db, q):
    """A bell-shaped boost or cut (the standard "cookbook" filter)."""
    a_ = 10 ** (gain_db / 40.0)
    w = 2 * np.pi * freq / SR
    alpha = np.sin(w) / (2 * q)
    b = np.array([1 + alpha * a_, -2 * np.cos(w), 1 - alpha * a_])
    a = np.array([1 + alpha / a_, -2 * np.cos(w), 1 - alpha / a_])
    return np.concatenate([b / a[0], a / a[0]])[None, :]


def tone(a, chain):
    for step in chain:
        kind = step[0]
        if kind == 'hp':
            a = signal.sosfilt(signal.butter(2, step[1], btype='high', fs=SR, output='sos'), a, axis=1)
        elif kind == 'lp':
            a = signal.sosfilt(signal.butter(2, step[1], btype='low', fs=SR, output='sos'), a, axis=1)
        elif kind == 'lows':
            a = a + (step[1] - 1.0) * signal.sosfilt(LOW_BAND, a, axis=1)
        elif kind == 'peak':
            a = signal.sosfilt(peaking(step[1], step[2], step[3]), a, axis=1)
        elif kind == 'grit':                                   # a driven copy of the middle of the bass, laid under the clean one
            mid = signal.sosfilt(signal.butter(2, [300, 3000], btype='band', fs=SR, output='sos'), a, axis=1)
            top = float(np.abs(mid).max()) or 1.0
            a = a + step[1] * np.tanh(mid / top * 6.0) * top
    return a


def rms(a):
    return float(np.sqrt((a ** 2).mean()))


def playing_level(a):
    """Average level counted only over the moments the part is sounding, so horns that rest for two bars are balanced
    by how loud their hits are, not by how seldom they play."""
    env = np.abs(a).max(axis=0)
    on = env > env.max() * 0.03
    return float(np.sqrt((a[:, on] ** 2).mean())) if on.any() else 0.0


def mixdown(stems, feel, fam=0):
    """stems = {part: (2, n) array}. Balance by level, sum, put the band in its room, bring it up to a sensible loudness
    and round the peaks off."""
    n = max(a.shape[1] for a in stems.values())
    mix = np.zeros((2, n))
    room = FAMILY_MIX.get((feel, fam), {})
    send = np.zeros((2, n))
    stems = {name: tone(a, TONE[(feel, name)]) if (feel, name) in TONE else a for name, a in stems.items()}
    ref = playing_level(stems['drums'] if 'drums' in stems else stems['drums80'])
    for name, a in stems.items():
        patch, level, pan = BANDS[feel][name]
        g = level * room.get('gain', {}).get(name, 1.0) * ref / max(playing_level(a), 1e-9)
        left, right = min(1.0, 1.0 - pan), min(1.0, 1.0 + pan)
        mix[0, :a.shape[1]] += a[0] * g * left
        mix[1, :a.shape[1]] += a[1] * g * right
        if 'verb' in room and name not in room.get('dry', ()):
            send[0, :a.shape[1]] += a[0] * g * left
            send[1, :a.shape[1]] += a[1] * g * right
    if 'verb' in room:
        size, amount = room['verb']
        wet = np.asarray(Reverb(room_size=size, damping=0.55, wet_level=1.0, dry_level=0.0, width=1.0)(send.astype(np.float32), SR), dtype=np.float64)
        wet = signal.sosfilt(signal.butter(2, 250, btype='high', fs=SR, output='sos'), wet, axis=1)      # no low end in the echo
        mix += amount * wet
    if 'width' in room:
        mid, side = (mix[0] + mix[1]) / 2, (mix[0] - mix[1]) / 2 * room['width']
        mix = np.stack([mid + side, mid - side])
    if 'presence' in room:
        mix = signal.sosfilt(peaking(5000, room['presence'], 0.7), mix, axis=1)
    if 'lp' in room:
        mix = signal.sosfilt(signal.butter(2, room['lp'], btype='low', fs=SR, output='sos'), mix, axis=1)
    if feel in MASTER_HP:
        mix = signal.sosfilt(signal.butter(2, MASTER_HP[feel], btype='high', fs=SR, output='sos'), mix, axis=1)
    mix *= LOUD / max(rms(mix), 1e-9)
    mix = np.tanh(mix * 1.4) / np.tanh(1.4)    # a soft ceiling: the loudest hits are rounded, not chopped
    return mix * min(1.0, 0.89 / float(np.abs(mix).max()))


def open_band(feel):
    """Every instrument of the feel, started and ready. Slow: about a minute and a half each."""
    players = {}
    for name, (patch, _, _) in BANDS[feel].items():
        t = time.time()
        players[name] = kload.open_patch(patch, SR, BUF)
        print('  %-7s ready (%s, %.0f s)' % (name, patch, time.time() - t), flush=True)
    return players


def play_chart(players, feel, bars, key_pc, mode_semis, variant=0):
    """One chart through the whole band. Returns (loop, tempo, problems)."""
    tempo, beats, parts = band.build(feel, bars, key_pc, passes=2, mode_semis=mode_semis, variant=variant)
    one = int(round(beats * 60.0 / tempo * SR))                # samples in one time through the chart
    n = 2 * one + SR                                           # two passes and a second of ring-out
    stems, problems = {}, []
    for name, plugin in players.items():
        if not parts[name]:
            continue                                           # this instrument is not in this chart's line-up
        patch = BANDS[feel][name][0]
        up = SHIFT.get(patch, 0)
        msgs = [(bytes([0xB0, 123, 0]), 0.0)]                  # all notes off: nothing hangs over from the chart before
        msgs += [(bytes([st, note + up, v]), t) for (t, st, note, v) in band.to_events(parts[name], tempo) if t < n / SR]
        a = np.asarray(plugin(msgs, duration=n / SR, sample_rate=SR, num_channels=2, buffer_size=BUF, reset=False), dtype=np.float64)[:, :n]
        if float(np.abs(a).max()) < 1e-4:
            problems.append('%s is silent' % name)
        # every written note must be heard: an instrument is silent outside its range, and nothing else reports it
        env = np.abs(a).max(axis=0)
        mute = 0
        for (beat, length, note, vel) in parts[name]:
            i = int(beat * 60.0 / tempo * SR)
            if note + up >= 24 and 2400 <= i < n - 4800 and env[i:i + int(0.1 * SR)].max() < 1e-4 and env[i - 2400:i].max() < 1e-4:
                mute += 1
        if mute:
            problems.append('%s: %d notes made no sound' % (name, mute))
        stems[name] = a
    kload.pump(0.3)
    mix = mixdown(stems, feel, band.family(feel, variant)['index'])
    loop = mix[:, one:2 * one].copy()                          # the second time through
    # The two passes are the same performance, but a sampler never plays a note quite the same way twice, so a long bass
    # note can arrive at the bar line in a different part of its wave. The last few milliseconds are therefore blended
    # into what actually led into the loop's first sample (the end of the first pass): the join is then exact.
    n_x = int(0.012 * SR)
    ramp = np.linspace(0.0, 1.0, n_x)
    loop[:, -n_x:] = loop[:, -n_x:] * (1.0 - ramp) + mix[:, one - n_x:one] * ramp
    seam = float(np.abs(loop[:, 0] - loop[:, -1]).max())
    typical = float(np.percentile(np.abs(np.diff(loop, axis=1)), 99.9))
    if seam > typical * 1.5:
        problems.append('rough loop join (%.3f against %.3f)' % (seam, typical))
    return loop, tempo, problems


def write_ogg(loop, path):
    pcm = (np.clip(loop.T, -1, 1) * 32767).astype('<i2').tobytes()
    tmp = path + '.part'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', 'pipe:0', '-c:a', 'libvorbis', '-q:a', '5', '-f', 'ogg', tmp],
                   input=pcm, check=True)
    os.replace(tmp, path)                                      # a file that exists is a file that finished


def slug(name):
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')


def jobs_for(feel, modes=None, keys=None):
    data = json.load(open(os.path.join(CHARTS, feel + '.json'), encoding='utf-8'))
    out = []
    spread = feel in SPREAD
    for mi, mode in enumerate(data['modes']):
        if modes and mode['id'] not in modes:
            continue
        for ci, chart in enumerate(mode['charts']):
            for pc in (keys if keys is not None else range(12)):
                out.append({'feel': feel, 'mode': mode['id'], 'semis': mode['semis'], 'pc': pc, 'key': mode['keys'][pc], 'prog': chart['name'], 'bars': chart['bars'],
                            'variant': (ci + mi) if spread else zlib.crc32(chart['name'].encode()),
                            'file': '%s/%s_%02d_%s.ogg' % (feel, mode['id'], pc, slug(chart['name']))})
    return out


def write_index():
    """The list the app reads: every loop that exists on disk, for every feel that has charts."""
    entries = []
    for f in sorted(os.listdir(CHARTS)):
        if not f.endswith('.json'):
            continue
        feel = f[:-5]
        if feel not in band.FEELS:
            continue
        for j in jobs_for(feel):
            fam = band.family(feel, j['variant'])
            tempo = fam['tempo']
            if os.path.isfile(os.path.join(OUT, j['file'])):
                nbars = len(j['bars'].split('|'))
                entries.append({'feel': feel, 'mode': j['mode'], 'key': j['key'], 'prog': j['prog'], 'file': j['file'], 'bpm': tempo, 'bars': nbars, 'fam': fam['name']})
    os.makedirs(OUT, exist_ok=True)
    tmp = os.path.join(OUT, 'index.json.%d.part' % os.getpid())      # one per process: several feels can bounce at once
    with open(tmp, 'w', encoding='utf-8') as fh:
        json.dump(entries, fh, separators=(',', ':'))
    os.replace(tmp, os.path.join(OUT, 'index.json'))           # swapped in whole: the app never reads half a list
    return len(entries)


def batch(feel, modes=None, keys=None, redo=False):
    todo = [j for j in jobs_for(feel, modes, keys) if redo or not os.path.isfile(os.path.join(OUT, j['file']))]
    print('%s: %d loops to bounce' % (feel, len(todo)), flush=True)
    if not todo:
        return
    os.makedirs(os.path.join(OUT, feel), exist_ok=True)
    players = open_band(feel)
    t0 = time.time()
    warned = 0
    for i, j in enumerate(todo):
        loop, tempo, problems = play_chart(players, feel, j['bars'], j['pc'], j['semis'], j['variant'])
        if any('silent' in p for p in problems):
            print('STOPPED at %s: %s' % (j['file'], '; '.join(problems)), flush=True)
            break
        write_ogg(loop, os.path.join(OUT, j['file']))
        if problems:
            warned += 1
            print('  note on %s: %s' % (j['file'], '; '.join(problems)), flush=True)
        if i % 12 == 11 or i == len(todo) - 1:
            done = i + 1
            left = (time.time() - t0) / done * (len(todo) - done)
            print('  %d / %d   %s   about %.0f min left' % (done, len(todo), j['file'], left / 60), flush=True)
            write_index()
    print('%s finished: %d loops in %.0f min, %d with notes; the app now lists %d loops' % (feel, i + 1, (time.time() - t0) / 60, warned, write_index()), flush=True)


if __name__ == '__main__':
    args = sys.argv[1:]
    if '--index' in args:
        print('index lists', write_index(), 'loops')
        sys.exit(0)
    if not args or args[0] not in BANDS:
        raise SystemExit(__doc__)

    def opt(name):
        return args[args.index(name) + 1].split(',') if name in args else None
    keys = opt('--keys')
    batch(args[0], modes=opt('--modes'), keys=[int(k) for k in keys] if keys else None, redo='--redo' in args)

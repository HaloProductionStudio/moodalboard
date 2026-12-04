"""MoodalBoard backing band, written as MIDI.

Turns one chord chart (the same "degree:quality" tokens the app uses) into three parts: drums, bass and keys.
Nothing here makes sound. render.py plays these parts through real instruments and bounces a finished mix.

Sound test 1 (2026-12-04): Funk only. Each feel will get its own part writers in FEELS below.
Times are in beats (quarter notes); a sixteenth is 0.25.
"""
import random
import struct

MAJOR = [0, 2, 4, 5, 7, 9, 11]
# the three notes a keyboard player would grab for each chord colour (semitones above the root): guide tones first
COMP = {
    '': (0, 4, 7), 'm': (0, 3, 7), 'dim': (0, 3, 6), '5': (0, 7, 12), '6': (4, 7, 9), '69': (4, 9, 2), 'add9': (4, 7, 2),
    '7': (4, 7, 10), '9': (4, 10, 2), '13': (4, 10, 9), '7sus4': (5, 7, 10), 'susb9': (5, 10, 1), 'maj7': (4, 7, 11),
    'maj7#11': (4, 11, 6), 'm6': (3, 7, 9), 'm69': (3, 9, 2), 'm7': (3, 7, 10), 'm9': (3, 10, 2), 'm11': (3, 10, 5), 'm7b5': (3, 6, 10),
}
THIRD = {q: (3 if any(i == 3 for i in iv) or q in ('m', 'dim', 'm7', 'm9', 'm11', 'm6', 'm69', 'm7b5') else 4) for q, iv in COMP.items()}
FLAT7 = {'7', '9', '13', '7sus4', 'susb9', 'm7', 'm9', 'm11', 'm7b5'}

# General MIDI drum notes; the NI drummers follow them for these pieces
KICK, SNARE, HAT, HAT_OPEN, HAT_FOOT = 36, 38, 42, 46, 44


def deg_semis(deg):
    acc = -1 if deg[0] == 'b' else 1 if deg[0] == '#' else 0
    return (MAJOR[int(deg[-1]) - 1] + acc) % 12


def parse(bars):
    """'1:m7 | 4:9' -> [[(0,'m7')],[(5,'9')]] as semitones above the key."""
    out = []
    for bar in bars.split('|'):
        row = []
        for tok in bar.split():
            main = tok.split('/')[0]
            deg, q = main.split(':')
            row.append((deg_semis(deg), q))
        out.append(row)
    return out


def slots(chart):
    """Every half bar with the chord that sounds there: [(bar, half, root_semis, quality)]."""
    out = []
    for b, row in enumerate(chart):
        for half in (0, 1):
            r, q = row[min(half, len(row) - 1)]
            out.append((b, half, r, q))
    return out


class Part:
    def __init__(self, seed):
        self.notes = []          # (start_beats, length_beats, midi_note, velocity)
        self.rnd = random.Random(seed)

    def add(self, beat, length, note, vel, loose=0.006, feel=6):
        beat += self.rnd.uniform(-loose, loose)                      # a player is never on the grid to the millisecond
        vel = max(1, min(127, int(vel + self.rnd.uniform(-feel, feel))))
        self.notes.append((max(0.0, beat), length, int(note), vel))


# ---------------------------------------------------------------- funk
# Built from the rules in ../RESEARCH-funk.md (James Brown's drummers above all), not from any one recording.
# Sixteenth steps are counted 0-15 here: 0 = beat 1, 4 = beat 2, 8 = beat 3, 12 = beat 4.
# One four-bar sentence: the backbeat is moved once (bar 2, beat 4 lands an eighth late), the hi-hat barks twice.
FUNK_KICK = [[0, 7, 10], [0, 3, 10], [0, 7, 10], [0, 7, 10, 13]]      # always the One; "push" kicks just before a beat; the "and" of three
FUNK_SNARE = [[4, 12], [4, 14], [4, 12], [4, 12]]
FUNK_GHOST = [[9, 15], [2, 9, 12], [9, 15], [2, 9, 15]]
FUNK_BARK = [None, 7, None, 13]                                       # an open hi-hat one sixteenth long, shut by the next stroke
FUNK_SWING = 0.54                                                     # 0.50 is straight; early funk measures 0.52 to 0.57


def funk_drums(chart, key_pc, seed=1):
    p = Part(seed)
    hat_vel = [98, 58, 80, 62]                                        # sixteenths under the beat, the eighths leaned on
    for b in range(len(chart)):
        t = b * 4.0
        k = b % 4
        for s in range(16):
            if s == FUNK_BARK[k]:
                p.add(t + s * 0.25, 0.2, HAT_OPEN, 92, loose=0.003)
            else:
                p.add(t + s * 0.25, 0.1, HAT, hat_vel[s % 4] + (8 if s % 4 == 0 else 0), loose=0.004, feel=7)
        for s in FUNK_KICK[k]:
            early = 0.012 if s == 10 else 0.0                         # the "and" of three is played a touch early
            p.add(t + s * 0.25 - early, 0.2, KICK, 112 if s == 0 else 97, loose=0.002 if s == 0 else 0.005, feel=4)
        for s in FUNK_SNARE[k]:
            p.add(t + s * 0.25, 0.2, SNARE, 113, loose=0.003, feel=3)
        for s in FUNK_GHOST[k]:
            p.add(t + s * 0.25, 0.1, SNARE, 28, loose=0.008, feel=5)  # ghost notes: the gap to the backbeat is the sound
    return p


def bass_note(root_pc, low=28, high=40):
    """The root in the bass's bottom octave (E1 = 28)."""
    n = low + (root_pc - low) % 12
    return n if n <= high else n - 12


def funk_bass(chart, key_pc, seed=2):
    """A long note on the One with the kick, short notes where the kick pushes, the octave on the "and" of three,
    and a step up into the next chord. Root, octave and flat seven are the frame."""
    p = Part(seed)
    sl = slots(chart)
    for i, (b, half, r, q) in enumerate(sl):
        t = b * 4.0 + half * 2.0
        kicks = FUNK_KICK[b % 4]
        root = bass_note((key_pc + r) % 12)
        nxt_root = bass_note((key_pc + sl[(i + 1) % len(sl)][2]) % 12)
        under = nxt_root - 2 if nxt_root - 2 >= 28 else nxt_root + 10        # a whole step under the next root
        one_chord_bar = len(chart[b]) == 1
        seventh = root + (10 if q in FLAT7 else 11 if q.startswith('maj7') else 9 if q in ('6', '69', 'm6', 'm69', '13') else 7)
        low7 = seventh - 12 if seventh - 12 >= 28 else seventh
        if half == 0:
            p.add(t + 0.00, 0.60, root, 110, loose=0.002)                    # the One, long
            if one_chord_bar:
                if 3 in kicks:
                    p.add(t + 0.75, 0.20, root, 86)
                    p.add(t + 1.50, 0.20, low7, 78)
                else:
                    p.add(t + 1.50, 0.20, low7, 80)                          # flat seven, then back to the root with the push kick
                    p.add(t + 1.75, 0.28, root, 94)
            else:
                p.add(t + 0.75, 0.20, root, 82)
                p.add(t + 1.50, 0.22, under, 86)                             # walk into the second chord of the bar
        else:
            if one_chord_bar:
                p.add(t + 0.50 - 0.012, 0.20, root + 12, 102)                # octave pop with the early kick
                p.add(t + 1.00, 0.22, root + 7, 84)
                if 13 in kicks:
                    p.add(t + 1.25, 0.20, root, 90)
                if nxt_root != root:
                    p.add(t + 1.75, 0.22, under, 92)
                else:
                    p.add(t + 1.50, 0.20, low7, 80)
            else:
                p.add(t + 0.00, 0.50, root, 106)
                p.add(t + 0.50, 0.20, root + 12, 96)
                p.add(t + 1.50, 0.22, under if nxt_root != root else root + 7, 88)
    return p


def voicing(root_pc, q, prev, low=52, high=69):
    """Three notes for the chord, as close as possible to the last chord's three (so the inner voices move by step)."""
    pcs = [(root_pc + i) % 12 for i in COMP[q]]
    best = None
    places = [[n for n in range(low, high + 1) if n % 12 == pc] for pc in pcs]
    for a in places[0]:
        for b in places[1]:
            for c in places[2]:
                v = sorted({a, b, c})
                if len(v) < 3 or v[-1] - v[0] > 12 or min(v[1] - v[0], v[2] - v[1]) < 1:
                    continue
                cost = sum(abs(x - y) for x, y in zip(v, prev)) if prev else abs(sum(v) / 3 - 61)
                if best is None or cost < best[0]:
                    best = (cost, v)
    return best[1]


def funk_clav(chart, key_pc, seed=3):
    """Clavinet played like a pair of bongos: a low root from the left hand, a clipped three-note shape from the right,
    never both at once. Kept sparse on purpose: the guitar player on top of this is the star."""
    p = Part(seed)
    right = [[3, 6, 10, 13], [2, 3, 7, 10, 14]]
    left = [[0, 8], [0, 12]]
    prev = None
    for b, row in enumerate(chart):
        t = b * 4.0
        for s in sorted(right[b % 2] + left[b % 2]):
            r, q = row[0] if s < 8 or len(row) == 1 else row[1]
            if s in left[b % 2]:
                low = 45 + ((key_pc + r) - 45) % 12                           # the root between A2 and G#3
                p.add(t + s * 0.25, 0.14, low if low <= 52 else low - 12, 92, loose=0.004, feel=5)
                continue
            v = voicing((key_pc + r) % 12, q, prev)
            prev = v
            long = s == 10
            for n in v:
                p.add(t + s * 0.25, 0.30 if long else 0.12, n, 94 if long else 80, loose=0.005, feel=6)
    return p


HORN_STACCATO = 18         # F#-1 on Session Horns Pro (Keyswitch patch): the key that switches the section to staccato


def funk_horns(chart, key_pc, seed=4):
    """A horn section the James Brown way: silent most of the time, then tight short hits off the beat.
    Four-bar sentence: nothing, a two-note answer, nothing, a three-hit figure that ends on the "and" of four.
    Unison in octaves for the answer, a three-note chord for the hits."""
    p = Part(seed)
    if HORN_STACCATO is not None:
        p.notes.append((0.0, 0.1, HORN_STACCATO, 100))            # choose short notes before the first hit
    prev = None
    for b, row in enumerate(chart):
        t = b * 4.0
        k = b % 4
        if k == 1:                                                 # the answer: flat seven (or sixth) up to the root, in octaves
            r, q = row[-1]
            root = 57 + ((key_pc + r) - 57) % 12                   # the root between A3 and G#4
            below = root - (2 if q in FLAT7 or q in ('m', 'm6', 'm69', '', '5') else 1)
            for s_, n, vel, length in ((10, below, 96, 0.14), (11, root, 108, 0.20)):
                p.add(t + s_ * 0.25, length, n, vel, loose=0.004, feel=4)
                p.add(t + s_ * 0.25, length, n + 12, vel - 4, loose=0.004, feel=4)
        elif k == 3:                                               # the hits: three short chords, the last one leaned on
            for s_, vel, length in ((6, 100, 0.14), (9, 96, 0.14), (14, 112, 0.30)):
                r, q = row[0] if s_ < 8 or len(row) == 1 else row[1]
                v = voicing((key_pc + r) % 12, q, prev, low=58, high=77)
                prev = v
                for n in v:
                    p.add(t + s_ * 0.25, length, n, vel, loose=0.004, feel=4)
    return p


def funk_rhodes(chart, key_pc, seed=5):
    """Electric piano as the cushion under everything: one soft chord per bar (or per chord), held, moving as little as possible."""
    p = Part(seed)
    prev = None
    for b, row in enumerate(chart):
        t = b * 4.0
        span = 4.0 / len(row)
        for i, (r, q) in enumerate(row):
            v = voicing((key_pc + r) % 12, q, prev, low=55, high=72)
            prev = v
            for j, n in enumerate(v):
                p.add(t + i * span + j * 0.012, span - 0.25, n, 58, loose=0.006, feel=5)   # the notes spread a little, like a hand settling
    return p


def funk_organ(chart, key_pc, seed=6):
    """Organ as the glue in the second half of the sentence: out for two bars, then a held chord up high through bars 3 and 4,
    lifted off just before the horns' last hit so that hit lands in clear air."""
    p = Part(seed)
    prev = None
    for b, row in enumerate(chart):
        if b % 4 < 2:
            continue
        t = b * 4.0
        span = 4.0 / len(row)
        for i, (r, q) in enumerate(row):
            v = voicing((key_pc + r) % 12, q, prev, low=64, high=81)
            prev = v
            end = span - 0.1
            if b % 4 == 3 and i == len(row) - 1:
                end = (3.25 - i * span)                              # off before the "and" of four
            for n in v:
                p.add(t + i * span, max(0.3, end), n, 72, loose=0.004, feel=3)
    return p


def swing(notes, amount):
    """Push the second and fourth sixteenth of every beat late. 0.5 = straight, 0.54 = loose, 0.66 = triplets."""
    late = (amount - 0.5) * 0.5
    out = []
    for s, l, n, v in notes:
        frac = s % 0.5
        out.append((s + late if abs(frac - 0.25) < 0.07 else s, l, n, v))
    return out


FEELS = {
    'funk': {'tempo': 100, 'swing': FUNK_SWING, 'parts': {'drums': funk_drums, 'bass': funk_bass, 'clav': funk_clav, 'horns': funk_horns, 'rhodes': funk_rhodes, 'organ': funk_organ}},
}


def build(feel, bars, key_pc, passes=2):
    """The parts for a chart played `passes` times in a row. Returns (tempo, beats_per_pass, {name: [(beat, length, note, vel)]})."""
    f = FEELS[feel]
    chart = parse(bars)
    beats = len(chart) * 4.0
    parts = {}
    for name, fn in f['parts'].items():
        notes = []
        for k in range(passes):
            notes += [(s + k * beats, l, n, v) for (s, l, n, v) in fn(chart, key_pc, seed=len(name)).notes]   # every pass is the same performance, so the bounce loops cleanly
        parts[name] = sorted(swing(notes, f.get('swing', 0.5)))
    return f['tempo'], beats, parts


def to_events(notes, tempo):
    """[(seconds, status, note, velocity)] sorted, note-offs before note-ons at the same instant."""
    spb = 60.0 / tempo
    ev = []
    for s, l, n, v in notes:
        ev.append((s * spb, 0x90, n, v))
        ev.append(((s + l) * spb, 0x80, n, 0))
    return sorted(ev, key=lambda e: (e[0], e[1]))


def write_mid(path, parts, tempo, channels=None):
    """A standard MIDI file (type 1), one track per part, for opening in a DAW."""
    tpq = 480

    def vlq(n):
        out = [n & 0x7F]
        n >>= 7
        while n:
            out.append((n & 0x7F) | 0x80)
            n >>= 7
        return bytes(reversed(out))

    def chunk(tag, data):
        return tag + struct.pack('>I', len(data)) + data

    tracks = [b'\x00\xff\x51\x03' + struct.pack('>I', int(60000000 / tempo))[1:] + b'\x00\xff\x2f\x00']
    for i, (name, notes) in enumerate(parts.items()):
        ch = (channels or {}).get(name, 9 if name == 'drums' else i)
        ev = []
        for s, l, n, v in notes:
            ev.append((int(round(s * tpq)), 0x90 | ch, n, v))
            ev.append((int(round((s + l) * tpq)), 0x80 | ch, n, 0))
        ev.sort(key=lambda e: (e[0], e[1] & 0xF0))
        data = b'\x00\xff\x03' + vlq(len(name)) + name.encode()
        last = 0
        for tick, st, n, v in ev:
            data += vlq(tick - last) + bytes([st, n, v])
            last = tick
        tracks.append(data + b'\x00\xff\x2f\x00')
    with open(path, 'wb') as f:
        f.write(chunk(b'MThd', struct.pack('>HHH', 1, len(tracks), tpq)))
        for t in tracks:
            f.write(chunk(b'MTrk', t))


if __name__ == '__main__':
    import os
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'midi')
    os.makedirs(out, exist_ok=True)
    tempo, beats, parts = build('funk', '1:m7 | 4:9 | 1:m7 | 4:9', 9, passes=1)
    write_mid(os.path.join(out, 'funk_A-dorian_two-chord.mid'), parts, tempo)
    for name, notes in parts.items():
        print(name, len(notes), 'notes', 'lowest', min(n[2] for n in notes), 'highest', max(n[2] for n in notes))
    print('tempo', tempo, 'beats', beats, 'seconds per pass', beats * 60 / tempo)

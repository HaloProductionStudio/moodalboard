"""MoodalBoard backing band, written as MIDI.

Turns one chord chart (the same "degree:quality" tokens the app uses) into the parts of a band.
Nothing here makes sound. render.py plays these parts through real instruments and bounces a finished mix.

Every part is written from rules (see ../RESEARCH-funk.md), never copied from a recording, and stays inside the mode:
chord tones come from the chart, and every passing or approach note is a note of the mode the chart is in.

Feels so far: funk (six pieces), jazz (trio). Each feel has its own part writers, listed in FEELS at the bottom.
Times are in beats (quarter notes); a sixteenth is 0.25. Pitches are sounding pitch (render.py moves written-pitch instruments).
"""
import random
import struct

MAJOR = [0, 2, 4, 5, 7, 9, 11]
DORIAN = [0, 2, 3, 5, 7, 9, 10]
# the three notes a keyboard player would grab for each chord colour (semitones above the root): guide tones first
COMP = {
    '': (0, 4, 7), 'm': (0, 3, 7), 'dim': (0, 3, 6), '5': (0, 7, 12), '6': (4, 7, 9), '69': (4, 9, 2), 'add9': (4, 7, 2),
    '7': (4, 7, 10), '9': (4, 10, 2), '13': (4, 10, 9), '7sus4': (5, 7, 10), 'susb9': (5, 10, 1), 'maj7': (4, 7, 11),
    'maj7#11': (4, 11, 6), 'm6': (3, 7, 9), 'm69': (3, 9, 2), 'm7': (3, 7, 10), 'm9': (3, 10, 2), 'm11': (3, 10, 5), 'm7b5': (3, 6, 10),
}
FLAT7 = {'7', '9', '13', '7sus4', 'susb9', 'm7', 'm9', 'm11', 'm7b5'}
MAJ7 = {'maj7', 'maj7#11'}
SIXTH = {'6', '69', 'm6', 'm69'}
FLAT5 = {'m7b5', 'dim'}
MINOR3 = {'m', 'dim', 'm6', 'm69', 'm7', 'm9', 'm11', 'm7b5'}

# General MIDI drum notes; the NI drummers follow them for these pieces
KICK, SNARE, STICK, HAT, HAT_OPEN, HAT_FOOT, RIDE, BELL, CRASH, FLOOR_TOM = 36, 38, 37, 42, 46, 44, 51, 53, 49, 43


def deg_semis(deg):
    acc = -1 if deg[0] == 'b' else 1 if deg[0] == '#' else 0
    return (MAJOR[int(deg[-1]) - 1] + acc) % 12


def parse(bars):
    """'1:m7 | b2:maj7/1' -> [[(0,'m7',None)],[(1,'maj7',0)]]: root and bass as semitones above the key."""
    out = []
    for bar in bars.split('|'):
        row = []
        for tok in bar.split():
            main, _, bass = tok.partition('/')
            deg, q = main.split(':')
            row.append((deg_semis(deg), q, deg_semis(bass) if bass else None))
        out.append(row)
    return out


def slots(chart):
    """Every half bar with the chord that sounds there: [(bar, half, root_semis, quality, bass_semis)]."""
    out = []
    for b, row in enumerate(chart):
        for half in (0, 1):
            out.append((b, half) + row[min(half, len(row) - 1)])
    return out


class Song:
    """What every part writer needs to know about where it is."""

    def __init__(self, key_pc, mode_semis, variant=0):
        self.key = key_pc
        self.scale = {(key_pc + s) % 12 for s in mode_semis}
        self.variant = variant        # the chart's own number (from its name), so the same chart always gets the same treatment
        self.fam = 0                  # which of the feel's families (beat, tempo, swing) this chart gets; set by build()

    def pc(self, semis):
        return (self.key + semis) % 12

    def below(self, note):
        """The note of the mode just under this one."""
        n = note - 1
        while n % 12 not in self.scale:
            n -= 1
        return n

    def above(self, note):
        n = note + 1
        while n % 12 not in self.scale:
            n += 1
        return n


class Part:
    def __init__(self, seed):
        self.notes = []          # (start_beats, length_beats, midi_note, velocity)
        self.rnd = random.Random(seed)

    def add(self, beat, length, note, vel, loose=0.006, feel=6):
        beat += self.rnd.uniform(-loose, loose)                      # a player is never on the grid to the millisecond
        vel = max(1, min(127, int(vel + self.rnd.uniform(-feel, feel))))
        self.notes.append((max(0.0, beat), length, int(note), vel))


def bass_note(root_pc, low=28, high=40):
    """The root in the bass's bottom octave (E1 = 28)."""
    n = low + (root_pc - low) % 12
    return n if n <= high else n - 12


def chord_tones(q):
    """(third or its stand-in, fifth, seventh or its stand-in) as semitones above the root."""
    third = 5 if q in ('7sus4', 'susb9') else 7 if q == '5' else 3 if q in MINOR3 else 4
    fifth = 6 if q in FLAT5 else 7
    seventh = 10 if q in FLAT7 else 11 if q in MAJ7 else 9 if q in SIXTH else fifth
    return third, fifth, seventh


def voicing(root_pc, q, prev, low=52, high=69):
    """Three notes for the chord, as close as possible to the last chord's three (so the inner voices move by step).
    A power chord has only two different notes, so when no three fit the range it is played as two."""
    pcs = [(root_pc + i) % 12 for i in COMP[q]]
    places = [[n for n in range(low, high + 1) if n % 12 == pc] for pc in pcs]
    for need, span in ((3, 12), (3, 17), (2, 17)):
        best = None
        for a in places[0]:
            for b in places[1]:
                for c in places[2]:
                    v = sorted({a, b, c})
                    if len(v) < need or v[-1] - v[0] > span:
                        continue
                    cost = sum(abs(x - y) for x, y in zip(v, prev)) if prev else abs(sum(v) / len(v) - (low + high) / 2)
                    if best is None or cost < best[0]:
                        best = (cost, v)
        if best:
            return best[1]
    raise ValueError('no voicing for %s in %d-%d' % (q, low, high))


# ---------------------------------------------------------------- funk
# Built from the rules in ../RESEARCH-funk.md (James Brown's drummers above all), not from any one recording.
# Sixteenth steps are counted 0-15 here: 0 = beat 1, 4 = beat 2, 8 = beat 3, 12 = beat 4.
# One four-bar sentence: the backbeat is moved once (bar 2, beat 4 lands an eighth late), the hi-hat barks twice.
FUNK_KICK = [[0, 7, 10], [0, 3, 10], [0, 7, 10], [0, 7, 10, 13]]      # always the One; "push" kicks just before a beat; the "and" of three
FUNK_SNARE = [[4, 12], [4, 14], [4, 12], [4, 12]]
FUNK_GHOST = [[9, 15], [2, 9, 12], [9, 15], [2, 9, 15]]
FUNK_BARK = [None, 7, None, 13]                                       # an open hi-hat one sixteenth long, shut by the next stroke


def funk_drums(chart, song, seed=1):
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


def funk_bass(chart, song, seed=2):
    """A long note on the One with the kick, short notes where the kick pushes, the octave on the "and" of three,
    and a step of the mode up into the next chord. Root, octave and seventh are the frame. A slash chord (a pedal bass)
    keeps the bass on the pedal note."""
    p = Part(seed)
    sl = slots(chart)
    for i, (b, half, r, q, pedal) in enumerate(sl):
        t = b * 4.0 + half * 2.0
        kicks = FUNK_KICK[b % 4]
        root = bass_note(song.pc(r if pedal is None else pedal))
        nb = sl[(i + 1) % len(sl)]
        nxt_root = bass_note(song.pc(nb[2] if nb[4] is None else nb[4]))
        under = song.below(nxt_root)
        if under < 28:
            under += 12
        if pedal is None:
            _, fifth, seventh = chord_tones(q)
        else:                                                         # over a pedal: stay on it, with the mode's own fifth
            fifth = 7 if (root + 7) % 12 in song.scale else 6
            seventh = 12
        low7 = root + seventh - 12 if root + seventh - 12 >= 28 else root + seventh
        one_chord_bar = len(chart[b]) == 1
        if half == 0:
            p.add(t + 0.00, 0.60, root, 110, loose=0.002)             # the One, long
            if one_chord_bar:
                if 3 in kicks:
                    p.add(t + 0.75, 0.20, root, 86)
                    p.add(t + 1.50, 0.20, low7, 78)
                else:
                    p.add(t + 1.50, 0.20, low7, 80)                   # seventh, then back to the root with the push kick
                    p.add(t + 1.75, 0.28, root, 94)
            else:
                p.add(t + 0.75, 0.20, root, 82)
                p.add(t + 1.50, 0.22, under, 86)                      # walk into the second chord of the bar
        else:
            if one_chord_bar:
                p.add(t + 0.50 - 0.012, 0.20, root + 12, 102)         # octave pop with the early kick
                p.add(t + 1.00, 0.22, root + fifth, 84)
                if 13 in kicks:
                    p.add(t + 1.25, 0.20, root, 90)
                if nxt_root != root:
                    p.add(t + 1.75, 0.22, under, 92)
                else:
                    p.add(t + 1.50, 0.20, low7, 80)
            else:
                p.add(t + 0.00, 0.50, root, 106)
                p.add(t + 0.50, 0.20, root + 12, 96)
                p.add(t + 1.50, 0.22, under if nxt_root != root else root + fifth, 88)
    return p


def funk_clav(chart, song, seed=3):
    """Clavinet played like a pair of bongos: a low root from the left hand, a clipped three-note shape from the right,
    never both at once. Kept sparse on purpose: the guitar player on top of this is the star."""
    p = Part(seed)
    right = [[3, 6, 10, 13], [2, 3, 7, 10, 14]]
    left = [[0, 8], [0, 12]]
    prev = None
    for b, row in enumerate(chart):
        t = b * 4.0
        for s in sorted(right[b % 2] + left[b % 2]):
            r, q, pedal = row[0] if s < 8 or len(row) == 1 else row[1]
            if s in left[b % 2]:
                low = 45 + (song.pc(r if pedal is None else pedal) - 45) % 12       # the root between A2 and G#3
                p.add(t + s * 0.25, 0.14, low if low <= 52 else low - 12, 92, loose=0.004, feel=5)
                continue
            v = voicing(song.pc(r), q, prev)
            prev = v
            long = s == 10
            for n in v:
                p.add(t + s * 0.25, 0.30 if long else 0.12, n, 94 if long else 80, loose=0.005, feel=6)
    return p


HORN_STACCATO = 18         # F#-1 on Session Horns Pro (Keyswitch patch): the key that switches the section to staccato
HORN_SUSTAIN = 12          # C-1: held notes without vibrato


def funk_horns(chart, song, seed=4):
    """A horn section the James Brown way: silent most of the time, then tight short hits off the beat.
    Four-bar sentence: nothing, a two-note answer, nothing, a three-hit figure that ends on the "and" of four.
    Unison in octaves for the answer, a three-note chord for the hits."""
    p = Part(seed)
    p.notes.append((0.0, 0.1, HORN_STACCATO, 100))                    # choose short notes before the first hit
    prev = None
    for b, row in enumerate(chart):
        t = b * 4.0
        k = b % 4
        if k == 1:                                                    # the answer: the note of the mode under the root, then the root
            r, q, _ = row[-1]
            root = 57 + (song.pc(r) - 57) % 12                        # the root between A3 and G#4
            for s_, n, vel, length in ((10, song.below(root), 96, 0.14), (11, root, 108, 0.20)):
                p.add(t + s_ * 0.25, length, n, vel, loose=0.004, feel=4)
                p.add(t + s_ * 0.25, length, n + 12, vel - 4, loose=0.004, feel=4)
        elif k == 3:                                                  # the hits: three short chords, the last one leaned on
            for s_, vel, length in ((6, 100, 0.14), (9, 96, 0.14), (14, 112, 0.30)):
                r, q, _ = row[0] if s_ < 8 or len(row) == 1 else row[1]
                v = voicing(song.pc(r), q, prev, low=58, high=77)
                prev = v
                for n in v:
                    p.add(t + s_ * 0.25, length, n, vel, loose=0.004, feel=4)
    return p


def funk_rhodes(chart, song, seed=5):
    """Electric piano as the cushion under everything: one soft chord per bar (or per chord), held, moving as little as possible."""
    p = Part(seed)
    prev = None
    for b, row in enumerate(chart):
        t = b * 4.0
        span = 4.0 / len(row)
        for i, (r, q, _) in enumerate(row):
            v = voicing(song.pc(r), q, prev, low=55, high=72)
            prev = v
            for j, n in enumerate(v):
                p.add(t + i * span + j * 0.012, span - 0.25, n, 58, loose=0.006, feel=5)   # the notes spread a little, like a hand settling
    return p


def funk_organ(chart, song, seed=6):
    """Organ as the glue in the second half of the sentence: out for two bars, then a held chord up high through bars 3 and 4,
    lifted off just before the horns' last hit so that hit lands in clear air."""
    p = Part(seed)
    prev = None
    for b, row in enumerate(chart):
        if b % 4 < 2:
            continue
        t = b * 4.0
        span = 4.0 / len(row)
        for i, (r, q, _) in enumerate(row):
            v = voicing(song.pc(r), q, prev, low=64, high=81)
            prev = v
            end = span - 0.1
            if b % 4 == 3 and i == len(row) - 1:
                end = 3.25 - i * span                                 # off before the "and" of four
            for n in v:
                p.add(t + i * span, max(0.3, end), n, 72, loose=0.004, feel=3)
    return p


# ---------------------------------------------------------------- jazz
# A trio that leaves the middle of the room to the guitar: ride cymbal time, a walking bass, a piano that comps and gets out of the way.
# Written in straight eighths; the swing is put on afterwards (see FEELS), so "1.5" here is the swung "and" of two.

def jazz_drums(chart, song, seed=11):
    p = Part(seed)
    for b in range(len(chart)):
        t = b * 4.0
        for beat, vel in ((0, 90), (1, 108), (2, 88), (3, 108)):      # the ride: all four, two and four leaned on
            p.add(t + beat, 0.3, RIDE, vel, loose=0.006, feel=6)
        for beat in (1.5, 3.5):                                       # the skip notes that make it "ding, ding-a-ding"
            p.add(t + beat, 0.2, RIDE, 76, loose=0.008, feel=6)
        for beat in (1, 3):                                           # hi-hat shut with the foot on two and four
            p.add(t + beat, 0.1, HAT_FOOT, 92, loose=0.004, feel=4)
        for beat in range(4):                                         # the bass drum "feathered": felt, not heard
            p.add(t + beat, 0.1, KICK, 24, loose=0.006, feel=4)
        k = b % 4                                                     # a little left-hand conversation on the snare
        if k == 1:
            p.add(t + 2.5, 0.1, SNARE, 40, loose=0.01, feel=6)
        elif k == 3:
            p.add(t + 1.5, 0.1, SNARE, 36, loose=0.01, feel=6)
            p.add(t + 3.5, 0.1, SNARE, 62, loose=0.008, feel=5)
    return p


def jazz_bass(chart, song, seed=12):
    """Walking bass: a note on every beat. Beat one is the root; the middle of the bar climbs or falls through the chord;
    the last beat is the note of the mode next door to the root that is coming, so the line leans into every change."""
    p = Part(seed)
    sl = slots(chart)
    n_sl = len(sl)
    last = None
    up = True
    for i, (b, half, r, q, pedal) in enumerate(sl):
        whole = len(chart[b]) == 1
        if whole and half == 1:
            continue                                                  # a one-chord bar is walked as four beats from its first half
        t = b * 4.0 + half * 2.0
        root = bass_note(song.pc(r if pedal is None else pedal), low=28, high=39)
        if last is not None and abs(root + 12 - last) < abs(root - last) and root + 12 <= 43:
            root += 12                                                # stay near where the line already is
        nxt = sl[(i + (2 if whole else 1)) % n_sl]
        nxt_pc = song.pc(nxt[2] if nxt[4] is None else nxt[4])
        if pedal is None:
            third, fifth, seventh = chord_tones(q)
        else:
            third, fifth, seventh = None, (7 if (root + 7) % 12 in song.scale else 6), 12
        if whole:
            if up or root + 12 > 50:
                line = [root, root + (third if third else fifth), root + fifth]                 # root, third, fifth: climbing
            else:
                line = [root, root + 12, root + (seventh if seventh != fifth else fifth)]       # root, octave, seventh: falling back
        else:
            line = [root]
        # the last beat: next door to the coming root, from whichever side the line is on
        target = nxt_pc + 12 * round((line[-1] - nxt_pc) / 12)
        approach = song.below(target) if line[-1] <= target else song.above(target)
        if approach == line[-1]:
            approach = song.above(target) if approach < target else song.below(target)
        while approach < 28:
            approach += 12
        while approach > 52:
            approach -= 12
        line.append(approach)
        for k, n in enumerate(line):
            p.add(t + k, 0.92, n, 96 if k == 0 else 84, loose=0.008, feel=5)
        last = line[-1]
        up = not up
    return p


def jazz_piano(chart, song, seed=13):
    """Comping: short rootless chords around the beat, never on every beat, and the next chord often arrives an eighth early.
    Four-bar conversation: one and the "and" of two; the "and" of two and an early arrival; one and three; one, the "and" of three and an early arrival."""
    p = Part(seed)
    state = {'prev': None}
    bars = len(chart)
    early = set()                                                     # bars whose first chord was already played ahead of the bar line

    def hit(t, beat, length, vel, chord):
        r, q, _ = chord
        v = voicing(song.pc(r), q, state['prev'], low=55, high=72)
        state['prev'] = v
        for n in v:
            p.add(t + beat, length, n, vel, loose=0.008, feel=6)

    for b, row in enumerate(chart):
        t = b * 4.0
        k = b % 4
        nxt = chart[(b + 1) % bars][0]
        if len(row) == 2:                                             # two chords in the bar: state each one
            if b not in early:
                hit(t, 0.0, 0.9, 72, row[0])
            hit(t, 2.0, 0.9, 70, row[1])
            continue
        first = row[0]
        if k == 0:
            if b not in early:
                hit(t, 0.0, 1.3, 74, first)
            hit(t, 1.5, 0.4, 64, first)
        elif k == 1:
            hit(t, 1.5, 0.4, 66, first)
            hit(t, 3.5, 1.2, 72, nxt)
            early.add((b + 1) % bars)
        elif k == 2:
            if b not in early:
                hit(t, 0.0, 0.5, 66, first)
            hit(t, 2.0, 0.5, 68, first)
        else:
            if b not in early:
                hit(t, 0.0, 1.0, 72, first)
            hit(t, 2.5, 0.4, 64, first)
            hit(t, 3.5, 1.2, 72, nxt)
            early.add((b + 1) % bars)
    # the chart loops: if its last bar announced bar one early, bar one must not state the chord again
    if 0 in early:
        p.notes = [n for n in p.notes if not (n[0] < 0.2 and n[1] > 1.0)]
    return p


# ---------------------------------------------------------------- shared by the feels below
def kit(p, t, kick=(), snare=(), ghost=(), stick=(), hat=8, bark=(), ride=False, bell=False, crash=False, kv=102, sv=112, late=0.0, hv=(96, 66),
        lift=(), tom=(), tight=False):
    """One bar of drums on the sixteenth grid (steps 0-15).
    hat: 4, 8 or 16 strokes to the bar on the hi-hat (or the ride cymbal when ride=True); bark = steps where the hat opens;
    lift = steps the hat leaves out (Charlie Watts lifted off the backbeat); stick = cross-stick backbeats;
    tom = steps where a floor tom doubles the snare (the soft Hi Records backbeat);
    late = how far behind the beat the backbeat sits, in beats: beat two gets all of it, beat four 70 percent (as measured on records);
    tight = machine-tight timing and even strokes (metal)."""
    every = {4: 4, 8: 2, 16: 1}.get(hat)
    lo = 0.002 if tight else 0.005
    if every:
        for s in range(0, 16, every):
            on = s % 4 == 0
            if crash and s == 0:
                p.add(t, 0.5, CRASH, 100, loose=0.003, feel=4)
            elif s in lift:
                continue
            elif s in bark:
                p.add(t + s * 0.25, 0.2, HAT_OPEN, 92, loose=0.003)
            elif ride:
                p.add(t + s * 0.25, 0.2, BELL if bell and on else RIDE, hv[0] if on else hv[1], loose=lo, feel=6)
            else:
                p.add(t + s * 0.25, 0.1, HAT, hv[0] if on else hv[1] if s % 2 == 0 else hv[1] - 18, loose=lo, feel=7)
    for s in kick:
        p.add(t + s * 0.25, 0.2, KICK, kv + (8 if s == 0 and not tight else 0), loose=0.002 if s == 0 or tight else 0.005, feel=3 if tight else 4)
    for s in snare:
        p.add(t + s * 0.25 + (late if s < 8 else late * 0.7), 0.2, SNARE, sv, loose=0.002 if tight else 0.004, feel=3)
    for s in stick:
        p.add(t + s * 0.25 + (late if s < 8 else late * 0.7), 0.2, STICK, 96, loose=0.003, feel=4)
    for s in tom:
        p.add(t + s * 0.25 + (late if s < 8 else late * 0.7), 0.3, FLOOR_TOM, 84, loose=0.003, feel=4)
    for s in ghost:
        p.add(t + s * 0.25, 0.1, SNARE, 28, loose=0.008, feel=5)


def bass_frame(song, sl, i):
    """For half-bar slot i: (root, fifth, seventh, octave-safe low seventh, the mode note under the next root, next root)."""
    b, half, r, q, pedal = sl[i]
    root = bass_note(song.pc(r if pedal is None else pedal))
    nb = sl[(i + 1) % len(sl)]
    nxt = bass_note(song.pc(nb[2] if nb[4] is None else nb[4]))
    under = song.below(nxt)
    if under < 28:
        under += 12
    if pedal is None:
        third, fifth, seventh = chord_tones(q)
    else:
        third, fifth, seventh = None, (7 if (root + 7) % 12 in song.scale else 6), 12
    return root, third, fifth, seventh, under, nxt


def pad(p, chart, song, low, high, vel, bars=None, lift=None, gap=0.1):
    """Held chords, one per chord of the chart, in the bars asked for (all by default). lift = beat of the last bar to let go on."""
    prev = None
    for b, row in enumerate(chart):
        if bars is not None and b % 4 not in bars:
            continue
        span = 4.0 / len(row)
        for i, (r, q, _) in enumerate(row):
            v = voicing(song.pc(r), q, prev, low=low, high=high)
            prev = v
            end = span - gap
            if lift is not None and b % 4 == 3 and i == len(row) - 1:
                end = lift - i * span
            for j, n in enumerate(v):
                p.add(b * 4.0 + i * span + j * 0.008, max(0.3, end), n, vel, loose=0.005, feel=4)


# ---------------------------------------------------------------- rock
# Straight eighths, big kit, the bass pumping under an organ. Three beat families; bar 4 of every sentence ends with a short fill.
def rock_drums(chart, song, seed=21):
    """Six rock feels (see FEELS['rock']['families']). The backbeat sits late by the amounts measured on classic rock records
    (beat two about 1.5 percent of a beat, beat four a little less; more on the laid-back feel)."""
    p = Part(seed)
    fam = song.fam
    for b in range(len(chart)):
        t, k = b * 4.0, b % 4
        fill = k == 3
        if fam == 0:                                                  # straight eight
            kit(p, t, kick=[0, 8, 10], snare=[4, 12, 14] if fill else [4, 12], bark=[10] if fill else [], hat=8, crash=k == 0, kv=108, sv=114, late=0.008)
        elif fam == 1:                                                # laid back: hat lifts off the backbeat, snare late
            kit(p, t, kick=[0, 7, 8, 10], snare=[4, 12, 14] if fill else [4, 12], lift=[4, 12], hat=8, crash=k == 0, kv=106, sv=112, late=0.022)
        elif fam == 2:                                                # kick heavy, with ghost notes and a hat bark
            kit(p, t, kick=[0, 3, 8, 10, 11], snare=[4, 12, 14] if fill else [4, 12], ghost=[] if fill else [7, 15], bark=[10] if fill else [2] if k == 1 else [], hat=8, crash=k == 0, kv=110, sv=116, late=0.012)
        elif fam == 3:                                                # tom groove: the floor tom keeps time instead of the hi-hat
            kit(p, t, kick=[0, 4, 8, 12], snare=[4, 12], hat=None, crash=k == 0, kv=104, sv=112, late=0.008)
            for e in range(8):
                if not (e in (2, 6)):
                    p.add(t + e * 0.5, 0.3, FLOOR_TOM, 92 if e % 2 == 0 else 76, loose=0.005, feel=5)
            if fill:
                p.add(t + 3.5, 0.2, SNARE, 108)
        elif fam == 4:                                                # half-time shuffle: written in eighths, swung to triplets by build()
            kit(p, t, kick=[0, 10] + ([14] if fill else []), snare=[8], hat=8, bark=[2] if k == 1 else [], crash=k == 0, kv=106, sv=116, hv=(92, 70))
            for beat in range(4):                                     # the ghost note on the middle of each triplet
                if not (beat == 2):
                    p.add(t + beat + 1 / 3, 0.1, SNARE, 26, loose=0.006, feel=5)
        else:                                                         # driving: four on the floor, hats opening on the "ands"
            kit(p, t, kick=[0, 4, 8, 12], snare=[4, 12, 14] if fill else [4, 12], bark=[2, 6, 10, 14] if k >= 2 and not fill else [14] if not fill else [10], hat=8, crash=k == 0, kv=108, sv=114, late=0.006)
        if fill and fam in (0, 1, 2, 5):
            p.add(t + 3.75, 0.2, KICK, 100)
    return p


def rock_bass(chart, song, seed=22):
    """Mostly eighth notes on the root with the fifth or octave turning it over and a step of the mode into the next chord.
    The laid-back feel leaves holes; the shuffle walks root, fifth, sixth; the tom groove sits on long notes."""
    p = Part(seed)
    sl = slots(chart)
    fam = song.fam
    for i, (b, half, r, q, pedal) in enumerate(sl):
        t = b * 4.0 + half * 2.0
        root, third, fifth, seventh, under, nxt = bass_frame(song, sl, i)
        turn = half == 1 or len(chart[b]) == 2
        if fam == 1:                                                  # root, a hole, the push, the fifth
            line = [(0.0, 0.9, root), (1.5, 0.45, root)] if not turn else [(0.0, 0.9, root + fifth), (1.0, 0.45, root), (1.5, 0.45, under if nxt != root else root)]
        elif fam == 3:
            line = [(0.0, 1.8, root)] if not turn else [(0.0, 1.3, root), (1.5, 0.45, under if nxt != root else root + fifth)]
        elif fam == 4:                                                # shuffle: root root fifth sixth, in swung eighths
            six = song.above(root + fifth)
            line = [(0.0, 0.45, root), (0.5, 0.4, root), (1.0, 0.45, root + fifth), (1.5, 0.4, six)] if not turn else [(0.0, 0.45, root + (seventh if seventh != fifth else 12)), (0.5, 0.4, six), (1.0, 0.45, root + fifth), (1.5, 0.4, under if nxt != root else root)]
        else:
            notes = [root, root, root, root]
            if turn:
                notes[2] = root + (12 if song.variant % 2 else fifth)
                if nxt != root:
                    notes[3] = under
            line = [(k * 0.5, 0.42, n) for k, n in enumerate(notes)]
        for beat, length, n in line:
            p.add(t + beat, length, n, 104 if beat == 0 else 92, loose=0.004, feel=5)
    return p


def rock_organ(chart, song, seed=23):
    p = Part(seed)
    pad(p, chart, song, 55, 72, 74, lift=3.4)
    return p


def rock_piano(chart, song, seed=24):
    """Rock and roll piano: the chord on one, pushed on the "and" of two, and again on four."""
    p = Part(seed)
    prev = None
    for b, row in enumerate(chart):
        t = b * 4.0
        for beat, length, vel in ((0.0, 0.9, 84), (1.5, 0.4, 72), (3.0, 0.7, 80)):
            r, q, _ = row[0] if beat < 2 or len(row) == 1 else row[1]
            v = voicing(song.pc(r), q, prev, low=60, high=79)
            prev = v
            for n in v:
                p.add(t + beat, length, n, vel, loose=0.006, feel=6)
    return p


# ---------------------------------------------------------------- metal
# Drums and bass only: the guitar is the player's. Three families: the gallop, the thrash "skank" beat, a half-time stomp.
METAL_STOMP = [0, 1, 3, 6, 7, 10, 13]                                 # the half-time feel's kick, which the bass doubles note for note


def metal_drums(chart, song, seed=31):
    """Heavy metal as it was up to about 1990 (Ryan's ruling: New Wave of British Heavy Metal, early thrash, a touch of
    Pantera, nothing later, so no blast beats). Five feels: the gallop, the thrash "skank", a half-time stomp, double kick,
    and the early heavy drive. Even strokes, tight to the grid."""
    p = Part(seed)
    fam = song.fam
    for b in range(len(chart)):
        t, k = b * 4.0, b % 4
        if fam == 0:                                                  # gallop: one long, two short on every beat; snare on two and four
            kick = [0, 2, 3, 6, 7, 8, 10, 11, 14, 15]
            if k == 3:
                kick = [0, 2, 3, 6, 7] + list(range(8, 16))           # both feet running into the turn
            kit(p, t, kick=kick, snare=[4, 12], hat=8, crash=k == 0, kv=116, sv=122, hv=(108, 92), tight=True)
        elif fam == 1:                                                # skank: kick and snare trading eighths under an eighth-note cymbal
            kit(p, t, kick=[0, 4, 8, 12] + ([14, 15] if k == 3 else []), snare=[2, 6, 10, 14] if k != 3 else [2, 6, 10], hat=8, ride=True, crash=k == 0, kv=116, sv=120, hv=(106, 94), tight=True)
        elif fam == 2:                                                # half-time stomp: snare on three only, quarter-note cymbal, a syncopated kick
            kit(p, t, kick=METAL_STOMP + ([14, 15] if k == 3 else []), snare=[8], hat=4, ride=True, bell=True, crash=k == 0, kv=118, sv=124, hv=(110, 100), tight=True)
        elif fam == 3:                                                # double kick: both feet in sixteenths the whole way, snare on two and four
            kit(p, t, kick=[x for x in range(16) if x not in (4, 12)], snare=[4, 12] + ([14] if k == 3 else []), hat=4, ride=True, bell=k >= 2, crash=k == 0, kv=114, sv=124, hv=(110, 100), tight=True)
        else:                                                         # the early heavy drive: eighth-note hats half open, kick pushing into three
            kit(p, t, kick=[0, 6, 8, 10] + ([15] if k == 3 else []), snare=[4, 12], bark=[2, 6, 10, 14] if k >= 2 else [], hat=8, crash=k == 0, kv=114, sv=120, hv=(106, 88), tight=True)
    return p


def metal_bass(chart, song, seed=32):
    """The bass is the low string of the riff: it plays the kick's rhythm on the root and leans into the next chord at the very end.
    Under the double kick it holds steady eighths, as a pick bassist would."""
    p = Part(seed)
    sl = slots(chart)
    fam = song.fam
    for i, (b, half, r, q, pedal) in enumerate(sl):
        t = b * 4.0 + half * 2.0
        root, third, fifth, seventh, under, nxt = bass_frame(song, sl, i)
        if fam == 0:
            steps = [0, 2, 3, 4, 6, 7]                                # the gallop, twice per half bar
        elif fam == 2:
            steps = [x - half * 8 for x in METAL_STOMP if half * 8 <= x < half * 8 + 8]   # in unison with the kick
        elif fam == 4:
            steps = [0, 2, 4, 6] if half == 0 else [0, 2, 4, 6, 7]    # eighths, with the push
        else:
            steps = [0, 2, 4, 6]                                      # straight eighths
        for k, s_ in enumerate(steps):
            n = root
            if s_ == steps[-1] and nxt != root and (half == 1 or len(chart[b]) == 2):
                n = under
            p.add(t + s_ * 0.25, 0.22, n, 112 if s_ == 0 else 104, loose=0.002, feel=3)
    return p


# ---------------------------------------------------------------- soul
# Laid back. A backbeat that sits a hair late, a bass that sings, electric piano, an organ and strings that only breathe in.
def soul_drums(chart, song, seed=41):
    """Three houses. Motown: the snare on all four beats, not hard, the kick talking in between. Stax: one and three on the kick,
    two and four fat and a little late, no fills. Hi: the hi-hat lifts off the backbeat and a floor tom lands with the snare."""
    p = Part(seed)
    fam = song.fam
    for b in range(len(chart)):
        t, k = b * 4.0, b % 4
        if fam == 0:
            kit(p, t, kick=[0, 6, 10], snare=[0, 4, 8, 12], hat=8, kv=96, sv=94, hv=(84, 62))
        elif fam == 1:
            kit(p, t, kick=[0, 8, 10], snare=[4, 12], hat=8, kv=98, sv=106, late=0.025, hv=(84, 62))
            if k == 3:
                p.add(t + 3.75, 0.1, SNARE, 60)                       # the only "fill": one pickup into the top
        else:
            kit(p, t, kick=[0, 7, 8], snare=[4, 12], tom=[4, 12], lift=[4, 12], hat=8, kv=94, sv=90, late=0.02, hv=(80, 60))
    return p


def soul_bass(chart, song, seed=42):
    """After James Jamerson's method, kept inside the mode: a chord tone on each strong beat, the central rhythm a long note and
    a soft short one (dotted eighth, sixteenth), the short one a neighbour note leaning into the next beat, and the line always
    arriving next door to the coming root. (Jamerson used chromatic passing notes too; here every passing note is a note of the mode.)"""
    p = Part(seed)
    sl = slots(chart)
    for i, (b, half, r, q, pedal) in enumerate(sl):
        t = b * 4.0 + half * 2.0
        root, third, fifth, seventh, under, nxt = bass_frame(song, sl, i)
        whole = len(chart[b]) == 1
        top = root + (third if third else fifth)
        if half == 0:
            targets = [root, root + fifth]
        elif whole:
            targets = [root + 12 if song.variant % 2 else top, under if nxt != root else root + fifth]
        else:
            targets = [root, under if nxt != root else root + fifth]
        after = bass_note(song.pc(sl[(i + 1) % len(sl)][2] if sl[(i + 1) % len(sl)][4] is None else sl[(i + 1) % len(sl)][4])) if half == 1 or not whole else (root + 12 if song.variant % 2 else top)
        for k, n in enumerate(targets):
            p.add(t + k, 0.70, n, 104 if (half == 0 and k == 0) else 90, loose=0.003, feel=4)
            to = targets[k + 1] if k + 1 < len(targets) else after
            lean = song.below(to) if n <= to else song.above(to)      # the soft sixteenth before the next beat
            if lean != n and 28 <= lean <= 55:
                p.add(t + k + 0.75, 0.2, lean, 58, loose=0.006, feel=5)
    return p


def soul_wurli(chart, song, seed=43):
    """Electric piano the Motown way: the chord laid down softly on one, then short clipped touches off the beat."""
    p = Part(seed)
    prev = None
    for b, row in enumerate(chart):
        t = b * 4.0
        for beat, length, vel in ((0.0, 1.0, 66), (1.5, 0.18, 62), (3.5, 0.18, 60)):
            r, q, _ = row[0] if beat < 2 or len(row) == 1 else row[1]
            v = voicing(song.pc(r), q, prev, low=55, high=72)
            prev = v
            for j, n in enumerate(v):
                p.add(t + beat + j * 0.008, length, n, vel, loose=0.006, feel=5)
    return p


def soul_organ(chart, song, seed=44):
    p = Part(seed)
    pad(p, chart, song, 64, 81, 64, bars=(2, 3), lift=3.5)
    return p


def soul_strings(chart, song, seed=45):
    """Strings up high, two notes only (the third and the seventh, or their stand-ins), from the second bar on."""
    p = Part(seed)
    prev = None
    for b, row in enumerate(chart):
        if b % 4 == 0:
            continue
        span = 4.0 / len(row)
        for i, (r, q, _) in enumerate(row):
            v = voicing(song.pc(r), q, prev, low=67, high=84)
            prev = v
            for n in v[1:]:
                p.add(b * 4.0 + i * span, span - 0.05, n, 62, loose=0.01, feel=4)
    return p


def soul_horns(chart, song, seed=46):
    """Horns answer once per sentence: two short hits in bar two, one held chord through the first half of bar four."""
    p = Part(seed)
    prev = None
    for b, row in enumerate(chart):
        t, k = b * 4.0, b % 4
        if k == 1:
            p.notes.append((t + 0.9, 0.08, HORN_STACCATO, 100))
            for s_, vel in ((6, 96), (8, 104)):
                r, q, _ = row[0] if s_ < 8 or len(row) == 1 else row[1]
                v = voicing(song.pc(r), q, prev, low=58, high=77)
                prev = v
                for n in v:
                    p.add(t + s_ * 0.25, 0.14, n, vel, loose=0.004, feel=4)
        elif k == 3:
            p.notes.append((t - 0.1 if t > 0.2 else t, 0.08, HORN_SUSTAIN, 100))
            r, q, _ = row[0]
            v = voicing(song.pc(r), q, prev, low=58, high=77)
            prev = v
            for n in v:
                p.add(t + 0.02, 1.9, n, 84, loose=0.004, feel=4)
    return p


# ---------------------------------------------------------------- jam band
# A long vamp kept alive: the cymbal moves from hi-hat to ride half way, the bass wanders through the mode, organ underneath, piano rolling.
def jam_drums(chart, song, seed=51):
    """Lightly swung and loose. The sentence grows: hi-hat for two bars, ride cymbal for two. Three families: the rolling one,
    a lope with ghost notes, and a half-time open feel (snare on three only) for the wide-open vamps."""
    p = Part(seed)
    fam = song.fam
    for b in range(len(chart)):
        t, k = b * 4.0, b % 4
        if fam == 0:
            kit(p, t, kick=[0, 6, 8] + ([14] if k == 3 else []), snare=[4, 12], ghost=[3, 11] if k >= 2 else [], hat=8, ride=k >= 2, bark=[14] if k == 1 else [], kv=98, sv=104, late=0.01, hv=(90, 66))
        elif fam == 1:
            kit(p, t, kick=[0, 8, 11] + ([14] if k == 3 else []), snare=[4, 12], ghost=[7, 15], hat=8, ride=k >= 2, kv=98, sv=104, late=0.01, hv=(90, 66))
        else:
            kit(p, t, kick=[0, 10] + ([6] if k % 2 else []), snare=[8], ghost=[15] if k == 3 else [], hat=8, ride=True, bell=k >= 2, kv=98, sv=106, hv=(88, 64))
    return p


def jam_bass(chart, song, seed=52):
    """The bass as a second melody: the root on one, then up or down the mode by step, turning at the fifth and arriving next door to the coming root."""
    p = Part(seed)
    sl = slots(chart)
    up = True
    for i, (b, half, r, q, pedal) in enumerate(sl):
        whole = len(chart[b]) == 1
        if whole and half == 1:
            continue
        t = b * 4.0 + half * 2.0
        root, third, fifth, seventh, under, nxt = bass_frame(song, sl, i if not whole else i + 1)
        root = bass_note(song.pc(r if pedal is None else pedal))
        if whole:
            if b % 4 == 2:                                            # third bar of the sentence: off the root, on the "ands" (Phil Lesh's way of opening a vamp up)
                top = root + (third if third else fifth)
                line = [(0.0, 0.45, top), (1.5, 0.45, song.above(top)), (2.5, 0.45, root + fifth), (3.0, 0.45, song.above(root + fifth)), (3.5, 0.45, under if nxt != root else root + fifth)]
            elif up:
                a = song.above(root)
                line = [(0.0, 0.9, root), (1.0, 0.45, a), (1.5, 0.45, song.above(a)), (2.0, 0.9, root + fifth), (3.0, 0.45, root + (seventh if seventh != fifth else 12)), (3.5, 0.45, under if nxt != root else root + fifth)]
            else:
                o = root + 12
                d = song.below(o)
                line = [(0.0, 0.9, o), (1.0, 0.45, d), (1.5, 0.45, song.below(d)), (2.0, 0.9, root + fifth), (3.0, 0.45, root + (third if third else fifth)), (3.5, 0.45, under if nxt != root else root)]
        else:
            line = [(0.0, 0.9, root), (1.0, 0.45, root + fifth), (1.5, 0.45, under if nxt != root else root + 12)]
        for beat, length, n in line:
            while n > 52:
                n -= 12
            p.add(t + beat, length, n, 100 if beat == 0 else 86, loose=0.006, feel=5)
        up = not up
    return p


def jam_organ(chart, song, seed=53):
    p = Part(seed)
    pad(p, chart, song, 55, 72, 68)
    return p


def jam_piano(chart, song, seed=54):
    """Piano rolling the chord in eighths, bottom to top and back, lighter in the first half of the sentence."""
    p = Part(seed)
    prev = None
    for b, row in enumerate(chart):
        t, k = b * 4.0, b % 4
        for e in range(8):
            r, q, _ = row[0] if e < 4 or len(row) == 1 else row[1]
            v = voicing(song.pc(r), q, prev, low=60, high=79)
            prev = v
            n = (v[0], v[1], v[-1], v[1], v[0], v[-1], v[1], v[-1])[e]
            if k < 2 and e in (1, 5):
                continue                                              # leave air early on
            p.add(t + e * 0.5, 0.48, n, 70 if e % 2 == 0 else 60, loose=0.008, feel=6)
    return p


# ---------------------------------------------------------------- blues
# Six blues feels (FEELS['blues']['families']). The shuffles are written in plain eighths and swung to triplets by build();
# the slow blues is written straight onto the triplet grid (three to a beat). Drums, upright bass, piano and organ.
def third_of(beat, partial):
    return beat + partial / 3.0


def blues_form(b, n):
    """How a blues chorus is shaped, for bar b of an n-bar chart: (cue, ride, fill).
    cue = a light crash on one (the arrival of the IV in bar 5, of the V in bar 9); ride = the cymbal hand moves to the ride
    (the last third of the form); fill = a short fill on the last beat (the bar before each new line, and the turnaround)."""
    if n >= 12:
        return b in (4, 8), b >= 8, b in (7, 11)
    if n == 8:
        return b == 4, b >= 4, b in (3, 7)
    return False, b % 4 >= 2, b % 4 == 3


def blues_drums(chart, song, seed=61):
    """Seven blues feels. The grids for the shuffle, the slow blues and the half-time shuffle follow published ones
    (cymbal on the first and last of each triplet; snare on two and four; kick on one and three). The backbeat sits a few
    milliseconds late. Fills are one beat long and end clean, so the chart comes round to a plain "one"."""
    p = Part(seed)
    fam = song.fam
    n = len(chart)
    for b in range(n):
        t = b * 4.0
        cue, ride, fill = blues_form(b, n)
        if fam in (0, 1, 6):
            # Chicago double shuffle (0): both hands shuffle, the snare hand whispering under its own backbeat.
            # Texas shuffle (1): the bass drum on all four, rimshot backbeats, the snare ghosting the last of each triplet.
            # Flat tire (6): the snare on the last of every triplet, the kick on the beats: a shuffle turned inside out.
            kit(p, t, kick=[0, 4, 8, 12] if fam == 1 else [0, 4, 8, 12] if fam == 6 else [0, 8], snare=[] if fam == 6 else [4, 12], hat=8, ride=ride, crash=cue,
                kv=92 if fam == 6 else 100 if fam == 1 else 96, sv=118 if fam == 1 else 108, late=0.016, hv=(94, 70))
            for beat in range(4):
                last_beat = fill and beat == 3
                if fam == 6:
                    p.add(t + beat + 0.5, 0.15, SNARE, 104 if beat in (1, 3) else 92, loose=0.004, feel=4)
                elif not last_beat:
                    p.add(t + beat + 0.5, 0.1, SNARE, 30, loose=0.006, feel=5)
                    if fam == 0 and beat in (0, 2):
                        p.add(t + beat, 0.1, SNARE, 28, loose=0.006, feel=5)
            if fill and fam != 6:
                for part, vel in ((0, 96), (1, 84), (2, 104)):
                    p.add(t + third_of(3, part), 0.15, SNARE, vel, loose=0.004, feel=4)
        elif fam == 2:                                                # slow blues in 12/8: the cymbal plays every triplet
            for beat in range(4):
                for part in range(3):
                    if cue and beat == 0 and part == 0:
                        p.add(t, 0.5, CRASH, 88, loose=0.003, feel=4)
                        continue
                    p.add(t + third_of(beat, part), 0.2, RIDE if ride else HAT, (92 if beat % 2 == 0 else 84) if part == 0 else 56, loose=0.006, feel=6)
            p.add(t + 0.0, 0.3, KICK, 100, loose=0.003)
            p.add(t + 2.0, 0.3, KICK, 90)
            p.add(t + third_of(2, 2), 0.2, KICK, 64)                  # the soft one on the last triplet of three
            for beat in (1, 3):
                if fill and beat == 3:
                    continue
                p.add(t + beat + 0.012, 0.3, SNARE, 108, loose=0.004, feel=4)
            if fill:
                for part, vel in ((0, 100), (1, 78), (2, 96)):
                    p.add(t + third_of(3, part), 0.15, SNARE, vel, loose=0.004, feel=4)
        elif fam == 3:                                                # straight-eighth boogie
            kit(p, t, kick=[0, 8, 10] + ([15] if fill else []), snare=[4, 12, 14] if fill else [4, 12], hat=8, ride=ride, crash=cue, bark=[14] if not fill and b % 4 == 1 else [], kv=104, sv=112, late=0.01, hv=(94, 72))
        elif fam == 4:                                                # rhumba blues: kick on the three-side with the bass, a rim click, toms answering like congas
            kit(p, t, kick=[0, 6, 12], stick=[4], hat=8, ride=True, crash=cue, kv=98, hv=(84, 64))
            p.add(t + 3.0, 0.3, FLOOR_TOM, 88, loose=0.004, feel=4)
            p.add(t + 3.5, 0.3, FLOOR_TOM - 2 if fill else FLOOR_TOM, 80, loose=0.004, feel=4)
        else:                                                         # half-time shuffle: backbeat on three, ghosts in the middle of the triplets, kick on one and the very end
            kit(p, t, kick=[0, 14], snare=[8], hat=8, ride=ride, crash=cue, kv=102, sv=114, late=0.012, hv=(92, 68))
            for beat in (0, 1, 3):
                p.add(t + beat + 1 / 3, 0.1, SNARE, 26, loose=0.006, feel=5)
    return p


def blues_bass(chart, song, seed=62):
    """The boogie line: root, third, fifth, sixth going up, and back down from the seventh, a note to each beat (doubled in
    the shuffles). The sixth is the note of the mode above the chord's fifth, so the line never leaves the mode.
    Slow blues: roots and fifths, with a pickup on the last triplet before each strong beat."""
    p = Part(seed)
    sl = slots(chart)
    fam = song.fam
    going_up = True
    for i, (b, half, r, q, pedal) in enumerate(sl):
        whole = len(chart[b]) == 1
        if whole and half == 1:
            continue
        t = b * 4.0 + half * 2.0
        root, third, fifth, seventh, under, _ = bass_frame(song, sl, i)
        nxt_i = (i + (2 if whole else 1)) % len(sl)
        nb = sl[nxt_i]
        nxt = bass_note(song.pc(nb[2] if nb[4] is None else nb[4]))
        under = song.below(nxt)
        if under < 28:
            under += 12
        mid = root + (third if third else fifth)
        six = song.above(root + fifth)
        sev = root + (seventh if seventh != fifth else 12)
        if fam == 2:                                                  # slow blues
            if whole:
                line = [(0.0, 0.9, root, 100), (third_of(1, 2), 0.3, song.below(root + fifth), 64), (2.0, 0.9, root + fifth, 90), (third_of(3, 2), 0.3, under if nxt != root else song.below(root + 12), 70)]
            else:
                line = [(0.0, 0.9, root, 98), (third_of(1, 2), 0.3, under if nxt != root else root + fifth, 70)]
            for beat, length, nn, vel in line:
                p.add(t + beat, length, nn, vel, loose=0.008, feel=5)
            continue
        if whole:
            walk = [root, mid, root + fifth, six] if going_up else [sev, six, root + fifth, mid]
            if nxt != root:
                walk[3] = under if abs(under - walk[2]) <= 7 else under + 12 if under + 12 <= 55 else under
            if not going_up and walk[0] > 52:
                walk = [x - 12 for x in walk]
        else:
            walk = [root, under if nxt != root else root + fifth]
        going_up = not going_up if whole else going_up
        for kbeat, nn in enumerate(walk):
            while nn > 55:
                nn -= 12
            if fam in (0, 1, 5, 6):                                   # shuffles: each note twice, long-short
                p.add(t + kbeat, 0.5, nn, 100 if kbeat == 0 else 90, loose=0.006, feel=5)
                p.add(t + kbeat + 0.5, 0.3, nn, 72, loose=0.008, feel=5)
            elif fam == 4:                                            # rhumba: root, fifth, octave with the kick
                pass
            else:
                p.add(t + kbeat, 0.5, nn, 100 if kbeat == 0 else 90, loose=0.006, feel=5)
                p.add(t + kbeat + 0.5, 0.4, nn, 80, loose=0.006, feel=5)
        if fam == 4:
            for beat, nn, vel in ((0.0, root, 102), (1.5, root + fifth, 88), (3.0, root + 12 if root + 12 <= 52 else root, 92)) if whole else ((0.0, root, 100), (1.5, under if nxt != root else root + fifth, 86)):
                p.add(t + beat, 0.9, nn, vel, loose=0.006, feel=5)
    return p


def blues_piano(chart, song, seed=63):
    """Blues piano that stays out of the guitar's way: chords off the beat in the shuffles, soft triplet chords in the slow blues,
    and a small fill in the gap at the end of each four-bar line (a roll down the chord from its top note)."""
    p = Part(seed)
    fam = song.fam
    prev = None
    for b, row in enumerate(chart):
        t, k = b * 4.0, b % 4
        for half in (0, 1):
            r, q, _ = row[min(half, len(row) - 1)]
            v = voicing(song.pc(r), q, prev, low=57, high=76)
            prev = v
            base = t + half * 2.0
            if fam == 2:
                for beat in range(2):
                    for part in range(3):
                        if k == 3 and half == 1 and beat == 1:
                            continue
                        for nn in v:
                            p.add(base + third_of(beat, part), 0.28, nn, 62 if part == 0 else 50, loose=0.008, feel=5)
            elif fam == 4:
                for beat, vel in ((0.0, 72), (0.75, 60), (1.5, 68)):
                    for nn in v:
                        p.add(base + beat, 0.3, nn, vel, loose=0.006, feel=5)
            else:
                for beat, length, vel in ((0.5, 0.3, 66), (1.5, 0.3, 70)):      # the "ands": the piano answers the beat
                    if k == 3 and half == 1 and beat == 1.5:
                        continue
                    for nn in v:
                        p.add(base + beat, length, nn, vel, loose=0.006, feel=5)
        if k == 3:                                                    # the fill in the gap
            r, q, _ = row[-1]
            v = voicing(song.pc(r), q, prev, low=64, high=84)
            steps = [v[-1], song.below(v[-1]), v[1] if len(v) > 2 else v[0]]
            for j, nn in enumerate(steps):
                p.add(t + (third_of(3, j) if fam in (0, 1, 2, 5, 6) else 3.0 + j * 0.25), 0.3, nn, 78 - j * 6, loose=0.008, feel=5)
    return p


def blues_organ(chart, song, seed=64):
    p = Part(seed)
    pad(p, chart, song, 60, 77, 58, bars=(2, 3) if len(chart) <= 4 else None, lift=3.4)
    return p


def swing(notes, amount, unit):
    """Push the off-beat late. unit 0.5 swings sixteenths (funk), unit 1.0 swings eighths (jazz).
    0.5 = straight, 0.54 = loose, 0.66 = triplets."""
    late = (amount - 0.5) * unit
    out = []
    for s, l, n, v in notes:
        frac = s % unit
        out.append((s + late if abs(frac - unit / 2) < unit * 0.1 else s, l, n, v))
    return out


STRAIGHT = (0.5, 0.5)
SHUFFLE = (2 / 3, 1.0)                                               # eighths swung all the way to triplets

FEELS = {
    'funk': {'tempo': 100, 'swing': (0.54, 0.5),                      # early funk measures 0.52 to 0.57 on sixteenths
             'parts': {'drums': funk_drums, 'bass': funk_bass, 'clav': funk_clav, 'horns': funk_horns, 'rhodes': funk_rhodes, 'organ': funk_organ}},
    'jazz': {'tempo': 132, 'swing': (0.64, 1.0),                      # a medium swing, a little short of full triplets
             'parts': {'drums': jazz_drums, 'bass': jazz_bass, 'piano': jazz_piano}},
    'rock': {'tempo': 116, 'swing': STRAIGHT,
             'families': [{'name': 'straight eight', 'tempo': 116}, {'name': 'laid back', 'tempo': 104}, {'name': 'kick heavy', 'tempo': 112},
                          {'name': 'tom groove', 'tempo': 120}, {'name': 'half-time shuffle', 'tempo': 92, 'swing': SHUFFLE}, {'name': 'driving', 'tempo': 126}],
             'parts': {'drums': rock_drums, 'bass': rock_bass, 'organ': rock_organ, 'piano': rock_piano}},
    'metal': {'tempo': 150, 'swing': STRAIGHT,
              'families': [{'name': 'gallop', 'tempo': 152}, {'name': 'thrash', 'tempo': 176}, {'name': 'half-time stomp', 'tempo': 116},
                           {'name': 'double kick', 'tempo': 160}, {'name': 'heavy drive', 'tempo': 132}],
              'parts': {'drums': metal_drums, 'bass': metal_bass}},
    'soul': {'tempo': 88, 'swing': (0.55, 0.5),
             'families': [{'name': 'Motown'}, {'name': 'Stax'}, {'name': 'Hi'}],
             'parts': {'drums': soul_drums, 'bass': soul_bass, 'wurli': soul_wurli, 'organ': soul_organ, 'strings': soul_strings, 'horns': soul_horns}},
    'jamband': {'tempo': 100, 'swing': (0.56, 0.5),                   # "very lightly swung sixteenths", as measured on a Grateful Dead passage
                'families': [{'name': 'rolling'}, {'name': 'lope'}, {'name': 'half-time'}],
                'parts': {'drums': jam_drums, 'bass': jam_bass, 'organ': jam_organ, 'piano': jam_piano}},
    'blues': {'tempo': 116, 'swing': SHUFFLE,
              'families': [{'name': 'Chicago shuffle', 'tempo': 108}, {'name': 'Texas shuffle', 'tempo': 126}, {'name': 'slow blues', 'tempo': 60, 'swing': STRAIGHT},
                           {'name': 'boogie', 'tempo': 124, 'swing': STRAIGHT}, {'name': 'rhumba', 'tempo': 110, 'swing': STRAIGHT}, {'name': 'half-time shuffle', 'tempo': 86},
                           {'name': 'flat tire', 'tempo': 132}],
              'parts': {'drums': blues_drums, 'bass': blues_bass, 'piano': blues_piano, 'organ': blues_organ}},
}


def family(feel, variant):
    """Which of a feel's families a chart gets (from its own number), with that family's tempo and swing."""
    f = FEELS[feel]
    fams = f.get('families') or [{}]
    i = variant % len(fams)
    return {'index': i, 'name': fams[i].get('name', ''), 'tempo': fams[i].get('tempo', f['tempo']), 'swing': fams[i].get('swing', f['swing'])}


def build(feel, bars, key_pc, passes=2, mode_semis=None, variant=0):
    """The parts for a chart played `passes` times in a row. Returns (tempo, beats_per_pass, {name: [(beat, length, note, vel)]})."""
    f = FEELS[feel]
    fam = family(feel, variant)
    chart = parse(bars)
    song = Song(key_pc, mode_semis or DORIAN, variant)
    song.fam = fam['index']
    beats = len(chart) * 4.0
    parts = {}
    for name, fn in f['parts'].items():
        once = swing(fn(chart, song).notes, *fam['swing'])
        once = [(s if s < beats else s - beats, l, n, v) for (s, l, n, v) in once]   # a note pushed past the last bar line belongs to the top of the chart
        notes = []
        for k in range(passes):
            notes += [(s + k * beats, l, n, v) for (s, l, n, v) in once]             # every pass is the same performance, so the bounce loops cleanly
        parts[name] = sorted(notes)
    return fam['tempo'], beats, parts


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
    for feel, bars, name in (('funk', '1:m7 | 4:9 | 1:m7 | 4:9', 'funk_A-dorian_two-chord'), ('jazz', '1:m9 | 1:m9 | 4:13 | 4:13', 'jazz_A-dorian_vamp'), ('blues', '1:m7 | 4:9 | 1:m7 | 4:9', 'blues_A-dorian_vamp')):
        tempo, beats, parts = build(feel, bars, 9, passes=1)
        write_mid(os.path.join(out, name + '.mid'), parts, tempo)
        print(name, tempo, 'bpm', {k: len(v) for k, v in parts.items()})

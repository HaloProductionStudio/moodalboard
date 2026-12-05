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


def jb_drums(chart, song, seed=1):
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


def jb_bass(chart, song, seed=2):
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


def jb_clav(chart, song, seed=3):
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


def jb_horns(chart, song, seed=4):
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


def jb_rhodes(chart, song, seed=5):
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


def jb_organ(chart, song, seed=6):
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

SWING, TWO_FEEL, MODAL, BOSSA, JBALLAD, JAZZ_FUNK, UP = range(7)     # the jazz families, from ../RESEARCH-jazz-gypsy-latin.md
BOSSA_CLAVE = ((0, 6, 12), (4, 10))                                   # the rim figure over two bars: son clave with its last stroke an eighth late


def jazz_drums(chart, song, seed=11):
    """Swing time on the ride with the hi-hat shut on two and four and the bass drum feathered; the modal feel pushes the
    ride forward; the two-feel and the ballad play it softer; the bossa is a rim figure over two bars with a soft
    steady hat; the jazz-funk feel is a backbeat in sixteenths with ghost notes."""
    p = Part(seed)
    fam = song.fam
    for b in range(len(chart)):
        t, k = b * 4.0, b % 4
        if fam == BOSSA:
            for e in range(8):
                p.add(t + e * 0.5, 0.1, HAT, 50 if e % 2 == 0 else 38, loose=0.005, feel=5)
            for st in BOSSA_CLAVE[b % 2]:
                p.add(t + st * 0.25, 0.15, STICK, 84, loose=0.004, feel=4)
            for beat, vel in ((0.0, 50), (1.5, 36), (2.0, 46), (3.5, 36)):         # a soft heartbeat, well under the rim
                p.add(t + beat, 0.2, KICK, vel, loose=0.004, feel=4)
            continue
        if fam == JAZZ_FUNK:
            kit(p, t, kick=[0, 6, 10] if k % 2 == 0 else [0, 3, 10], snare=[4, 12], ghost=[7, 9, 15], hat=16, bark=[14] if k == 3 else [], kv=98, sv=104, hv=(84, 60))
            continue
        soft = 0.72 if fam in (TWO_FEEL, JBALLAD) else 1.0
        push = 8 if fam == MODAL else 0
        for beat, vel in ((0, 90), (1, 108), (2, 88), (3, 108)):      # the ride: all four, two and four leaned on
            p.add(t + beat, 0.3, RIDE, int((vel + push) * soft), loose=0.006, feel=6)
        for beat in (1.5, 3.5):                                       # the skip notes that make it "ding, ding-a-ding"
            p.add(t + beat, 0.2, RIDE, int((76 + push) * soft), loose=0.008, feel=6)
        for beat in (1, 3):                                           # hi-hat shut with the foot on two and four
            p.add(t + beat, 0.1, HAT_FOOT, int(92 * soft), loose=0.004, feel=4)
        for beat in range(4):                                         # the bass drum "feathered": felt, not heard
            if not (fam == MODAL and k == 3 and beat == 3):
                p.add(t + beat, 0.1, KICK, 24, loose=0.006, feel=4)
        if fam in (TWO_FEEL, JBALLAD):
            continue
        if k == 1:                                                    # a little left-hand conversation on the snare
            p.add(t + 2.5, 0.1, SNARE, 40, loose=0.01, feel=6)
        elif k == 3:
            p.add(t + 1.5, 0.1, SNARE, 36, loose=0.01, feel=6)
            p.add(t + 3.5, 0.1, SNARE, 62, loose=0.008, feel=5)
            if fam == MODAL:
                p.add(t + 3.0, 0.2, KICK, 84, loose=0.006, feel=4)    # a "bomb" under the turn
    return p


def _jazz_lines(chart, song, seed, electric):
    """The bass for the feels that do not walk. Two-feel and ballad: half notes, root then fifth. Modal: a one-bar figure
    repeated (root, fifth, octave), leaning into a new chord. Bossa: root and fifth, each arriving an eighth early.
    Jazz-funk (electric): a sixteenth-note figure with the seventh in it."""
    p = Part(seed)
    fam = song.fam
    sl = slots(chart)
    for i, (b, half, r, q, pedal) in enumerate(sl):
        whole = len(chart[b]) == 1
        if whole and half == 1:
            continue
        t = b * 4.0 + half * 2.0
        root, third, fifth, seventh, under, _ = bass_frame(song, sl, i)
        nb = sl[(i + (2 if whole else 1)) % len(sl)]
        nxt = bass_note(song.pc(nb[2] if nb[4] is None else nb[4]))
        change = nxt != root
        step = walk_into(song, nxt, 1)[0]
        fif, sev = root + fifth, root + (seventh if seventh != fifth else 12)
        if not whole:
            line = [(0.0, 0.9, root, 96), (1.0, 0.9, step if change else fif, 84)]
        elif fam in (TWO_FEEL, JBALLAD):
            line = [(0.0, 1.9, root, 96), (2.0, 1.4 if change else 1.9, fif, 86)] + ([(3.5, 0.45, step, 76)] if change and fam == TWO_FEEL else [])
        elif fam == MODAL:
            line = [(0.0, 1.4, root, 98), (1.5, 0.45, fif, 82), (2.0, 0.9, root + 12 if root + 12 <= 50 else sev - 12 if sev - 12 >= 28 else fif, 90), (3.0, 0.9, step if change else fif, 84)]
        elif fam == BOSSA:
            line = [(0.0, 1.4, root, 96), (1.5, 0.45, fif, 80), (2.0, 1.4, fif, 90), (3.5, 0.45, nxt if change else root, 80)]
        else:
            line = [(0.0, 0.7, root, 102), (0.75, 0.2, root, 78), (1.5, 0.4, sev, 84), (2.0, 0.45, root, 96), (2.5, 0.4, fif, 84), (3.5, 0.4, step if change else fif, 80)]
        for beat, length, nn, vel in line:
            p.add(t + beat, length, nn if nn <= 55 else nn - 12, vel, loose=0.006, feel=5)
    return p


def jazz_ebass(chart, song, seed=14):
    return _jazz_lines(chart, song, seed, True) if song.fam == JAZZ_FUNK else Part(seed)


def quartal(song, root_pc, low=55):
    """Three notes of the mode stacked in fourths from the chord's root (the modal piano sound)."""
    a_ = low + (root_pc - low) % 12
    out = [a_]
    for _ in range(2):
        x = out[-1]
        for _ in range(3):
            x = song.above(x)
        out.append(x)
    return out


def jazz_rhodes(chart, song, seed=15):
    """Jazz-funk: the electric piano lays the chord down on one and answers twice, short."""
    p = Part(seed)
    if song.fam == JAZZ_FUNK:
        _touches(p, chart, song, ((0.0, 1.2, 70), (1.75, 0.2, 62), (3.5, 0.2, 64)), 55, 72)
    return p


def jazz_bass(chart, song, seed=12):
    """Walking bass: a note on every beat. Beat one is the root; the middle of the bar climbs or falls through the chord;
    the last beat is the note of the mode next door to the root that is coming, so the line leans into every change."""
    if song.fam == JAZZ_FUNK:
        return Part(seed)                                             # the electric bass has this one
    if song.fam in (TWO_FEEL, MODAL, BOSSA, JBALLAD):
        return _jazz_lines(chart, song, seed, False)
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
    fam = song.fam
    p = Part(seed)
    if fam == JAZZ_FUNK:
        return p
    if fam == TWO_FEEL:                                               # the Charleston: one, and the "and" of two
        _touches(p, chart, song, ((0.0, 0.5, 70), (1.5, 0.4, 64)), 55, 72)
        return p
    if fam == JBALLAD:                                                # long chords, a soft second touch
        _touches(p, chart, song, ((0.0, 1.9, 60), (2.5, 1.1, 50)), 55, 72)
        return p
    if fam == BOSSA:                                                  # the guitar's pattern on the piano: a two-bar syncopation
        _touches(p, chart, song, ((0.0, 0.4, 66), (1.0, 0.4, 60), (2.5, 0.4, 62)), 55, 72, only=(0, 2))
        _touches(p, chart, song, ((0.5, 0.4, 62), (1.5, 0.4, 60), (3.0, 0.4, 64)), 55, 72, only=(1, 3))
        return p
    if fam == MODAL:                                                  # fourths stacked from the mode, placed around the beat, a different place each bar
        for b, row in enumerate(chart):
            for beat, length, vel in (((0.0, 0.5, 72), (1.5, 0.4, 66)), ((1.0, 0.4, 64), (2.5, 0.5, 68)), ((0.0, 0.5, 70), (2.5, 0.4, 64)), ((1.5, 0.4, 66), (3.0, 0.6, 70)))[b % 4]:
                r, q, _ = row[0] if beat < 2 or len(row) == 1 else row[1]
                for nn in quartal(song, song.pc(r)):
                    p.add(b * 4.0 + beat, length, nn, vel, loose=0.008, feel=6)
        return p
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
        p.notes = [n for n in p.notes if not n[0] < 0.2]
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
# Hard classic rock (Ryan's ruling 2026-12-04: late-70s muscle rock and 80s hard rock; tight overdriven guitars, warm bass,
# live acoustic drums; no keyboards). Six feels, from ../RESEARCH-rock-metal.md. The three 70s feels use the 70s kit and one
# rhythm guitar on the left, leaving the right side open for the player (the two-guitar band with one guitarist missing);
# the three 80s feels use the 80s kit with a plate on it and the rhythm guitar doubled left and right.
ROCK_80S = (2, 3, 5)


def power(song, r, q, low=40, high=51, full=True):
    """A rock guitar chord low on the neck: root, fifth, octave, and the chord's third on top when it has one."""
    root = bass_note(song.pc(r), low=low, high=high)
    third, fifth, _ = chord_tones(q)
    notes = [root, root + fifth, root + 12]
    if full and third in (3, 4):
        notes.append(root + 12 + third)
    return notes


def _rock_drums(chart, song, seed, eighties):
    p = Part(seed)
    fam = song.fam
    if (fam in ROCK_80S) != eighties:
        return p
    for b in range(len(chart)):
        t, k = b * 4.0, b % 4
        fill = k == 3
        if fam == 0:                                                  # muscle rock: straight, hard, almost no fills
            kit(p, t, kick=[0, 8, 10], snare=[4, 12, 14] if fill else [4, 12], bark=[10] if fill else [], hat=8, crash=k == 0, kv=108, sv=114, late=0.008)
        elif fam == 1:                                                # boogie shuffle: written in eighths, swung to triplets by build()
            kit(p, t, kick=[0, 8] + ([14] if fill else []), snare=[4, 12], hat=8, crash=k == 0, kv=106, sv=114, late=0.008, hv=(96, 72))
        elif fam == 2:                                                # arena: the crash-ride in quarters, kick pushing into three
            kit(p, t, kick=[0, 8, 10], snare=[4, 12, 14] if fill else [4, 12], hat=4, ride=True, crash=k == 0, kv=110, sv=118, late=0.006, hv=(104, 104))
        elif fam == 3:                                                # four on the floor, the hat opening at the end of the bar
            kit(p, t, kick=[0, 4, 8, 12], snare=[4, 12, 14] if fill else [4, 12], bark=[10] if fill else [14], hat=8, crash=k == 0, kv=108, sv=116, late=0.006)
        elif fam == 4:                                                # slow burn: the hat lifts off the backbeat, the snare sits late
            kit(p, t, kick=[0, 7, 8, 10], snare=[4, 12, 14] if fill else [4, 12], lift=[4, 12], hat=8, crash=k == 0, kv=106, sv=112, late=0.022)
        else:                                                         # driving eighths
            kit(p, t, kick=[0, 6, 8] if k % 2 else [0, 8, 10], snare=[4, 12, 13, 14, 15] if fill else [4, 12], hat=8, crash=k == 0, kv=110, sv=116, late=0.006)
        if fill and fam != 1:
            p.add(t + 3.75, 0.2, KICK, 100)
    return p


def rock_drums(chart, song, seed=21):
    return _rock_drums(chart, song, seed, False)


def rock_drums80(chart, song, seed=21):
    return _rock_drums(chart, song, seed, True)


def rock_bass(chart, song, seed=22):
    """The framework: picked eighth notes on the root, the fifth or octave turning the bar over, a step of the mode into the
    next chord. The shuffle walks root, fifth, sixth; the slow burn leaves holes."""
    p = Part(seed)
    sl = slots(chart)
    fam = song.fam
    for i, (b, half, r, q, pedal) in enumerate(sl):
        t = b * 4.0 + half * 2.0
        root, third, fifth, seventh, under, nxt = bass_frame(song, sl, i)
        two = len(chart[b]) == 2
        turn = half == 1 and not two
        if two:                                                       # two chords in the bar: each one starts on its own root
            short = 0.3 if fam == 1 else 0.42
            line = [(0.0, 0.42, root), (0.5, short, root), (1.0, 0.42, root), (1.5, short, under if nxt != root else root)]
        elif fam == 4:
            line = [(0.0, 0.9, root), (1.5, 0.45, root)] if not turn else [(0.0, 0.9, root + fifth), (1.0, 0.45, root), (1.5, 0.45, under if nxt != root else root)]
        elif fam == 1:
            six = song.above(root + fifth)
            line = [(0.0, 0.45, root), (0.5, 0.3, root), (1.0, 0.45, root + fifth), (1.5, 0.3, six)] if not turn else [(0.0, 0.45, root + (seventh if seventh != fifth else 12)), (0.5, 0.3, six), (1.0, 0.45, root + fifth), (1.5, 0.3, under if nxt != root else root)]
        else:
            notes = [root, root, root, root]
            if turn:
                notes[2] = root + (12 if song.variant // 6 % 2 else fifth)
                if nxt != root:
                    notes[3] = under
            line = [(j * 0.5, 0.42, nn) for j, nn in enumerate(notes)]
        for beat, length, nn in line:
            p.add(t + beat, length, nn, 104 if beat == 0 else 92, loose=0.004, feel=5)
    return p


def _rock_gtr(chart, song, seed, second):
    """Overdriven rhythm guitar. Open, ringing chords with air between them in the 70s feels; the boogie shuffle rocks
    between the fifth and the mode's note above it; the 80s feels palm-mute the root between chord accents."""
    p = Part(seed)
    fam = song.fam
    if second and fam not in ROCK_80S:
        return p
    sl = slots(chart)

    def chord(t, length, notes, vel):
        strum(p, t, notes, vel, length=length, spread=0.007)

    for i, (b, half, r, q, pedal) in enumerate(sl):
        t, k = b * 4.0 + half * 2.0, b % 4
        full = power(song, r, q)
        five = full[:2]
        root = full[0]
        if fam == 0:
            if k == 3 and half == 1:
                for beat in (0.0, 1.0, 1.5):
                    chord(t + beat, 0.45, full, 104)
            else:
                chord(t, 1.3 if half == 0 else 1.2, full, 108 if half == 0 else 102)
                chord(t + 1.5, 0.4, full, 92)
        elif fam == 1:
            six = song.above(root + chord_tones(q)[1])
            for j in range(4):
                chord(t + j * 0.5, 0.42 if j % 2 == 0 else 0.3, [root, six] if j == 2 else five, 100 if j % 2 == 0 else 86)
        elif fam == 2:
            for j in range(4):
                e = half * 4 + j
                if e in (0, 3, 6):
                    chord(t + j * 0.5, 0.45, full, 108)
                else:
                    p.add(t + j * 0.5, 0.16, root, 90, loose=0.003, feel=4)
        elif fam == 3:
            if half == 0:
                chord(t, 1.8, full, 108)
            else:
                for beat, length, vel in ((0.0, 0.4, 96), (0.5, 0.4, 92), (1.0, 0.9, 104)):
                    chord(t + beat, length, full, vel)
        elif fam == 4:
            chord(t, 1.9 if half == 0 else 1.4, full, 104 if half == 0 else 96)
            if half == 1:
                chord(t + 1.5, 0.45, five, 88)
        else:
            for j in range(4):
                chord(t + j * 0.5, 0.42, full if half == 0 and j == 0 else five, 106 if j % 2 == 0 else 92)
    return p


def rock_gtr(chart, song, seed=25):
    return _rock_gtr(chart, song, seed, False)


def rock_gtr2(chart, song, seed=26):
    return _rock_gtr(chart, song, seed, True)


# ---------------------------------------------------------------- metal
# Drums, bass and two rhythm guitars (the riff doubled left and right; leads are the player's). Five feels.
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


def _metal_gtr(chart, song, seed):
    """The riff: palm-muted notes on the low root with power-chord accents, in the rhythm the feet are playing.
    Two guitars play it, one each side: two separate performances, never one copied."""
    p = Part(seed)
    sl = slots(chart)
    fam = song.fam
    for i, (b, half, r, q, pedal) in enumerate(sl):
        t = b * 4.0 + half * 2.0
        five = power(song, r, q, full=False)
        root = five[0]

        def hit(when, length, loud=True):
            for nn in (five if loud else [root]):
                p.add(t + when, length, nn, 112 if loud else 98, loose=0.003, feel=3)

        if fam == 0:                                                  # gallop: one long, two short
            for beat in range(2):
                hit(beat, 0.4, beat == 0)
                hit(beat + 0.5, 0.16, False)
                hit(beat + 0.75, 0.16, False)
        elif fam == 1:                                                # thrash: sixteenths on the low string, chords landing three-three-two
            for st in range(8):
                loud = half * 8 + st in (0, 6, 12)
                hit(st * 0.25, 0.22 if loud else 0.14, loud)
        elif fam == 2:                                                # half-time stomp: in unison with the kick
            for st in [x - half * 8 for x in METAL_STOMP if half * 8 <= x < half * 8 + 8]:
                hit(st * 0.25, 0.22, True)
        elif fam == 3:                                                # double kick: big chords held over the feet, the string chugging into the turn
            if half == 0:
                hit(0.0, 1.9)
            else:
                hit(0.0, 0.9)
                for st in range(4):
                    hit(1.0 + st * 0.25, 0.14, False)
        else:                                                         # the early heavy drive: downpicked eighths
            for j in range(4):
                hit(j * 0.5, 0.42, True)
    return p


def metal_gtr(chart, song, seed=33):
    return _metal_gtr(chart, song, seed)


def metal_gtr2(chart, song, seed=34):
    return _metal_gtr(chart, song, seed)


# ---------------------------------------------------------------- soul
# Six houses (FEELS['soul']['families']), from ../RESEARCH-soul.md: Motown, Stax, Muscle Shoals, Hi, Philadelphia, and the
# 12/8 ballad the southern studios cut. What separates the houses is mostly who is in the room, so every part writer
# returns nothing for the houses it does not belong to (FEELS['soul']['sits_out']).
MOTOWN, STAX, SHOALS, HI, PHILLY, BALLAD = range(6)
TAMB = 58                                                             # one tambourine sample spread over the keyboard; this key is a tight, bright hit
CONGA_OPEN, CONGA_LOW, CONGA_MUTE, CONGA_SLAP = 66, 54, 61, 67        # Cuba "Conga Set", found with probe.py: open tone, the low drum's open tone, a muted touch, a slap


def soul_drums(chart, song, seed=41):
    """Motown: the snare on all four beats, the kick talking in between, a pickup hit to launch each new line.
    Stax: kick on one and three, a fat backbeat, the hi-hat barely there, no fills. Muscle Shoals: plain time, nothing
    busy. Hi: a hard dry kick, a soft backbeat with a tom under it, the hat lifting off two and four. Philadelphia: four on
    the floor with the hat opening on every "and". Ballad: the hat on every triplet, a cross-stick, later the snare."""
    p = Part(seed)
    fam = song.fam
    n = len(chart)
    for b in range(n):
        t, k = b * 4.0, b % 4
        if fam == MOTOWN:
            kit(p, t, kick=[0, 6, 10], snare=[0, 4, 8, 12], hat=8, kv=96, sv=94, hv=(84, 62))
            if k == 3:
                p.add(t + 3.75, 0.1, SNARE, 104, loose=0.003, feel=3)
        elif fam == STAX:
            kit(p, t, kick=[0, 8, 10] if k % 2 else [0, 8], snare=[4, 12], hat=8, kv=98, sv=106, hv=(58, 42))
            if b == n - 1:
                p.add(t + 3.75, 0.1, SNARE, 60)                       # the only "fill": one pickup into the top
        elif fam == SHOALS:
            kit(p, t, kick=[0, 7, 8], snare=[4, 12], hat=8, kv=96, sv=102, late=0.018, hv=(76, 54))
        elif fam == HI:
            kit(p, t, kick=[0, 7, 8], snare=[4, 12], tom=[4, 12], lift=[4, 12], hat=8, kv=106, sv=84, late=0.02, hv=(70, 50))
        elif fam == PHILLY:
            kit(p, t, kick=[0, 4, 8, 12], snare=[4, 12], hat=8, bark=[2, 6, 10, 14], kv=100, sv=104, hv=(84, 64))
        else:
            for beat in range(4):
                for part in range(3):
                    p.add(t + third_of(beat, part), 0.2, HAT, 78 if part == 0 else 48, loose=0.006, feel=6)
            p.add(t, 0.3, KICK, 96, loose=0.003, feel=3)
            p.add(t + 2.0, 0.3, KICK, 86, loose=0.003, feel=3)
            for beat in (1.0, 3.0):
                p.add(t + beat + 0.015, 0.2, STICK if k < 2 else SNARE, 94, loose=0.004, feel=4)
    return p


def soul_tamb(chart, song, seed=47):
    """Motown's tambourine: eighths all the way with a hard accent on two and four, stacked on the snare."""
    p = Part(seed)
    fam = song.fam
    if fam not in (MOTOWN, PHILLY, BALLAD):
        return p
    for b in range(len(chart)):
        t = b * 4.0
        if fam == MOTOWN:
            for e in range(8):
                p.add(t + e * 0.5, 0.1, TAMB, 104 if e in (2, 6) else 52, loose=0.004, feel=5)
        else:
            for beat in (1.0, 3.0):
                p.add(t + beat, 0.1, TAMB, 88 if fam == PHILLY else 80, loose=0.004, feel=5)
    return p


def soul_congas(chart, song, seed=48):
    """Hi: congas with the kit, in eighths: soft touches, a slap on two, two open tones out of four.
    Philadelphia: the same hand running sixteenths."""
    p = Part(seed)
    fam = song.fam
    if fam not in (HI, PHILLY):
        return p
    for b in range(len(chart)):
        t = b * 4.0
        if fam == HI:
            for e, (key, vel) in enumerate(((CONGA_MUTE, 58), (CONGA_MUTE, 44), (CONGA_SLAP, 80), (CONGA_MUTE, 44), (CONGA_MUTE, 58), (CONGA_MUTE, 44), (CONGA_OPEN, 84), (CONGA_LOW, 78))):
                p.add(t + e * 0.5, 0.2, key, vel, loose=0.006, feel=6)
        else:
            for st in range(16):
                key, vel = (CONGA_SLAP, 78) if st == 4 else (CONGA_OPEN if st == 12 else CONGA_LOW, 80 if st == 12 else 72) if st in (12, 14) else (CONGA_MUTE, 56 if st % 4 == 0 else 40)
                p.add(t + st * 0.25, 0.15, key, vel, loose=0.006, feel=6)
    return p


def motown_bass(chart, song, seed=42):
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
            targets = [root + 12 if song.variant // 6 % 2 else top, under if nxt != root else root + fifth]
        else:
            targets = [root, under if nxt != root else root + fifth]
        after = bass_note(song.pc(sl[(i + 1) % len(sl)][2] if sl[(i + 1) % len(sl)][4] is None else sl[(i + 1) % len(sl)][4])) if half == 1 or not whole else (root + 12 if song.variant // 6 % 2 else top)
        for k, n in enumerate(targets):
            p.add(t + k, 0.70, n, 104 if (half == 0 and k == 0) else 90, loose=0.003, feel=4)
            to = targets[k + 1] if k + 1 < len(targets) else after
            lean = song.below(to) if n <= to else song.above(to)      # the soft sixteenth before the next beat
            if lean != n and 28 <= lean <= 55:
                p.add(t + k + 0.75, 0.2, lean, 58, loose=0.006, feel=5)
    return p


def soul_bass(chart, song, seed=42):
    """Motown gets the busy singing line above. Stax: one small figure every bar, locked to the kick, nothing on two.
    Muscle Shoals: long roots with a walk of the mode into the turnaround. Hi: two patterns that swap bar by bar.
    Philadelphia: root, fifth, octave, seventh. Ballad: root, fifth and a pickup."""
    fam = song.fam
    if fam == MOTOWN:
        return motown_bass(chart, song, seed)
    p = Part(seed)
    sl = slots(chart)
    for i, (b, half, r, q, pedal) in enumerate(sl):
        whole = len(chart[b]) == 1
        if whole and half == 1:
            continue
        t, k = b * 4.0 + half * 2.0, b % 4
        root, third, fifth, seventh, under, _ = bass_frame(song, sl, i)
        nb = sl[(i + (2 if whole else 1)) % len(sl)]
        nxt = bass_note(song.pc(nb[2] if nb[4] is None else nb[4]))
        change = nxt != root
        step = walk_into(song, nxt, 1)[0]
        sev = root + (seventh if seventh != fifth else 12)
        if not whole:
            line = [(0.0, 0.9, root, 100), (1.0, 0.45, root + fifth, 84)] + ([(third_of(1, 2) if fam == BALLAD else 1.5, 0.3, step, 76)] if change else [])
        elif fam == STAX:
            line = [(0.0, 1.2, root, 102), (2.0, 0.45, root, 92), (2.5, 0.4, root + fifth, 84)] + ([(3.5, 0.4, step, 80)] if change else [(3.0, 0.6, root, 86)])
        elif fam == SHOALS:
            if change and k in (1, 3):
                w = walk_into(song, nxt, 3)
                line = [(0.0, 0.9, root, 100)] + [(1.0 + j, 0.9, w[j], 86 + j * 3) for j in range(3)]
            else:
                line = [(0.0, 1.6, root, 100), (2.0, 0.9, root + fifth, 88), (3.0, 0.8, root, 84)]
        elif fam == HI:
            line = [(0.0, 0.6, root, 100), (1.5, 0.4, root + 12, 80), (2.0, 0.6, root + fifth, 90)] if k % 2 == 0 else [(0.0, 0.9, root, 100), (2.5, 0.4, root + fifth, 82), (3.0, 0.45, sev, 86)]
            line += [(3.5, 0.4, step, 78)] if change else []
        elif fam == PHILLY:
            line = [(0.0, 0.9, root, 102), (1.5, 0.4, root + fifth, 82), (2.0, 0.9, root + 12, 92), (3.0, 0.45, sev, 84), (3.5, 0.45, step if change else root + fifth, 80)]
        else:
            line = [(0.0, 1.8, root, 98), (2.0, 1.2, root + fifth, 86)] + ([(third_of(3, 2), 0.3, step, 68)] if change else [])
        for beat, length, nn, vel in line:
            p.add(t + beat, length, nn if nn <= 55 else nn - 12, vel, loose=0.005, feel=5)
    return p


def _touches(p, chart, song, hits, low, high, only=None):
    """Chords laid down at the given (beat, length, velocity) places in every bar (or only the bars of a line listed)."""
    prev = None
    for b, row in enumerate(chart):
        if only is not None and b % 4 not in only:
            continue
        for beat, length, vel in hits:
            r, q, _ = row[0] if beat < 2 or len(row) == 1 else row[1]
            v = voicing(song.pc(r), q, prev, low=low, high=high)
            prev = v
            for j, nn in enumerate(v):
                p.add(b * 4.0 + beat + j * 0.006, length, nn, vel, loose=0.005, feel=5)


def soul_piano(chart, song, seed=49):
    """Motown: triads pounded on every beat, mid keyboard. Philadelphia: the chord on one and two pushes.
    Ballad: soft triplet chords. The other houses have no piano."""
    p = Part(seed)
    fam = song.fam
    if fam == MOTOWN:
        _touches(p, chart, song, ((0.0, 0.5, 70), (1.0, 0.45, 60), (2.0, 0.5, 66), (3.0, 0.45, 60)), 57, 74)
    elif fam == PHILLY:
        _touches(p, chart, song, ((0.0, 1.3, 70), (2.5, 0.4, 62), (3.5, 0.4, 60)), 57, 74)
    elif fam == BALLAD:
        _touches(p, chart, song, tuple((third_of(beat, part), 0.28, 52 if part == 0 else 42) for beat in range(4) for part in range(3)), 60, 76)
    return p


def soul_wurli(chart, song, seed=43):
    """Muscle Shoals: the electric piano carries the hook, a two-bar figure: the chord picked apart, then answered by
    short touches. Hi: a few light touches in the second and fourth bars."""
    p = Part(seed)
    fam = song.fam
    if fam == HI:
        _touches(p, chart, song, ((1.5, 0.18, 56), (3.5, 0.18, 54)), 57, 74, only=(1, 3))
    elif fam == SHOALS:
        prev = None
        for b, row in enumerate(chart):
            t = b * 4.0
            if b % 2 == 0:
                for half in (0, 1):
                    r, q, _ = row[min(half, len(row) - 1)]
                    v = voicing(song.pc(r), q, prev, low=55, high=72)
                    prev = v
                    seq = [v[0], v[1], v[-1], v[1]] if half == 0 else [v[0], v[-1]]
                    for j, nn in enumerate(seq):
                        p.add(t + half * 2.0 + j * 0.5, 0.45, nn, 68 if j == 0 else 60, loose=0.006, feel=5)
                    if half == 1:
                        for nn in v:
                            p.add(t + 3.5, 0.3, nn, 62, loose=0.006, feel=5)
            else:
                for beat, length, vel in ((0.0, 1.0, 66), (1.5, 0.18, 62), (3.5, 0.18, 60)):
                    r, q, _ = row[0] if beat < 2 or len(row) == 1 else row[1]
                    v = voicing(song.pc(r), q, prev, low=55, high=72)
                    prev = v
                    for j, nn in enumerate(v):
                        p.add(t + beat + j * 0.008, length, nn, vel, loose=0.006, feel=5)
    return p


def soul_rhodes(chart, song, seed=50):
    p = Part(seed)
    if song.fam == PHILLY:
        pad(p, chart, song, 55, 72, 54, lift=3.6)
    return p


def soul_organ(chart, song, seed=44):
    """Stax: sparse held chords in the second half of each line. Muscle Shoals and the ballad: whole-bar chords all the way.
    Hi: the organ swells in for a bar and out for a bar."""
    p = Part(seed)
    fam = song.fam
    if fam == STAX:
        pad(p, chart, song, 60, 77, 62, bars=(2, 3), lift=3.5)
    elif fam in (SHOALS, BALLAD):
        pad(p, chart, song, 60, 77, 54, lift=3.6)
    elif fam == HI:
        pad(p, chart, song, 62, 79, 60, bars=(1, 3), lift=3.6)
    return p


def soul_vibes(chart, song, seed=57):
    """Motown: the vibraphone lands on two and four with the snare, the tambourine and the guitar (the backbeat stack).
    Philadelphia: two soft held notes to each chord, under the strings."""
    p = Part(seed)
    fam = song.fam
    if fam == MOTOWN:
        _touches(p, chart, song, ((1.0, 0.4, 72), (3.0, 0.4, 72)), 67, 84)
    elif fam == PHILLY:
        prev = None
        for b, row in enumerate(chart):
            span = 4.0 / len(row)
            for i, (r, q, _) in enumerate(row):
                v = voicing(song.pc(r), q, prev, low=67, high=84)
                prev = v
                for nn in v[1:]:
                    p.add(b * 4.0 + i * span, span - 0.1, nn, 56, loose=0.008, feel=4)
    return p


def soul_guitar(chart, song, seed=58):
    """One clean electric guitar, a different job in each house. Motown: the "chick", a high chord cut dead on two and
    four. Stax: the same chop a hair late, and in the gap at the end of the second bar two notes a sixth apart sliding up a
    step of the mode. Muscle Shoals: a soft chop. Hi: quiet broken chords, no chops at all."""
    p = Part(seed)
    fam = song.fam
    if fam not in (MOTOWN, STAX, SHOALS, HI):
        return p
    prev = None
    for b, row in enumerate(chart):
        t, k = b * 4.0, b % 4
        for half in (0, 1):
            r, q, _ = row[min(half, len(row) - 1)]
            v = voicing(song.pc(r), q, prev, low=64, high=81)
            prev = v
            base = t + half * 2.0
            if fam == HI:
                if k in (0, 2):
                    for j, nn in enumerate([v[0], v[1], v[-1], v[1]]):
                        p.add(base + j * 0.5, 0.45, nn, 56, loose=0.006, feel=5)
                continue
            gap = fam == STAX and k == 1 and half == 1                # the fill takes the place of the chop
            if not gap:
                for j, nn in enumerate(v):
                    p.add(base + 1.0 + (0.03 if fam == STAX else 0.0) + j * 0.005, 0.12, nn, 88 if fam == MOTOWN else 80 if fam == STAX else 66, loose=0.004, feel=4)
            else:
                top = v[-1]
                low = top
                for _ in range(5):
                    low = song.below(low)                             # a sixth under it, counted in steps of the mode
                for beat, length, a_, b_ in ((0.5, 0.45, song.below(top), song.below(low)), (1.0, 0.9, top, low)):
                    p.add(base + beat, length, a_, 78, loose=0.004, feel=4)
                    p.add(base + beat, length, b_, 74, loose=0.004, feel=4)
    return p


def soul_strings(chart, song, seed=45):
    """Motown: violins in octaves on one long note per chord, staying out of the first bar of every line.
    Philadelphia: the same line all the way through, leaning up a step of the mode and back at the end of each bar.
    Hi and the ballad: two notes in the middle (the third and the seventh, or their stand-ins), soft."""
    p = Part(seed)
    fam = song.fam
    if fam in (STAX, SHOALS):
        return p
    prev = None
    for b, row in enumerate(chart):
        if (fam != PHILLY and b % 4 == 0) or (fam == BALLAD and b % 4 == 1):
            continue
        span = 4.0 / len(row)
        for i, (r, q, _) in enumerate(row):
            t = b * 4.0 + i * span
            if fam in (MOTOWN, PHILLY):
                v = voicing(song.pc(r), q, prev, low=69, high=84)
                prev = v
                top = v[-1]
                lean = fam == PHILLY and span == 4.0
                for nn in (top, top + 12):
                    p.add(t, (2.9 if lean else span) - 0.05, nn, 64, loose=0.01, feel=4)
                    if lean:
                        p.add(t + 3.0, 0.95, song.above(top) + (nn - top), 60, loose=0.01, feel=4)
            else:
                for nn in guide_pair(song, r, q, 64):
                    p.add(t, span - 0.05, nn, 54, loose=0.01, feel=4)
    return p


def soul_horns(chart, song, seed=46):
    """Motown: a two-note answer in octaves in bar two, a stab and a held chord in bar four. Stax: a held chord
    under bar three and two punches (a hair late) at the end of bar four; bar two is left to the guitar. Muscle Shoals and the
    ballad: one swell at the end of the line. Hi: soft short punctuation, low. Philadelphia: a punch, then a swell."""
    p = Part(seed)
    fam = song.fam
    prev = None
    low, high = (55, 72) if fam == HI else (58, 77)

    def chord(b, row, beat, length, vel, short):
        nonlocal prev
        t = b * 4.0 + beat
        p.notes.append((max(0.0, t - 0.12), 0.06, HORN_STACCATO if short else HORN_SUSTAIN, 100))
        rest = 0.0
        if not short and len(row) == 2 and beat < 2.0 < beat + length:      # a held chord lets go where the bar changes chord
            rest, length = beat + length - 2.0, 2.0 - beat - 0.08
        r, q, _ = row[0] if beat < 2 or len(row) == 1 else row[1]
        v = voicing(song.pc(r), q, prev, low=low, high=high)
        prev = v
        for nn in v:
            p.add(t, length, nn, vel, loose=0.004, feel=4)
        if rest > 0.3:
            chord(b, row, 2.0, rest, vel, False)

    for b, row in enumerate(chart):
        t, k = b * 4.0, b % 4
        if fam == MOTOWN:
            if k == 1:
                p.notes.append((t + 1.3, 0.06, HORN_STACCATO, 100))
                r, q, _ = row[-1]
                root = 57 + (song.pc(r) - 57) % 12
                for beat, nn, vel, length in ((1.5, song.below(root), 96, 0.14), (2.0, root, 106, 0.3)):
                    p.add(t + beat, length, nn, vel, loose=0.004, feel=4)
                    p.add(t + beat, length, nn + 12, vel - 4, loose=0.004, feel=4)
            elif k == 3:
                chord(b, row, 1.5, 0.14, 100, True)
                chord(b, row, 2.5, 1.2, 88, False)
        elif fam == STAX:
            if k == 2:                                                # bar two belongs to the guitar's sixths
                chord(b, row, 0.0, 3.6, 66, False)
            elif k == 3:
                chord(b, row, 2.53, 0.14, 96, True)
                chord(b, row, 3.03, 0.3, 104, True)
        elif fam in (SHOALS, BALLAD):
            if k == 3:
                chord(b, row, 0.0, 3.4, 76, False)
        elif fam == HI:
            if k == 1:
                chord(b, row, 1.5, 0.16, 76, True)
            elif k == 3:
                chord(b, row, 2.5, 0.16, 78, True)
                chord(b, row, 3.5, 0.2, 82, True)
        else:
            if k == 1:
                chord(b, row, 1.5, 0.16, 96, True)
            elif k == 3:
                chord(b, row, 2.0, 1.8, 86, False)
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
                p.add(t + kbeat, 0.45, nn, 100 if kbeat == 0 else 90, loose=0.006, feel=5)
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
                    if k == 3 and half == 1 and beat > 0.5:
                        continue                                      # the fill has the end of the line to itself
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
                p.add(t + (third_of(3, j) if fam in (0, 1, 2, 5, 6) else 3.0 + j * 0.25), 0.3 if fam in (0, 1, 2, 5, 6) else 0.22, nn, 78 - j * 6, loose=0.008, feel=5)
    return p


def guide_pair(song, r, q, low):
    """The two notes that name a chord, its third and its seventh (or their stand-ins), in the octave from `low` up."""
    third, fifth, seventh = chord_tones(q)
    return sorted(low + (song.pc(r) + x - low) % 12 for x in (third, seventh))


def blues_horns(chart, song, seed=65):
    """Horns the way a blues band uses them (../RESEARCH-blues.md, second pass): a short riff repeated unchanged, two notes
    only (the third and the seventh of the chord, or their stand-ins), landing off the beat; nothing at all in the first
    line of a twelve-bar chorus. In the slow blues they hold those two notes softly under the last line instead.
    Texas shuffle, boogie and flat tire get the riff; the Chicago band, the rhumba and the half-time shuffle have no horns."""
    p = Part(seed)
    fam = song.fam
    n = len(chart)
    if fam not in (1, 2, 3, 6):
        return p
    for b, row in enumerate(chart):
        t = b * 4.0
        if n >= 12 and b < 4:
            continue
        if fam == 2:
            if b < n - (4 if n >= 12 else 2):
                continue
            p.notes.append((max(0.0, t - 0.1), 0.06, HORN_SUSTAIN, 100))
            span = 4.0 / len(row)
            for i, (r, q, _) in enumerate(row):
                for nn in guide_pair(song, r, q, 60):
                    p.add(t + i * span + 0.02, span - 0.3, nn, 66, loose=0.006, feel=4)
            continue
        p.notes.append((max(0.0, t - 0.1), 0.06, HORN_STACCATO, 100))
        for beat in ((1.5, 2.5) if b % 2 == 0 else (0.5, 2.5)):
            r, q, _ = row[0] if beat < 2 or len(row) == 1 else row[1]
            for nn in guide_pair(song, r, q, 60):
                p.add(t + beat, 0.16, nn, 92, loose=0.004, feel=4)
    return p


def blues_organ(chart, song, seed=64):
    p = Part(seed)
    pad(p, chart, song, 60, 77, 58, bars=(2, 3) if len(chart) <= 4 else None, lift=3.4)
    return p


# ---------------------------------------------------------------- shared by country and the feels after it
def strum(p, t, notes, vel, up=False, length=0.4, spread=0.012):
    """A chord strummed across the strings: low to high on a downstroke, high to low on an upstroke."""
    for j, n in enumerate(reversed(notes) if up else notes):
        p.add(t + j * spread, length, n, vel - j * 2, loose=0.003, feel=4)


def walk_into(song, nxt, n=3):
    """n notes of the mode walking by step up into nxt (the country "5-6-7-1"); down into it from above where
    the bass would run out of strings."""
    up, x = [], nxt
    for _ in range(n):
        x = song.below(x)
        up.append(x)
    if min(up) >= 28:
        return up[::-1]
    dn, x = [], nxt
    for _ in range(n):
        x = song.above(x)
        dn.append(x)
    return dn[::-1]


# ---------------------------------------------------------------- country
# Seven country feels (FEELS['country']['families']), from ../RESEARCH-country-roots.md. Upright bass for the older feels,
# electric for Bakersfield, outlaw and country rock; an acoustic guitar playing bass-note-then-strum; a piano that only
# speaks in the gaps (the slip-note: a note of the mode slurred into a chord tone); strings standing in for fiddle and steel.
def country_drums(chart, song, seed=71):
    p = Part(seed)
    fam = song.fam
    for b in range(len(chart)):
        t, k = b * 4.0, b % 4
        fill = k == 3
        if fam == 0:                                                  # train beat: the snare on every sixteenth, accents on the "ands"
            for st in range(16):
                vel = 58 + (st - 12) * 12 if fill and st >= 12 else 88 if st % 4 == 2 else 34
                p.add(t + st * 0.25, 0.1, SNARE, vel, loose=0.004, feel=4)
            p.add(t, 0.2, KICK, 96, loose=0.003, feel=3)
            p.add(t + 2.0, 0.2, KICK, 88, loose=0.003, feel=3)
            for beat in (1.0, 3.0):
                p.add(t + beat, 0.1, HAT_FOOT, 60, loose=0.004, feel=4)
        elif fam == 1:                                                # two-beat: kick on one and three, a cross-stick on two and four
            kit(p, t, kick=[0, 8], stick=[4, 12], hat=8, kv=92, hv=(72, 52))
            if fill:
                p.add(t + 3.5, 0.2, SNARE, 70, loose=0.004, feel=4)
        elif fam == 2:                                                # country shuffle: written in eighths, swung to triplets by build()
            kit(p, t, kick=[0, 8], stick=[4, 12], hat=8, ride=k >= 2, kv=92, hv=(84, 62), late=0.012)
            if fill:
                p.add(t + 3.5, 0.2, SNARE, 84, loose=0.004, feel=4)
        elif fam == 3:                                                # Bakersfield: tight closed hat, a hard rim click, everything dry
            kit(p, t, kick=[0, 8, 10] if k % 2 else [0, 8], stick=[4, 12], hat=8, kv=100, hv=(98, 84))
            if fill:
                p.add(t + 3.5, 0.15, SNARE, 92, loose=0.004, feel=4)
                p.add(t + 3.75, 0.15, SNARE, 104, loose=0.004, feel=4)
        elif fam == 4:                                                # outlaw: the bass drum thumping on all four
            kit(p, t, kick=[0, 4, 8, 12], stick=[4, 12] if k < 2 else [], snare=[4, 12] if k >= 2 else [], hat=8, kv=98, sv=100, hv=(80, 58), late=0.014)
        elif fam == 5:                                                # 12/8 ballad: the hat on every triplet, a cross-stick backbeat
            for beat in range(4):
                for part in range(3):
                    p.add(t + third_of(beat, part), 0.2, HAT, 78 if part == 0 else 50, loose=0.006, feel=6)
            p.add(t, 0.3, KICK, 96, loose=0.003, feel=3)
            p.add(t + 2.0, 0.3, KICK, 86, loose=0.003, feel=3)
            for beat in (1.0, 3.0):
                p.add(t + beat + 0.012, 0.2, STICK, 92, loose=0.004, feel=4)
            if fill:
                p.add(t + third_of(3, 1), 0.15, SNARE, 62, loose=0.004, feel=4)
                p.add(t + third_of(3, 2), 0.15, SNARE, 80, loose=0.004, feel=4)
        else:                                                         # country rock: a straight rock backbeat
            kit(p, t, kick=[0, 8, 10], snare=[4, 12, 14] if fill else [4, 12], hat=8, crash=k == 0, kv=104, sv=110, late=0.01, hv=(92, 70))
    return p


def _country_bass(chart, song, seed, electric):
    """Two-beat: root on one, the fifth on three, and a three-note walk of the mode into a new chord at the end of every
    second bar. The shuffle walks four to the bar; outlaw plays half notes; the ballad is root, fifth and a pickup."""
    p = Part(seed)
    fam = song.fam
    if (fam in (3, 4, 6)) != electric:
        return p                                                      # the other bass player has this one
    sl = slots(chart)
    for i, (b, half, r, q, pedal) in enumerate(sl):
        whole = len(chart[b]) == 1
        if whole and half == 1:
            continue
        t = b * 4.0 + half * 2.0
        root, third, fifth, seventh, under, _ = bass_frame(song, sl, i)
        nb = sl[(i + (2 if whole else 1)) % len(sl)]
        nxt = bass_note(song.pc(nb[2] if nb[4] is None else nb[4]))
        change = nxt != root
        low5 = root + fifth - 12 if root + fifth - 12 >= 28 else root + fifth
        step = walk_into(song, nxt, 1)[0]
        if not whole:
            line = [(0.0, 0.9, root, 98), (1.0, 0.8, step if change else root + fifth, 84)]
        elif fam == 2:
            line = [(0.0, 0.9, root, 98), (1.0, 0.9, root + (third or fifth), 86), (2.0, 0.9, root + fifth, 90), (3.0, 0.9, step if change else song.above(root + fifth), 86)]
        elif fam == 5:
            line = [(0.0, 1.8, root, 96), (2.0, 1.5, low5, 86)] + ([(third_of(3, 2), 0.3, step, 68)] if change else [])
        elif fam == 4:
            line = [(0.0, 1.8, root, 98), (2.0, 1.4 if change else 1.8, low5 if change else root, 88)] + ([(3.5, 0.45, step, 80)] if change else [])
        elif fam == 6:
            line = [(0.0, 0.9, root, 100), (1.5, 0.45, root, 84), (2.0, 0.9, low5, 92), (3.0, 0.45, root, 86)] + ([(3.5, 0.45, step, 82)] if change else [])
        elif change and b % 2 == 1:
            w = walk_into(song, nxt, 3)
            line = [(0.0, 0.9, root, 98)] + [(1.0 + j, 0.9, w[j], 86 + j * 3) for j in range(3)]
        else:
            ln = 0.6 if fam == 3 else 0.9
            line = [(0.0, ln, root, 98), (2.0, ln, low5, 88)]
        for beat, length, nn, vel in line:
            p.add(t + beat, length, nn, vel, loose=0.006, feel=5)
    return p


def country_bass(chart, song, seed=72):
    return _country_bass(chart, song, seed, False)


def country_ebass(chart, song, seed=76):
    return _country_bass(chart, song, seed, True)


def country_guitar(chart, song, seed=73):
    """Acoustic rhythm guitar: a bass note on one and three (the root, then the fifth), the chord strummed on two and
    four with a light upstroke after it. The ballad picks the chord apart in triplets; country rock strums eighths."""
    p = Part(seed)
    fam = song.fam
    prev = None
    sl = slots(chart)
    for i, (b, half, r, q, pedal) in enumerate(sl):
        t = b * 4.0 + half * 2.0
        v = voicing(song.pc(r), q, prev, low=55, high=72)
        prev = v
        root = bass_note(song.pc(r if pedal is None else pedal), low=40, high=51)
        fifth = chord_tones(q)[1]
        boom = root if half == 0 or len(chart[b]) == 2 else (root + fifth if root + fifth <= 52 else root + fifth - 12)
        if fam == 5:
            for j, nn in enumerate(([boom] + v + v[-2::-1] + v[1:2])[:6]):
                p.add(t + j / 3.0, 0.3, nn, 74 if j == 0 else 58, loose=0.006, feel=5)
        elif fam == 6:
            for e in range(4):
                strum(p, t + e * 0.5, v if e % 2 else [boom] + v, 58 if e % 2 else 90 if e == 2 else 78, up=e % 2 == 1)
        else:
            p.add(t, 0.8, boom, 84, loose=0.005, feel=5)
            strum(p, t + 1.0, v, 78)
            if fam in (0, 2, 3):
                strum(p, t + 1.5, v, 54, up=True)
    return p


def country_piano(chart, song, seed=75):
    """The piano keeps out of the way and speaks in the gaps: in the second bar of each line a slip-note (a note of the mode
    slurred up into a chord tone, with another chord tone ringing over it); in the fourth bar a short run down the mode.
    The ballad also gets soft triplet chords."""
    p = Part(seed)
    fam = song.fam
    on_beat = fam in (2, 5)                                           # swung and triplet feels: keep the figures on the beats
    for b, row in enumerate(chart):
        t, k = b * 4.0, b % 4
        r, q, _ = row[-1]
        v = voicing(song.pc(r), q, None, low=64, high=81)
        if fam == 5 and k in (0, 2):
            for half in (0, 1):
                r2, q2, _ = row[min(half, len(row) - 1)]
                v2 = voicing(song.pc(r2), q2, None, low=60, high=76)
                for beat in range(2):
                    for part in range(3):
                        for nn in v2:
                            p.add(t + half * 2.0 + third_of(beat, part), 0.28, nn, 52 if part == 0 else 42, loose=0.008, feel=5)
        if k == 1:
            for beat, lo, hi in (((2.0, 0, 1), (3.0, 1, 2)) if on_beat else ((2.5, 0, 1), (3.5, 1, 2))):
                target, top = v[min(lo, len(v) - 1)], v[min(hi, len(v) - 1)]
                if top == target:
                    top = v[0] + 12
                p.add(t + beat - 0.11, 0.13, song.below(target), 62, loose=0.003, feel=4)
                p.add(t + beat, 0.45, target, 76, loose=0.003, feel=4)
                p.add(t + beat, 0.45, top, 72, loose=0.003, feel=4)
        elif k == 3:
            x = v[-1]
            for j in range(3 if fam == 5 else 4):
                p.add(t + (third_of(3, j) if fam == 5 else 2.0 + j * 0.5), 0.3, x, 76 - j * 4, loose=0.006, feel=5)
                x = song.below(x)
    return p


def country_pad(chart, song, seed=74):
    """Strings standing in for fiddle and pedal steel: long soft chords in the second half of each line. Bakersfield and
    outlaw records are dry, and country rock has an organ instead, so those feels go without."""
    p = Part(seed)
    if song.fam in (0, 1, 2, 5):
        pad(p, chart, song, 62, 79, 52, bars=(2, 3), lift=3.4)
    return p


def country_organ(chart, song, seed=77):
    p = Part(seed)
    if song.fam == 6:
        pad(p, chart, song, 58, 74, 60, lift=3.4)
    return p


# ---------------------------------------------------------------- reggae
# Five Jamaican feels (FEELS['jamaica']['families']), from ../RESEARCH-jamaica.md. Counted slow: the chop falls on the "and"
# of every beat, the drop on beats two and four. The band's chop is carried by piano and organ; the guitar chop is
# left to the player. Ska is the exception: counted at its own fast tempo, with an upright bass walking.
ONE_DROP, ROCKERS, STEPPERS, ROCKSTEADY, SKA = range(5)


def jamaica_drums(chart, song, seed=81):
    """One drop: kick and cross-stick together on two and four and nothing at all on one. Rockers: the kick on every beat.
    Steppers: the kick on every eighth. Rocksteady: the one drop with the hat opening. Ska: kick and rim on the backbeats
    under a swung ride. A rim hit ends each line; the open snare is saved for the last bar."""
    p = Part(seed)
    fam = song.fam
    n = len(chart)
    for b in range(n):
        t, k = b * 4.0, b % 4
        if fam == ONE_DROP:
            kit(p, t, kick=[4, 12], stick=[4, 12], hat=8, bark=[14] if k == 1 else [], kv=104, hv=(74, 56))
        elif fam == ROCKERS:
            kit(p, t, kick=[0, 4, 8, 12], stick=[4, 12], hat=16, bark=[14] if k == 1 else [], kv=100, hv=(76, 58))
        elif fam == STEPPERS:
            kit(p, t, kick=[0, 2, 4, 6, 8, 10, 12, 14], stick=[4, 12], hat=8, kv=96, hv=(78, 62))
        elif fam == ROCKSTEADY:
            kit(p, t, kick=[4, 12], stick=[4, 12], hat=8, bark=[6, 14] if k % 2 else [14], kv=100, hv=(76, 58))
        else:
            kit(p, t, kick=[4, 12], stick=[4, 12], hat=8, ride=True, kv=98, hv=(84, 64))
        if k == 3:
            p.add(t + 3.5, 0.15, STICK, 88, loose=0.004, feel=4)
        if b == n - 1 and fam != SKA:
            p.add(t + 3.75, 0.15, SNARE, 96, loose=0.004, feel=4)
    return p


def jamaica_bass(chart, song, seed=82):
    """A two-bar riff whose shape moves with the chords: sparse, with a real rest in every bar, chord tones with one step of the
    mode into a new chord, and played a touch behind the beat. One drop leaves beat one of every second bar empty."""
    p = Part(seed)
    fam = song.fam
    if fam == SKA:
        return p
    sl = slots(chart)
    for i, (b, half, r, q, pedal) in enumerate(sl):
        whole = len(chart[b]) == 1
        if whole and half == 1:
            continue
        t, k = b * 4.0 + half * 2.0, b % 2
        root, third, fifth, seventh, under, _ = bass_frame(song, sl, i)
        nb = sl[(i + (2 if whole else 1)) % len(sl)]
        nxt = bass_note(song.pc(nb[2] if nb[4] is None else nb[4]))
        change = nxt != root
        step = walk_into(song, nxt, 1)[0]
        hi, fif, sev = root + (third or fifth), root + fifth, root + (seventh if seventh != fifth else 12)
        if not whole:
            line = [(0.0, 0.7, root), (1.0, 0.45, fif)] + ([(1.5, 0.4, step)] if change else [])
        elif fam == ONE_DROP:
            line = [(0.0, 0.7, root), (1.5, 0.4, root), (2.0, 0.45, fif), (2.5, 0.4, hi)] if k == 0 else [(0.5, 0.45, root), (1.5, 0.4, fif), (2.0, 0.7, root)] + ([(3.5, 0.4, step)] if change else [])
        elif fam == ROCKERS:
            line = [(0.0, 0.9, root), (1.0, 0.45, root), (1.5, 0.45, fif), (2.5, 0.45, sev if k else hi), (3.0, 0.6, root)]
        elif fam == STEPPERS:
            line = [(0.0, 0.8, root), (1.0, 0.8, root), (2.0, 0.45, fif), (2.5, 0.45, root + 12 if root + 12 <= 52 else root), (3.0, 0.7, root)]
        else:
            line = [(0.0, 0.9, root), (1.0, 0.45, hi), (1.5, 0.45, fif), (2.5, 0.45, sev if k else fif), (3.0, 0.45, root)] + ([(3.5, 0.4, step)] if change else [])
        for beat, length, nn in line:
            p.add(t + beat + 0.02, length, nn if nn <= 55 else nn - 12, 100 if beat == 0 else 90, loose=0.006, feel=5)
    return p


def jamaica_ubass(chart, song, seed=86):
    """Ska: an upright bass walking in quarters, a step of the mode into each new chord."""
    p = Part(seed)
    if song.fam != SKA:
        return p
    sl = slots(chart)
    for i, (b, half, r, q, pedal) in enumerate(sl):
        whole = len(chart[b]) == 1
        if whole and half == 1:
            continue
        t = b * 4.0 + half * 2.0
        root, third, fifth, seventh, under, _ = bass_frame(song, sl, i)
        nb = sl[(i + (2 if whole else 1)) % len(sl)]
        nxt = bass_note(song.pc(nb[2] if nb[4] is None else nb[4]))
        step = walk_into(song, nxt, 1)[0] if nxt != root else song.above(root + fifth)
        walk = [root, root + (third or fifth), root + fifth, step] if whole else [root, step]
        for j, nn in enumerate(walk):
            p.add(t + j, 0.9, nn if nn <= 55 else nn - 12, 98 if j == 0 else 88, loose=0.006, feel=5)
    return p


def jamaica_organ(chart, song, seed=83):
    """The bubble: the right hand on the chop, the left hand low and soft on the sixteenths either side of it, nothing on
    the beats. Felt more than heard."""
    p = Part(seed)
    if song.fam == SKA:
        return p
    prev = None
    for b, row in enumerate(chart):
        t = b * 4.0
        for st in range(16):
            if st % 4 == 0:
                continue
            r, q, _ = row[0] if st < 8 or len(row) == 1 else row[1]
            v = voicing(song.pc(r), q, prev, low=60, high=77)
            prev = v
            if st % 4 == 2:
                for nn in v:
                    p.add(t + st * 0.25, 0.14, nn, 62, loose=0.005, feel=5)
            else:
                for nn in v[:2]:
                    p.add(t + st * 0.25, 0.12, nn - 12, 46, loose=0.006, feel=5)
    return p


def jamaica_piano(chart, song, seed=84):
    """The bang: the chord, cut short, on the "and" of every beat."""
    p = Part(seed)
    _touches(p, chart, song, tuple((beat + 0.5, 0.14, 80 if song.fam == SKA else 76) for beat in range(4)), 57, 74)
    return p


def jamaica_horns(chart, song, seed=85):
    """One drop and steppers: the chord's root held in octaves under the third and fourth bars of each line, with the note
    of the mode below the coming root on the last beat. Ska: the section chops on the off-beats through the last bar of each line."""
    p = Part(seed)
    fam = song.fam
    if fam in (ROCKERS, ROCKSTEADY):
        return p
    for b, row in enumerate(chart):
        t, k = b * 4.0, b % 4
        if fam == SKA:
            if k == 3:
                p.notes.append((max(0.0, t - 0.1), 0.06, HORN_STACCATO, 100))
                prev = None
                for beat in range(4):
                    r, q, _ = row[0] if beat < 2 or len(row) == 1 else row[1]
                    v = voicing(song.pc(r), q, prev, low=58, high=77)
                    prev = v
                    for nn in v:
                        p.add(t + beat + 0.5, 0.14, nn, 92, loose=0.004, feel=4)
        elif k in (2, 3):
            p.notes.append((max(0.0, t - 0.1), 0.06, HORN_SUSTAIN, 100))
            span = 4.0 / len(row)
            for i, (r, q, _) in enumerate(row):
                root = 57 + (song.pc(r) - 57) % 12
                last = k == 3 and i == len(row) - 1
                for nn in (root, root + 12):
                    p.add(t + i * span + 0.02, span - (1.15 if last else 0.3), nn, 78, loose=0.004, feel=4)
                if last:                                              # one beat of the note that leads home
                    lead = song.below(57 + (song.pc(chart[(b + 1) % len(chart)][0][0]) - 57) % 12)
                    for nn in (lead, lead + 12):
                        p.add(t + 3.0, 0.9, nn, 74, loose=0.004, feel=4)
    return p


# ---------------------------------------------------------------- funk houses
# The band above is the James Brown model, the one Ryan approved by ear; it keeps every second chart. The others, from the
# second pass in ../RESEARCH-funk.md: The Meters (organ, bass and drums only: linear drums, an organ played like a
# drum, a bass that is never on the backbeat), Tower of Power (a bass of running sixteenths, half of them dead notes;
# displaced snare accents; the horns), and the Headhunters (electric piano and clavinet, a two-bar bass figure, congas).
FUNK_JB, FUNK_METERS, FUNK_TOWER, FUNK_HEAD = 0, 1, 2, 3


def funk_house(song):
    return (FUNK_JB, FUNK_METERS, FUNK_JB, FUNK_TOWER, FUNK_JB, FUNK_HEAD)[song.fam]


def funk_drums(chart, song, seed=1):
    h = funk_house(song)
    if h == FUNK_JB:
        return jb_drums(chart, song, seed)
    p = Part(seed)
    for b in range(len(chart)):
        t, k = b * 4.0, b % 4
        if h == FUNK_METERS:                                          # linear: one sound to a step, the sixteenths shared round the kit
            kick = (0, 6, 10) if b % 2 == 0 else (0, 7, 10)
            snare = (4, 12) if b % 2 == 0 else (4, 14)
            ghost = (3, 9, 15) if b % 2 == 0 else (3, 9)
            for st in range(16):
                if st in kick:
                    p.add(t + st * 0.25, 0.2, KICK, 106 if st == 0 else 98, loose=0.004, feel=4)
                elif st in snare:
                    p.add(t + st * 0.25, 0.2, SNARE, 110, loose=0.004, feel=3)
                elif st in ghost:
                    p.add(t + st * 0.25, 0.1, SNARE, 28, loose=0.008, feel=5)
                else:
                    p.add(t + st * 0.25, 0.1, HAT, 84 if st % 4 == 2 else 62, loose=0.005, feel=7)
        elif h == FUNK_TOWER:                                         # the plain two and four given up for displaced accents
            kit(p, t, kick=[0, 3, 6, 10], snare=[4, 11] if b % 2 == 0 else [4, 12, 15], ghost=[7, 9, 13], hat=16, kv=100, sv=110, hv=(84, 60))
        else:
            kit(p, t, kick=[0, 7, 10], snare=[4, 12], ghost=[9, 15], hat=16, bark=[6] if k == 1 else [], kv=100, sv=106, hv=(84, 60))
    return p


def funk_bass(chart, song, seed=2):
    h = funk_house(song)
    if h == FUNK_JB:
        return jb_bass(chart, song, seed)
    p = Part(seed)
    sl = slots(chart)
    for i, (b, half, r, q, pedal) in enumerate(sl):
        whole = len(chart[b]) == 1
        if whole and half == 1:
            continue
        t = b * 4.0 + half * 2.0
        root, third, fifth, seventh, under, _ = bass_frame(song, sl, i)
        nb = sl[(i + (2 if whole else 1)) % len(sl)]
        nxt = bass_note(song.pc(nb[2] if nb[4] is None else nb[4]))
        change = nxt != root
        step = walk_into(song, nxt, 1)[0]
        fif, sev = root + fifth, root + (seventh if seventh != fifth else 12)
        if not whole:
            line = [(0.0, 0.5, root, 104), (0.75, 0.2, root, 80), (1.5, 0.4, step if change else fif, 86)]
        elif h == FUNK_METERS:                                        # never a note on the backbeat
            line = [(0.0, 0.5, root, 104), (0.75, 0.2, root, 80), (1.5, 0.4, fif, 88), (2.5, 0.4, sev, 86), (3.5, 0.4, step if change else root, 84)]
        elif h == FUNK_TOWER:                                         # running sixteenths on one pitch, every other one a dead note
            line = []
            for st in range(16):
                if st % 2:
                    line.append((st * 0.25, 0.07, root, 42))
                else:
                    line.append((st * 0.25, 0.2, step if st == 14 and change else root + 12 if st in (6, 14) and root + 12 <= 52 else root, 102 if st == 0 else 90))
        else:                                                         # a two-bar figure
            line = [(0.0, 0.7, root, 104), (1.5, 0.2, root + 12 if root + 12 <= 52 else fif, 82), (1.75, 0.2, sev, 80), (2.5, 0.4, root, 90), (3.0, 0.4, fif, 86), (3.5, 0.4, sev, 84)] if b % 2 == 0 else \
                   [(0.0, 0.7, root, 104), (2.0, 0.4, fif, 88), (2.5, 0.2, sev, 82), (2.75, 0.2, root + 12 if root + 12 <= 52 else fif, 80), (3.5, 0.4, step if change else root, 84)]
        for beat, length, nn, vel in line:
            p.add(t + beat, length, nn if nn <= 55 else nn - 12, vel, loose=0.004, feel=5)
    return p


def funk_clav(chart, song, seed=3):
    return jb_clav(chart, song, seed) if funk_house(song) in (FUNK_JB, FUNK_HEAD) else Part(seed)


def funk_horns(chart, song, seed=4):
    return jb_horns(chart, song, seed) if funk_house(song) in (FUNK_JB, FUNK_TOWER) else Part(seed)


def funk_rhodes(chart, song, seed=5):
    return jb_rhodes(chart, song, seed) if funk_house(song) in (FUNK_JB, FUNK_HEAD) else Part(seed)


def funk_organ(chart, song, seed=6):
    h = funk_house(song)
    if h in (FUNK_JB, FUNK_TOWER):
        return jb_organ(chart, song, seed)
    p = Part(seed)
    if h == FUNK_METERS:                                              # the organ as a drum: three short jabs a bar, none of them on a beat
        _touches(p, chart, song, ((0.5, 0.14, 72), (1.75, 0.14, 66), (2.75, 0.14, 68)), 57, 74)
    return p


def funk_congas(chart, song, seed=7):
    """The Headhunters' percussion bed: congas running sixteenths under everything."""
    p = Part(seed)
    if funk_house(song) != FUNK_HEAD:
        return p
    for b in range(len(chart)):
        for st in range(16):
            key, vel = (CONGA_SLAP, 76) if st == 4 else (CONGA_OPEN if st == 12 else CONGA_LOW, 78 if st == 12 else 70) if st in (12, 14) else (CONGA_MUTE, 54 if st % 4 == 0 else 40)
            p.add(b * 4.0 + st * 0.25, 0.15, key, vel, loose=0.006, feel=6)
    return p


def smooth_bass(notes):
    """No leap of more than an octave: a note that far from the one before it is moved an octave towards it, when that
    keeps it on the instrument (28-52). The lead-in notes are written in the bottom octave whatever the line was doing."""
    out = []
    for s_, l, n, v in sorted(notes):
        if out:
            prev = out[-1][2]
            if n - prev > 12 and n - 12 >= 28:
                n -= 12
            elif prev - n > 12 and n + 12 <= 52:
                n += 12
        out.append((s_, l, n, v))
    if len(out) > 2:                                                  # the chart loops: its last note leads back to its first,
        s_, l, n, v = out[-1]                                         # so it takes the octave that sits best between its two neighbours
        before, first = out[-2][2], out[0][2]
        best = min((x for x in (n - 12, n, n + 12) if 28 <= x <= 52), key=lambda x: (max(abs(x - before), abs(first - x)), abs(x - n)))
        out[-1] = (s_, l, best, v)
    return out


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
             'families': [{'name': 'James Brown'}, {'name': 'Meters', 'tempo': 92, 'swing': (0.57, 0.5)}, {'name': 'James Brown'},
                          {'name': 'Tower of Power', 'tempo': 104, 'swing': (0.52, 0.5)}, {'name': 'James Brown'}, {'name': 'Headhunters', 'tempo': 96}],
             'sits_out': ('clav', 'horns', 'rhodes', 'organ', 'congas'),
             'parts': {'drums': funk_drums, 'bass': funk_bass, 'clav': funk_clav, 'horns': funk_horns, 'rhodes': funk_rhodes, 'organ': funk_organ,
                       'congas': funk_congas}},
    # Swing is wider at slower tempos and straighter at faster ones (measured on ride cymbals: 2.3 to 3.1 to 1 around 132, near
    # 3 to 1 on a ballad, under 2 to 1 by 200; 0.70 here is 2.3 to 1), and the comping instruments play straighter than the ride ('straighter').
    'jazz': {'tempo': 132, 'swing': (0.70, 1.0),
             'families': [{'name': 'medium swing', 'tempo': 132}, {'name': 'two-feel', 'tempo': 120, 'swing': (0.71, 1.0)}, {'name': 'modal', 'tempo': 144, 'swing': (0.69, 1.0)},
                          {'name': 'bossa', 'tempo': 132, 'swing': STRAIGHT}, {'name': 'ballad', 'tempo': 66, 'swing': (0.74, 1.0)},
                          {'name': 'jazz-funk', 'tempo': 100, 'swing': (0.53, 0.5)}, {'name': 'up', 'tempo': 200, 'swing': (0.63, 1.0)}],
             'straighter': ('piano',), 'sits_out': ('bass', 'ebass', 'piano', 'rhodes'),
             'parts': {'drums': jazz_drums, 'bass': jazz_bass, 'ebass': jazz_ebass, 'piano': jazz_piano, 'rhodes': jazz_rhodes}},
    'rock': {'tempo': 116, 'swing': STRAIGHT,
             'families': [{'name': 'muscle rock', 'tempo': 116}, {'name': 'boogie shuffle', 'tempo': 132, 'swing': SHUFFLE}, {'name': 'arena', 'tempo': 120},
                          {'name': 'four on the floor', 'tempo': 126}, {'name': 'slow burn', 'tempo': 96}, {'name': 'driving eighths', 'tempo': 138}],
             'sits_out': ('drums', 'drums80', 'gtr2'),
             'parts': {'drums': rock_drums, 'drums80': rock_drums80, 'bass': rock_bass, 'gtr': rock_gtr, 'gtr2': rock_gtr2}},
    'metal': {'tempo': 150, 'swing': STRAIGHT,
              'families': [{'name': 'gallop', 'tempo': 152}, {'name': 'thrash', 'tempo': 176}, {'name': 'half-time stomp', 'tempo': 116},
                           {'name': 'double kick', 'tempo': 160}, {'name': 'heavy drive', 'tempo': 132}],
              'parts': {'drums': metal_drums, 'bass': metal_bass, 'gtr': metal_gtr, 'gtr2': metal_gtr2}},
    'soul': {'tempo': 88, 'swing': (0.55, 0.5),
             'families': [{'name': 'Motown', 'tempo': 116, 'swing': (0.52, 0.5)}, {'name': 'Stax', 'tempo': 100}, {'name': 'Muscle Shoals', 'tempo': 92},
                          {'name': 'Hi', 'tempo': 84}, {'name': 'Philadelphia', 'tempo': 112, 'swing': STRAIGHT}, {'name': '12/8 ballad', 'tempo': 62, 'swing': STRAIGHT}],
             'sits_out': ('tamb', 'congas', 'piano', 'wurli', 'rhodes', 'organ', 'vibes', 'guitar', 'strings', 'horns'),
             'parts': {'drums': soul_drums, 'tamb': soul_tamb, 'congas': soul_congas, 'bass': soul_bass, 'piano': soul_piano, 'wurli': soul_wurli,
                       'rhodes': soul_rhodes, 'organ': soul_organ, 'vibes': soul_vibes, 'guitar': soul_guitar, 'strings': soul_strings, 'horns': soul_horns}},
    'jamband': {'tempo': 100, 'swing': (0.56, 0.5),                   # "very lightly swung sixteenths", as measured on a Grateful Dead passage
                'families': [{'name': 'rolling'}, {'name': 'lope'}, {'name': 'half-time'}],
                'parts': {'drums': jam_drums, 'bass': jam_bass, 'organ': jam_organ, 'piano': jam_piano}},
    'blues': {'tempo': 116, 'swing': SHUFFLE,
              'families': [{'name': 'Chicago shuffle', 'tempo': 108}, {'name': 'Texas shuffle', 'tempo': 126}, {'name': 'slow blues', 'tempo': 60, 'swing': STRAIGHT},
                           {'name': 'boogie', 'tempo': 124, 'swing': STRAIGHT}, {'name': 'rhumba', 'tempo': 110, 'swing': STRAIGHT}, {'name': 'half-time shuffle', 'tempo': 86},
                           {'name': 'flat tire', 'tempo': 132}],
              'sits_out': ('horns',),
              'parts': {'drums': blues_drums, 'bass': blues_bass, 'piano': blues_piano, 'organ': blues_organ, 'horns': blues_horns}},
    'jamaica': {'tempo': 76, 'swing': (0.58, 0.5),                    # no measurement exists; one programmer's figure is 62 percent on the sixteenths
                'families': [{'name': 'one drop', 'tempo': 74}, {'name': 'rockers', 'tempo': 78}, {'name': 'steppers', 'tempo': 80, 'swing': STRAIGHT},
                             {'name': 'rocksteady', 'tempo': 86}, {'name': 'ska', 'tempo': 124, 'swing': (0.62, 1.0)}],
                'sits_out': ('bass', 'ubass', 'organ', 'horns'),
                'parts': {'drums': jamaica_drums, 'bass': jamaica_bass, 'ubass': jamaica_ubass, 'organ': jamaica_organ, 'piano': jamaica_piano, 'horns': jamaica_horns}},
    'country': {'tempo': 110, 'swing': STRAIGHT,
                'families': [{'name': 'train beat', 'tempo': 112}, {'name': 'two-beat', 'tempo': 100}, {'name': 'country shuffle', 'tempo': 116, 'swing': SHUFFLE},
                             {'name': 'Bakersfield', 'tempo': 126}, {'name': 'outlaw', 'tempo': 96}, {'name': '12/8 ballad', 'tempo': 62},
                             {'name': 'country rock', 'tempo': 118}],
                'sits_out': ('bass', 'ebass', 'pad', 'organ'),        # parts that are not in every family's line-up
                'parts': {'drums': country_drums, 'bass': country_bass, 'ebass': country_ebass, 'guitar': country_guitar, 'piano': country_piano,
                          'pad': country_pad, 'organ': country_organ}},
}


SMOOTH = {'rock', 'country', 'soul', 'jamaica', 'jazz', 'funk', 'blues'}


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
        amount, unit = fam['swing']
        if name in f.get('straighter', ()) and unit == 1.0:
            amount = max(0.5, amount - 0.05)                           # soloists and compers swing less than the ride cymbal
        raw = fn(chart, song).notes
        if name in ('bass', 'ebass', 'ubass') and feel in SMOOTH and not (feel == 'funk' and fam['name'] == 'James Brown'):
            raw = smooth_bass(raw)                                     # (the James Brown bass is left exactly as Ryan approved it)
        once = swing(raw, amount, unit)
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

# Rock, Metal, Soul, Jam Band: what the research says, as rules we can program

Gathered 2026-12-04 for the second round of bands. Method only: nothing here is copied from a transcription, and every step list in `make/band.py` is our own construction from these rules. Where a line says "measured", it comes from published measurements of records; "default" means ordinary teaching practice that no source pinned to a number.

Steps are counted 1 to 16 (1 e & a 2 e & a 3 e & a 4 e & a). Beats are steps 1, 5, 9, 13.

## Rock

- Kick on 1 and 3, snare on 2 and 4, cymbal in eighths. Straight feel.
- **Measured:** laid-back rock drummers put the snare about 17 ms late at 96 bpm (2.8 percent of a beat). Charlie Watts in 1967-73 averaged 2.4 percent late on beat two and 1.7 on beat four; other drummers of the time about 0.6. Beat two is later than beat four. Busy kick patterns go with later backbeats.
- **Measured:** records made without a click drift about 1.5 percent in tempo.
- Watts lifted the hi-hat off beats two and four. Bonham: kick-heavy grooves under a moving hi-hat, ghost notes as quiet as possible, an open-hat bark. Ringo: sparse, fills that do not end on a crash.
- Bass: complements the drums rather than copying them; a few notes; root on one with the kick, eighth-note roots, fifth or octave on the kick's pushes, an approach note into each change.
- Keys: piano in repeated chords with the hats, pushed an eighth early for syncopation; Hammond as a cameo that swells at peaks and leaves gaps. An organ can stand in for rhythm guitar (Jon Lord).
- Families used: straight eight; lifted-hat laid-back; kick-heavy with ghosts.

## Metal

- Drummers' own terms: normal time (snare on 2 and 4), half time (snare on 3 only), double time (snare on the "ands").
- **The gallop** is an eighth and two sixteenths on every beat: steps 1, 3, 4 / 5, 7, 8 / 9, 11, 12 / 13, 15, 16. It is not a triplet. Kick and bass share it.
- **The skank (thrash beat):** cymbal in eighths, kick on the beats, snare on the "ands".
- **Half-time breakdown:** quarter-note cymbal, snare on three, a syncopated kick in unison with the riff, silence between hits.
- Tight to the grid, even strokes, no swing. Fills end on a crash at beat one.
- Bass: doubles the riff in unison or at the octave, with a pick; consistent eighths or sixteenths; with no rhythm guitar, the bass is the riff.
- No keyboards in classic metal or thrash.
- Tempos: gallop 120 to 180; thrash 160 to 220.

## Soul

- **Motown:** the snare on all four beats, not played hard, the kick "in dialogue" with the bass; tambourine on two and four. Uptempo Motown runs about 110 to 150 bpm.
- **Stax (Al Jackson Jr.):** one and three on the kick, two and four accented, almost no fills, no crashes. The famous "delayed backbeat" is real on some records and absent on others (measured), so: 0 to 2.5 percent of a beat late.
- **Hi Records:** the hi-hat hand leaves the hat to hit a muffled floor tom together with the snare, softening the backbeat.
- **Bass after James Jamerson:** root, fifth and octave as the frame; a chord tone on the strong beat and a passing note on the weak one; the central rhythm is a dotted eighth and a soft sixteenth; "hit the one" with the kick, then answer; light touch, short notes. (He used chromatic passing notes; ours stay inside the mode, because the app teaches the mode.)
- **Bass after Duck Dunn:** chord tones plus the sixth, a one-bar groove repeated, few fills. A busy bass means sparse keys, and the reverse.
- Keys: short clipped chords, often off the beat; organ as soft held pads; two to four events a bar.
- Horns: staccato stabs on downbeats, in the spaces the rhythm parts leave; parallel sixths. Strings: high held pads.
- Families used: Motown four-on-the-snare; the Stax pocket; the soft Hi backbeat.

## Jam Band

- **Measured on one Grateful Dead passage:** "a relaxed 92 bpm with very lightly swung sixteenth notes". Long modal jams wander 75 to 100 bpm.
- A long vamp stays alive through rhythm, density and dynamics, not harmony: start, develop, climb to a new plateau, come down. Parts thin out to reset. Nobody leads for long.
- Two drummers never play the same part: one anchors, one layers.
- **Bass after Phil Lesh:** one scale per jam; short detached notes and rests; syncopation on the "ands"; the root is sometimes withheld on the downbeat and then landed with the drums; rarely the same bar twice; a counter-melody, never the riff.
- **Bass after Berry Oakley:** root to flat seven, root to octave, walking lines on the bridges, climbs at the peaks.
- Keys: organ pad that rises with intensity; piano answering in the gaps left by the bass.
- Families used: rolling and lightly swung; a lope with ghost notes; a half-time open feel (snare on three only).

## Free material we may use in the product

Only Google Magenta's Groove MIDI Dataset (CC BY 4.0, credit required): 1,150 real-drummer MIDI files, of which 341 are labelled rock, 63 soul (16 Motown), 58 punk, 160 funk. No metal and no jam label. Its drum mapping is not General MIDI. Not downloaded yet. No bass or keyboard collection with a clear commercial licence was found.

## Known gaps

- Shuffle families (half-time shuffle, the Allman shuffle, 12/8 soul) need a triplet grid; the part writers only have a sixteenth grid so far.
- No source gave measured ghost-note or backbeat velocities, or bass-against-kick timing. Those figures are defaults.
- Nothing method-level was found for several named players (Ian Paice, Mitch Mitchell, Lars Ulrich, Cliff Burton, Howard Grimes, Gregg Allman's organ).

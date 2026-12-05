# Blues rhythm section: what the research says, as rules we can program

Gathered 2026-12-04 for the Blues band (drums, upright bass, piano, organ; no rhythm guitar). Method only: nothing is copied from a transcription. "Stated" means a source spells it out; "default" means our own choice where sources were silent. Sources were thinner than for funk: most drum lessons keep their notation in pictures and video.

Shuffles are counted on a triplet grid: 12 steps to the bar, beats on 1, 4, 7, 10; the middle of each triplet is 2, 5, 8, 11; the last is 3, 6, 9, 12.

## The feels (families in `make/band.py`)

| Feel | Cymbal | Snare | Kick | Tempo |
|---|---|---|---|---|
| **Shuffle** (stated grid) | first and last of each triplet, beats accented | 2 and 4 | 1 and 3 | 92 to 130 |
| **Chicago double shuffle** | as above | both hands shuffle: the snare whispers every shuffle note under its own backbeat (stated: "all unaccented notes very soft") | 1 and 3, or all four softly | 90 to 140 |
| **Texas shuffle** | shuffled, or straight quarters | shuffled and ghosted, rimshots on 2 and 4 | all four beats (stated by three sources) | 100 to 150 |
| **Flat tire** (backwards shuffle) | shuffled | on the last of every triplet | on the beats | not stated; we use 132 |
| **Slow blues, 12/8** (stated grid) | every triplet, soft on 2nd and 3rd | 2 and 4 | 1, 3, and softly the last triplet of beat 3 | 40 to 75 |
| **Half-time shuffle** (stated grid) | first and last of each triplet | ghost notes in the middle of triplets 1, 2 and 4; the backbeat on beat 3 | 1 and the very last triplet | about 86 |
| **Rhumba blues** | ride in straight eighths | a rim click; toms answer like congas | with the bass on a three-note figure (1, the "and" of 2, 4) | not stated; we use 110 |
| **Boogie**, straight eighths | eighths | 2 and 4 | 1, 3, the "and" of 3 (default) | about 124 |

- Shuffle timing scales with tempo (measured on three expert drummers): keep the long-short ratio constant at any tempo. We use exact triplets.
- The kick sits on the beat and the snare slightly behind on 2 and 4 (stated). We put the backbeat about 10 ms late.
- No source gives velocities as numbers. Ours: accent about 110, ordinary hit about 95, soft about 60, ghost about 28.

## The shape of a chorus (stated)

- Bars 1 to 10 steady. A small cue into bar 5 (a light crash on one). A stronger cue into bar 9. A colour change around bar 11 (hi-hat to ride). Bar 12: a short fill that ends cleanly, then the top.
- The V chord in bar 12 is what tells everyone the top is coming; forms that end on I make players lose their place.
- For a loop: a one-beat fill at the end, nothing ringing over the bar line.

## Bass

- **The boogie line:** root, third, fifth, sixth going up; flat seven, sixth, fifth, third coming down. Root on beat one. In the shuffles each note is played twice, long-short.
- **The box:** root, fifth, flat seven, octave.
- **Minor chords:** root, flat third, fifth, flat seven.
- **Slow blues:** either the first and last triplet of each beat, or one long note per beat; a pickup on the last triplet into the next root (default).
- Willie Dixon's way: a deep, well-defined upright tone; patterns from the boogie-woogie left hand; lock into one pattern and vary only at the turnaround; when things heat up, simplify and lean on the root.
- A walking line floats over the shuffle; matching the kick grounds it.
- **Staying in the mode:** the usual blues walk-ups are chromatic. Ours take the nearest note of the mode instead (for example 6, flat 7, 8 in place of flat 7, 7, 8). The "sixth" of the boogie line is the note of the mode above the chord's fifth.

## Piano and organ

- Comp off the beat, with the odd "horn punch"; mix chords on the beat with chords that arrive an eighth early.
- With a bass player, stay out of the bass's register and off its roots: shells (third and seventh) around the middle of the keyboard.
- Fills belong in the gaps at the end of each four-bar line, up high; otherwise two or three notes at a time.
- Ninths and thirteenths are the dress-up notes.
- Organ: a soft held pad (third, seventh, ninth), Leslie slow for comping and fast at the turnaround. (We cannot switch the Leslie yet.)

## Free material

Google Magenta's Groove MIDI Dataset (CC BY 4.0) has only about four files labelled blues, all shuffles. Nothing else with a licence that clearly allows use in a product was found.

## Not found

- The exact sticking of the Chicago double shuffle (Sam Lay, Fred Below), where Chris Layton's "rub" falls, Earl Palmer's rhumba pattern, stop-time placement.
- Any measured long-short ratio for a blues shuffle.
- Anything specific on several named players (Odie Payne, S.P. Leary, Willie Smith, Johnnie Johnson, Lafayette Leake, Katie Webster).

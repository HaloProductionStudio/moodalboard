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

---

# Second pass: the bands, the instruments and the rooms (2026-12-04, deep research)

Sourcing note: line-ups and recording history are well documented; part-writing beyond what is above is mostly working practice and should be checked by ear.

## The houses

| House | Line-up | What marks it | Feel and tempo |
|---|---|---|---|
| **Chess Chicago** | two guitars, amplified harmonica, piano, upright bass, drums | drums forward ("drum, drum and more drum"), bass often barely audible, the snare carries the shuffle, harp plays long horn-like lines; one-chord vamps are part of the style | double shuffle about 100 to 130; slow 12/8 at 66 to 72 (documented) |
| **West Side** | guitar, one or two tenor saxes, piano, second guitar, bass, drums | minor twelve-bars, tremolo second guitar, sax pads, a rhumba verse breaking into a shuffle for the solo | slow minor 12/8 |
| **Texas** | trio, or guitar, piano, bass, drums; T-Bone adds trumpet and tenor | kick on 1 and 3, bass goes root to third with passing notes at each change; ninth chords | Texas shuffle about 115 to 135; slow 12/8 at 66 |
| **Stax (Albert King)** | guitar, Hammond or piano, rhythm guitar, electric bass, drums, trumpet, tenors, baritone | riff-led rather than twelve-bar; bass doubles the riff; a wallet taped to the snare; head arrangements | straight funk-blues about 85 to 105 |
| **B.B. King's band** | guitar, two tenors, trumpet, piano or organ, electric bass, drums | horn riffs and punctuation; the backwards ("flat tire") shuffle; the slow minor ballad with Wurlitzer and strings | shuffle; slow minor in four |
| **Jump / West Coast** | sax, bass, drums, piano and/or guitar; "three horns and a rhythm section" | jazz ride with a broken snare part, boogie bass, short horn riffs | about 140 to 190 |
| **Hooker / hill country** | guitar, perhaps a second guitar, drums, often no bass | one chord, a stomp on every beat | boogie about 120 to 170 |
| **British blues** | guitar, Hammond or piano, bass, drums, sometimes three horns | everything tracked at once, very loud guitar bleeding into the drums | shuffle, slow 12/8 |
| **New Orleans** | piano, tenor, baritone, bass, drums | the three-three-two figure played by bass, guitar and baritone in unison; straight, not swung; right-hand triplets on the piano | about 100 to 130 |
| **Soul-blues** | full brass and saxes, piano, guitar, bass, drums | trumpet-led hits and pads, arranged | shuffle and slow 12/8 |

Forms worth adding: the minor twelve-bar (i i i i | iv iv i i | bVI V i i), the quick change, several eight-bar forms, stop-time (a hit on beat one of each bar with silence between, usually the first four bars).

## Instruments and tone

- **Bass:** upright into the early 1960s, then electric (Precision with flatwounds and a foam mute). Long notes when the drummer is on the ride, short notes when on the hi-hat.
- **Piano with a bass player (documented):** stay in the middle of the keyboard; left hand plays only the third and flat seventh; right hand a stack of fourths (the same shape serves I and IV); never play the shuffle bass line. Sit an octave away from the guitar, and only one of the two drives the rhythm. Leave fills to a horn when there is one.
- **Organ:** Hammond M3 or B3. Registrations (documented, Mike Finnigan): behind a soloist 80 3600 000; comping 88 8800 000 with the Leslie slow; rarely left on fast for long. Leslie fast for the last four bars only.
- **Harmonica:** cross harp for Mixolydian (harp a fourth above the key), third position for Dorian and minor blues; a bullet microphone into a small driven amp.
- **Horns:** one trumpet and a tenor or two, sometimes a baritone. The standard part is a two-bar riff repeated unchanged through the chorus; mostly unison or octaves, harmony saved for phrase ends and held notes; each change anticipated by a beat. Under a lead: nothing, then pads of third and seventh, then the riff, then shout figures.

## The rooms

- **Chess:** hard, edgy, voices and drums forward; slapback of roughly 100 ms; echo chamber (the bathroom and "sewer pipe" stories are lore). Mono.
- **Sun:** mono, the whole band in one room, tape slap made between two machines.
- **Stax:** dry close drums in a small booth, one overhead, bass, kick and snare sharing a track; "big, deep yet raw".
- **Later records:** short plate (under a second) on most things; one microphone per amp; little or no compression.
- Slapback in general: 60 to 250 ms with no repeats.

## Leaving room for the guitarist

The one documented play-along convention is Jamey Aebersold's: rhythm section only, piano and bass on opposite sides so either can be turned down, a count-off. Common complaints about backing tracks (practice, unsourced): stiff shuffles, parts that never vary, a keyboard in the guitar's register, no ending.

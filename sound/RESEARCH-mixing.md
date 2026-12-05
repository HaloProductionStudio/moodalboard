# Mixing the bands: published practice, as settings we can code

Gathered 2026-12-04 after the first automatic Rock and Metal mixes came out with 70 to 80 percent of their energy below 150 Hz (the Funk mix Ryan approved by ear has about 33). The settings in `make/render.py` (`TONE`, `MASTER_HP`, the levels in `BANDS`) come from here. Nobody has listened to the result yet except by measurement: Ryan's ear is the judge.

"Widely repeated" means two or more independent sources; "one engineer" means a single person's preference.

## Kick and bass sharing the bottom

- Widely repeated: one of them lives below about 80 Hz, the other at 80 to 250 Hz. Kick low, bass above is the default; it can be the other way round.
- One engineer: in a driving groove the kick's 60 to 70 Hz gets priority; in metal the bass can sit a little deeper because the kick lives on its click.
- High-pass corners, widely repeated: kick 30 to 40 Hz, bass 30 to 50 Hz. Metal (one author, Mynett in Sound On Sound): kick 60 to 80 Hz, bass 60 Hz, nothing boosted at 20 to 60 Hz, the whole mix filtered below about 40 to 60 Hz.
- Everything that is not kick or bass: high-pass at 70 to 80 Hz.
- Ducking the bass from the kick: 2 to 3 dB at most; some engineers never do it for bass guitar. We do not duck.

## Drums

- Kick boxiness: cut somewhere in 200 to 600 Hz (rock: 160 to 220 Hz; metal: 250 to 450 Hz).
- Kick click: 3 to 4 kHz; for fast double kick also 7 to 8 kHz.
- Snare: body 120 to 250 Hz, crack 3 to 6 kHz.
- Cymbals and overheads in metal are high-passed up to 400 to 550 Hz and left uncompressed.
- **Sampled kits** (Mike Senior): their kicks are built to impress alone. Cut their low end, skip the "sub kick" channels, control dynamics with velocity, not compression.

## Bass

- Rock (one engineer): high-pass 30 Hz, a lift at 100 to 120 Hz, a wide cut around 500 Hz, presence at 4 to 5 kHz. The part that reads on small speakers is 220 to 300 Hz.
- Metal: high-pass 60 Hz, low-pass 7 to 8 kHz, cut 200 to 450 Hz, presence 2 to 3.5 kHz, and a **separate driven layer band-limited to about 300 Hz to 3 kHz**: that is what makes the bass audible on small speakers.

## Keys, horns, strings

- Organ: fullness 80 Hz, body 240 Hz, presence 2 to 5 kHz. Piano: presence 3 to 5 kHz.
- The guitar's own region is 2 to 5 kHz. Keep the organ in the octaves below it (one engineer cut the organ 2 dB at 2.7 kHz to clear a guitar). Guitars are high-passed at 80 to 120 Hz, so the keys can stop there too.
- Horns: fullness 120 Hz, honk 500 Hz. Strings: fullness 240 Hz.

## Soul and jam band

- Soul: the kit treated as one instrument (often one to three microphones), bass taken direct, horns blended as a section, little compression. Few numbers exist.
- Jam band and live feel: more overhead, less close microphone; levels and panning before any EQ; avoid heavy compression; a slightly leaner tone overall. No numbers found.

## How much low end a mix should have

- No source publishes a per-style target for energy below 150 Hz.
- Studies of hit records: the spectrum falls about 4.5 to 5 dB per octave from roughly 100 Hz to 4 kHz, with a steep cut below about 60 Hz.
- Our own arithmetic on that model: 39 to 59 percent of the energy below 150 Hz, depending on where the bottom starts. Funk (approved) reads 33 percent; Rock now reads about 49, Metal about 49.

## Mix bus

- Widely repeated: 1.5:1 to 2:1, 1 to 3 dB of gain reduction. Metal: no more than 2:1 and 3 to 4 dB.
- We use a soft ceiling instead of a compressor (the loudest hits are rounded off), and a high-pass on the whole mix at 30 Hz (39 Hz for metal).

## Not found

- Any published level relationship in dB between snare, kick and cymbals.
- Numbers from several engineers asked about by name (Sneap, Richardson, Kramer, Johns, Schmitt, Scheps).
- A loudness or dynamic-range target for backing tracks.

Main sources: Sound On Sound ("Mixing Metal", "Making Modern Metal", "Mix Tips: Kick and Bass", "Mixing Bass", "Mixing DI Bass Guitar", "Mixing Virtual Drums", engineer interviews), Nail The Mix and URM Academy articles, iZotope's learning pages, ProSoundWeb. Full link list is in the session transcript of 2026-12-04.

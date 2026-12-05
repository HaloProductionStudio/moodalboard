# Open-source scout: what exists, so we do not reinvent the wheel

Asked for by Ryan on 2026-12-04 ("research github, research open source projects, see whats out there"). Nothing here has been adopted or downloaded yet: this is the report, and each adoption needs his go. Licence rule used: MIT, BSD and Apache code may be ported with credit; GPL, LGPL and AGPL code may only be read for method (or run as a separate tool); no licence means read-only.

## Part A: backing-band generators (done; six projects read at source level)

**Verdict: keep our own engine, turn each feel into data, and port specific pieces from the two MIT projects.** No project is worth adopting whole. The mature ones are copyleft, none covers hard rock or metal, and our bass and comping rules already go further than the oldest and biggest of them. The gap in ours is structure (fills that are aware of the form, pushed chords, clean endings, feel that changes with tempo), not content.

| Project | Licence | What it is | Use for us |
|---|---|---|---|
| MMA (Musical MIDI Accompaniment), Bob van der Poel | GPL-2 | Python; about 2,000 text "grooves"; the classic | Method only. Several of its style libraries are converted from Casio, Zoom and Yamaha keyboards, so the data is not safe either. |
| JJazzLab | LGPL | Java; a database of human-played walking-bass phrases, fitted to the chart; reads Yamaha style files | Method only. Its tempo-dependent swing table and its bar-line "junction" rule are worth re-implementing. |
| Impro-Visor, Bob Keller | GPL-2 | Java; bass lines from a small grammar (bass note, chord tone, scale step, approach, next chord's bass) | Method only; the grammar idea is tiny. |
| OpenStand | AGPL-3 | TypeScript, very active; the closest thing to MoodalBoard's band; 36 styles as data | Method only. Good ideas: two-bar grooves that only change on their first bar, an ending slot, anticipated comp hits. |
| JAMTRACK FM-1 | **MIT** | C; drum, bass and comp styles as plain text step grids with accents, ghosts and "maybe" hits; an energy level 0 to 4 | **May be ported.** 28 grooves, 24 bass styles, 24 comp styles (rock, punk, funk, shuffles, Motown, one drop, rockers, train beat, disco). Its author states no other product's patterns are in it. |
| backingtrack | **MIT** | Python; guitar-practice backing tracks, built exactly the way ours are (rules, MIDI, sampled render) | **May be ported.** A rhythm-guitar vocabulary (down, up, chop, palm mute, power chord, boogie dyads), section fills, a final clean-up pass. |

Also useful: **tonal**'s voicing module (MIT, JavaScript) for keeping chord voicings out of a soloist's range; the **Groove MIDI Dataset** (CC BY 4.0) for real-drummer timing.

### The ten things worth taking (each traced to code that was read)

1. Step grids as text with dynamics and probability, plus an energy level that thins or thickens the kit (JAMTRACK, MIT).
2. Composed drum fills: one-beat cells with a crescendo, hats cleared, crash and kick on the next downbeat; a fill replaces the groove from its first hit instead of piling on top (JAMTRACK and backingtrack, MIT).
3. Pushed chords: a hit in the last eighth before a change takes the next chord; held notes stop or re-trigger at the change (JAMTRACK, MIT; refinement from JJazzLab).
4. Approach and passing notes in the bass with a guard for "same bass next, use a chord tone" and passing steps taken from the key (JAMTRACK, MIT). This matches our in-mode rule.
5. The bar-line rule: never repeat the last pitch across the bar line (method, JJazzLab).
6. Register control: start each chord near where the line already is, and push back gently from the edges of the instrument's range (method, OpenStand and Impro-Visor).
7. Feel that depends on tempo: swing ratio, how far ahead or behind, note length and looseness as curves over bpm; looseness halved on downbeats; a different lean per drum (method, JJazzLab).
8. A voicing engine with low-interval limits and "stay under the soloist" (tonal, MIT), plus penalties for semitone clashes inside a chord (method, MMA and JJazzLab).
9. A final clean-up before rendering: one note per guitar string, one note at a time on the bass, no overlapping repeats of the same pitch (backingtrack, MIT; MMA method).
10. Patterns stored by chord length (one beat, two beats, a bar), so mid-bar changes and odd bars always have a pattern (method, OpenStand and Impro-Visor).

For endings, every project that handles them uses a dedicated last slot (a long bass root, a rung chord, crash and kick) rather than cutting a pattern short.

Repos: github.com/infojunkie/mma · github.com/jjazzboss/JJazzLab · github.com/Impro-Visor/Impro-Visor · github.com/canbmaj7/openstand · github.com/Philip-Bos/jamtrack-fm1 · github.com/wdog/backingtrack · github.com/tonaljs/tonal

## Part B: open sample libraries and loops (done; licences read, nothing downloaded or listened to)

**Verdict: drums, bass, piano, electric piano and solo horns all exist under licences that let us ship them. Convincing overdriven rhythm guitar does not, and neither do a clavinet, a sampled Hammond, a Precision bass or a soul horn section.**

"Ship" below means: may we put the samples themselves inside a public, partly paid app. CC0 = no conditions. CC BY = yes, with a credit line.

| Role | Best open picks | Licence | Notes |
|---|---|---|---|
| Rock / metal drums | DrumGizmo **MuldjordKit** ("a metal or rock kit"), **DRSKit** (vintage, "jazz to rock"), **CrocellKit** | CC BY 4.0 (credit: "Drum samples provided by DrumGizmo.org") | Multi-microphone, hundreds of MB before trimming |
| Drums, no credit needed | Karoryfer **Big Rusty Drums** (big 1980s kit, rough), **Virtuosity Drums** (jazz kit plus congas, cowbell, tambourine), **Swirly Drums** (brushes) | CC0 | Best fit for blues, soul and jazz |
| Electric bass | Karoryfer **Growlybass** (Jazz Bass, direct, 4 dynamic layers x 4 alternates), **Black And Blue Basses** (fingered and picked) | CC0 | No open Precision bass found |
| Upright bass | Karoryfer **Meatbass**, D. Smolken double bass | CC0 | |
| Piano | **Salamander Grand** (16 dynamic layers), VCSL uprights and grands | CC BY 3.0 / CC0 | |
| Rhodes, Wurlitzer | **jRhodes3d** (1977 Mark I), Greg Sullivan E-Pianos | CC BY (jRhodes changed from non-commercial to CC BY on 22 Nov 2026) | |
| Solo horns, strings | VSCO 2 Community Edition (trumpet, trombone, string sections), Karoryfer Weresax and Bear Sax | CC0 | A soul section would have to be layered from solos; no falls or shakes |
| **Clean electric guitar, to be amped** | **Geoff's Guitar DI** (humbucker, direct, has palm mutes; brand new, unproven), Karoryfer Emilyguitar (CC0, no palm mutes), FreePats Fender DI (CC0, sustain only) | CC BY 4.0 / CC0 | The weak spot |
| Raw guitar recordings to cut up | **Guitar-TECHS** dataset: three professional players, direct plus amp microphone, single notes, chords, palm mutes | CC BY 4.0 | 4 GB; would need to be turned into an instrument |
| General MIDI fallback | FluidR3 / MuseScore General sound banks | MIT | Their distorted guitars are the weakest part |

**Loops:** very little is usable.
- The **Groove MIDI Dataset** (CC BY 4.0) is the prize: 341 rock, 160 funk, 101 jazz, 63 soul, 58 punk, 20 reggae and 4 blues drum performances by real drummers, as MIDI. Its audio is an electronic kit, so the value is the performances, played through a better kit.
- Freesound has a few dozen CC0 acoustic drum loops and three CC0 distorted-guitar riff loops in total.
- No full-band multitrack set may be shipped: every one is research or education only.

**Licence traps met along the way:**
- "Free" is not "redistributable": MusicRadar's SampleRadar, Looperman, 99Sounds, Pianobook, Spitfire LABS and the Philharmonia samples all allow use in music and forbid passing the samples on.
- Share-alike kits (AVL Drumkits, Salamander Drumkit) would force anything we edit to be shared the same way.
- Some "CC BY" datasets were themselves rendered from commercial libraries (StemGMD, Slakh): not safe.
- Second-hand "public domain" labels with no licence file (SM Drums, Splendid Grand).

Hubs worth knowing: github.com/sfzinstruments (73 instrument repos, mostly CC0 or CC BY), github.com/freepats (nearly all CC0), drumgizmo.org.

## Part C: guitar tone, and playing a band live in the browser (done; source read, nothing run or listened to)

### Legit overdriven guitar

**The finding that matters: the ceiling is set by the raw guitar recording, not by the amp.** Commercial rhythm-guitar libraries are made by recording real palm mutes and chords on every fret and then amping them. No open guitar sample set has palm mutes, and no open project does "MIDI rhythm guitar to amp" end to end.

| Route | What it is | Licence position | How it would sound (judgement, untested) |
|---|---|---|---|
| **Ryan's own DI + Neural Amp Modeler, rendered offline** | About an hour recording clean palm-muted chugs, sustained power chords and stabs on each root, a few takes each; run them through a capture of a real amp; the app plays the amped chord samples | Fully ours if the amp capture is his own (the trainer is MIT) | The best available per megabyte: chugged eighths and held power chords should pass under a live player. Slides, bends and single-note riffs will not convince. |
| Open DI samples (FreePats Fender set, CC0) + amp model | Same pipeline, someone else's clean notes, mutes faked with a short envelope | Clean | Weaker: no real palm mutes |
| A classic waveshaper-EQ-cabinet chain | Old-style amp simulation in a few audio nodes | Clean | Fizzier, less like an amp |
| Amp model running live in the browser (NAM compiled to WebAssembly, MIT, 415 KB) | Any voicing, switchable tones, in the app itself | Engine is MIT; the tone files are the problem | Works today; needs a tone we are allowed to ship |

- **Tone files (amp captures) from TONE3000 may not be bundled or redistributed** without written permission from both the uploader and the site. Capturing his own amp, or using a capture only offline and shipping the rendered audio, are the clean routes.
- No guitar cabinet impulse response with a verified open licence was found. A full-rig capture (amp and cabinet together) needs none.
- Models run at 48 kHz; a DC blocker after the amp, a short warm-up so playback does not start with a thump, and loudness normalisation to about -18 dB are the details the projects all handle.

### Playing the band live in the browser instead of shipping loops

Today's library is about 85 MB per feel because every chart and key is its own recording. The alternative is a small sampler in the app that plays drum, bass and guitar samples from note data: **about 5 to 6 MB once, for every chart, key and tempo.**

| Approach | Download | Any chart, key, tempo | Effort (rough) |
|---|---|---|---|
| Today: full-mix loops from the NI library | 85 MB per feel | No: each is pre-rendered | done |
| **Own small sampler + open samples** (design ported from `smplr`, MIT) | about 5 to 6 MB once | Yes | 2 to 3 weeks |
| A General MIDI sound bank in SpessaSynth (Apache-2.0) | about 9 MB | Yes | less code, but General MIDI sound quality |
| Loops as stems, pitch-shifted in the browser (Signalsmith Stretch, MIT) | about a quarter of today | Keys only | about a week; drums must stay unshifted |

- This only works with samples we may ship, so it means open or self-recorded sounds, not the NI library. The NI-rendered loops and a live open-sample band can coexist: premium loops for some feels, a live band everywhere.
- Open sounds that look right for it: Karoryfer's CC0 drum kits and Growlybass (CC0, a Jazz Bass with four dynamic layers and four alternates), FreePats MuldjordKit (CC BY 4.0, described as a metal or rock kit; needs a credit line).
- The real limit on phones is memory once the samples are decoded, not download size.

### Offline tools

- `pysfizz` (BSD, a 1.5 MB Python package) can render MIDI through open SFZ instruments with no window, the same way we now render through Kontakt.
- Neural Amp Modeler has a command-line renderer (model + WAV in, WAV out).

Repos: github.com/sdatkinson/neural-amp-modeler · github.com/sdatkinson/NeuralAmpModelerCore · github.com/tone-3000/neural-amp-modeler-wasm · github.com/danigb/smplr · github.com/spessasus/SpessaSynth · github.com/Signalsmith-Audio/signalsmith-stretch · github.com/freepats/electric-guitar-FSBS-direct · github.com/sfzinstruments

## What this adds up to: the choices for Ryan

1. **Guitar for Rock and Metal.** The honest answer from every direction is the same: legit rhythm guitar comes from real recorded playing. Three routes, best first:
   - **Record it.** About an hour of his own clean chugs, held power chords and stabs on each root, re-amped through a capture of a real amp. We own every sample, it can ship inside the app, and it is the only route that reaches the sound he described.
   - **A commercial virtual guitarist we already own** (the Session Guitarist electric libraries, with Guitar Rig): being tested now from what is on this PC. Shippable only as part of a full mix.
   - **Open clean-guitar samples through an amp model:** possible, but no open set has convincing palm mutes yet.
2. **Loops or a live band.** The NI library gives the best sound but can only ever ship as finished mixes: about 85 MB per feel, one recording per chart and key. Open samples sound plainer but can ship as samples, so the app could play the band itself: about 5 to 6 MB once, any chart, key and tempo, and the looper, tempo control and "mute the bass" all become possible. The two can coexist.
3. **The part writers.** Keep ours, restructure each feel as data, and port fills, pushes, endings and the rhythm-guitar vocabulary from the two MIT projects.
4. **Real drummers' timing.** The Groove MIDI Dataset (free with credit) could replace hand-written drum grids with real performances for rock, funk, soul and jazz. It is a 3 MB download that needs his OK.

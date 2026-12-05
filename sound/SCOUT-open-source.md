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

## Part B: open sample libraries and loops

(pending)

## Part C: guitar tone, and playing a band live in the browser

(pending)

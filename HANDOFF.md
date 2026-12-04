# MoodalBoard handoff

Written 2026-12-04 in the early hours; updated the same afternoon with Ryan's first test. Start here next session.

## Where it stands

- The app is one file: `index.html`. Double-click it and it opens in Chrome. No install, no server.
- Everything is saved in this folder's own local git history. Nothing is pushed and nothing is public.
- `node test/selftest.js` passes (music data, CAGED areas, chord grips, lick moves).
- The domains moodalboard.com and modalboard.com are bought (GoDaddy) and point nowhere yet.

## What is in the app

- **Three views** (switch on the board frame, or key V): Rig (main), Sheet, Neck.
- **18 feel pedals in two channels.** Channel A: Blues, Rock, Country, Metal, Jazz, Funk, Soul, Jam Band, Reggae. Channel B: Fingerstyle, Classical, Flamenco, Latin, Gypsy Jazz, Bluegrass, Slide, Pop, Worship.
- **Seven pedals have content:** Rock, Jazz, Funk, Soul, Jam Band, Gypsy Jazz, Bluegrass. The other eleven sit on the board with a dark number light and say "not written yet".
- **Seven moods** (Sunny Home, Smoky Cool, Dark Fire, Wonder Dream, Front Porch, Heavy Heart, Shaky Ground), all twelve keys, each mood with its own colour.
- **CAGED** after the Dani Rabin (Marbin) approach: five areas up the neck, each named by the home chord's form, with four layers (Roots, Chord, Arpeggio, Scale). With an area on, chords and licks are re-fingered to stay inside it.
- **Looper:** Rec, Loop and Clear on the display. Records the room, loops it with no gap, 4 minutes at most.
- **Logo C ("Seven")** on the display, on the frame tab, and as the browser tab icon.

## Keys

| Key | Does |
|---|---|
| 1 to 9 | pick a feel pedal |
| Space or G | generate new changes |
| M / Shift+M | next / previous mood |
| Left / Right arrow | key down / up |
| C | channel A / B |
| A / Shift+A | next / previous CAGED area (cycles through "off") |
| V | next view |
| R | record (press again to end the take; the loop starts) |
| P | stop / start the loop |

## Ryan's morning test

1. **Looper with a real guitar.** This has only ever been tested with Chrome's pretend microphone. Press Rec; Chrome asks for the microphone; choose the StudioLive. Play a few bars, press Rec again, and the loop should start with no gap or click at the seam. Then try Loop (stop / start) and Clear. Use headphones or a direct guitar: echo cancelling is switched off on purpose so the guitar tone is not mangled.
2. **CAGED areas.** Press A to step through the five areas in a few moods and keys. Check the form names, the Roots / Chord / Arpeggio / Scale layers, and that chords and licks stay inside the lit area.
3. **Chord diagrams.** The dots are now bright pink with a thin ring on each chord's own root. Was "that gray is losing me" fixed?
4. **Logo C** at its real size in all three views. No refinement rounds have been done.
5. **The content itself.** The changes, licks and voicings for the seven live feels are a first draft nobody has heard yet.

## Ryan's first test (reported 2026-12-04 afternoon)

Several hours solo, plus a lesson with a new bass student. Not every feel or mood tried. "Overall super fun"; Funk was the favourite.

| What he said | What was found | Status |
|---|---|---|
| Looper is the biggest friction: every Rec press went to the browser's approval screen, then Rec had to be pressed again. Wants record with no count-in: start at the first sound, end at the last sound, trimmed automatically. | Opened as a file, Chrome cannot remember the microphone approval. The app also lets go of the microphone after 3 idle minutes or when the tab is hidden, so the question comes back. | Needs a go |
| Metal was the most off: Phrygian + Metal gave maj7 and min7 jazz chords. | Metal has no content. Its pedal only shows a brief message and leaves the previous feel's chords on screen. | Needs a go |
| The lick traced on the neck is useless; he does not want that approach. Better content is needed in those sub screens. | The trace is one feature in all three views. | Remove on go; replacement open |
| The chord-change area and similar areas should take a palette that fits each mood. Could the colour wheel / torus idea be applied to the notes? | Not started. Look test first. | Needs a go |
| Bass fretboard option. | Bass strings are the guitar's low four, so areas and scale layers carry over. | Needs a go |
| Save favourite progressions and recordings. | Can be kept on the device with no account. | Needs a go |
| A screen with every chord and extension for each mood, where the user picks their own progression. | Not started. | Needs a go |
| Built-in beats and chord accompaniment per feel from the Native Instruments library; full suite is the premium product, a lot free. | Library is on this PC (about 300 products, `D:\Vault
ative instrument libraries`), Studio One 7 and Kontakt 8 to render from. The licence for shipping that audio inside an app must be settled first. | Licence check, then a go |

Not yet heard from him on: CAGED areas, the pink chord dots, logo C.

## Open, for Ryan to rule

- Should the logo mark follow the mood colour (it does now), or stay one colour?
- Channel pairing (A plugged-in, B acoustic and roots) was Claude's proposal.
- The app opens on A Dorian + Funk with changes already made.
- Wonder Dream's mood colour sits close to the pink of the display lights.
- Newgrass has content but no pedal.
- Fonts: Thrash Burn (Rock), Sunday Blues (Blues), Funky Mirage (Jam Band), FUNK-JIVE (Funk) and Funky Signature (Reggae's signature line) are personal-use try-outs, and several other pedal names use Office fonts from this PC. Pay or swap before anything goes public. Details in `lab/fonts/LICENCES.txt`.
- Where the Country rider picture came from. The fallback is the tracing of Remington's bronze (public domain photo).

## Next phases (each needs its own go)

- Content for the eleven unwritten feels. By search demand: Blues, Fingerstyle, Country, Metal first.
- Artwork for the seven plain channel-B pedals.
- Marbin's triad approach on top of CAGED (one-note-per-string triads, inversions, upper structures), plus root-octave frames, arpeggio drills, pentatonic boxes per area.
- Sound: hear the chart.
- The website on moodalboard.com (modalboard.com redirects). The DNS clicks are Ryan's.
- The game layer (not yet defined).
- Phone layout, and Firefox and Safari checks.

## Notes for the next working session

- `index.html` layout: one `<style>`, the music data between `/*DATA-START*/` and `/*DATA-END*/` (the selftest reads that block), then the app code. One `state` object; every action changes it and calls `render()`.
- `lab/` holds the approved look test (`look2.html`), the logo test (`logo.html`) and proof screenshots (`lab/shots/`). `lab/build.js` is frozen; do not run it.
- `lab/fonts/` is not in git (personal-use fonts). The app loads its pedal lettering from there.
- Clean-load screenshots: `node C:/Halo/tools/web/shot.js`; values from the page: `node C:/Halo/tools/web/eval.js`.
- The Marbin method is used, never copied: no PDFs, tabs or diagrams of his, and he is credited in code comments only until Ryan says otherwise.
- Never use the word that sounds like "Moodal" with an "le" ending anywhere in this project: it is someone else's trademark.

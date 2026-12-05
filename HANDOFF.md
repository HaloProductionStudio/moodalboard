# MoodalBoard handoff

Written 2026-12-04 in the early hours; updated the same afternoon with Ryan's first test. Start here next session.

## Where it stands

- The app is one file: `index.html`. **Open it with `MoodalBoard.vbs`** (in this folder and on the Desktop). That starts a tiny local address, http://localhost:8377, and opens the app there, so the browser asks for the microphone once and remembers. Double-clicking `index.html` still works, but then the browser asks for the microphone every session.
- Everything is saved in this folder's own local git history. Nothing is pushed and nothing is public.
- `node test/selftest.js` passes (music data, CAGED areas, chord grips, lick moves).
- The domains moodalboard.com and modalboard.com are bought (GoDaddy) and point nowhere yet.
- **Sound, as of 2026-12-04 night:** all nine channel-A pedals (Blues, Rock, Country, Metal, Jazz, Funk, Soul, Jam Band, Reggae) have a band: 4,344 loops, 840 MB, on this PC only (`sound/tracks/`, not in git). Every chart in every mood and key finds its loop (checked in the app). Almost none of it has been heard by Ryan: see "The channel-A run" below. **Start the next session by asking what he heard.**

## What is in the app

- **Three views** (switch on the board frame, or key V): Rig (main), Sheet, Neck.
- **18 feel pedals in two channels.** Channel A: Blues, Rock, Country, Metal, Jazz, Funk, Soul, Jam Band, Reggae. Channel B: Fingerstyle, Classical, Flamenco, Latin, Gypsy Jazz, Bluegrass, Slide, Pop, Worship.
- **Eight pedals have content:** Rock, Metal, Jazz, Funk, Soul, Jam Band, Gypsy Jazz, Bluegrass. The other ten sit on the board dimmed, with a dark number light, and pressing one puts "not written yet, still on ..." across the display.
- **Seven moods** (Sunny Home, Smoky Cool, Dark Fire, Wonder Dream, Front Porch, Heavy Heart, Shaky Ground), all twelve keys, each mood with its own colour.
- **CAGED** after the Dani Rabin (Marbin) approach: five areas up the neck, each named by the home chord's form, with four layers (Roots, Chord, Arpeggio, Scale). With an area on, chords and licks are re-fingered to stay inside it.
- **Looper:** Rec, Loop, Snap and Clear on the display. No count-in: Rec arms, the take starts by itself on the first note, Rec again ends it, and the dead air at both ends is trimmed. Snap swaps the ending, from the same take, between "where the sound ends" and "on your last hit" (for landing on the next one, so the loop comes round in time). 4 minutes at most.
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
| R | arm the recorder (it starts on your first note); press again to end the take |
| P | stop / start the loop |
| E | Snap: swap how the loop ends |
| B | play / stop the band, when the chart on screen has one |
| F | keep the chart on screen in favourites, or take it out (the star beside the chart's name) |
| S | save the loop as a WAV file in Downloads |
| [ and ] | move a band-locked loop 5 ms earlier / later against the band (remembered on this computer) |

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
| Looper is the biggest friction: every Rec press went to the browser's approval screen, then Rec had to be pressed again. Wants record with no count-in: start at the first sound, end at the last sound, trimmed automatically. | Opened as a file, Chrome cannot remember the microphone approval. The app also let go of the microphone after 3 idle minutes or when the tab was hidden, so the question came back. | BUILT in phase 1 (2026-12-04). Real-guitar test owed. |
| Metal was the most off: Phrygian + Metal gave maj7 and min7 jazz chords. | Metal had no content. Its pedal only showed a brief message and left the previous feel's chords on screen. | BUILT in phase 1: Metal written (power chords and triads, never a seventh); empty pedals are dimmed and say so on the display. His ear owed. |
| The lick traced on the neck is useless; he does not want that approach. Better content is needed in those sub screens. | The trace was one feature in all three views. | REMOVED in phase 1. Licks are tab only. What goes in the sub screens is still open. |
| The chord-change area and similar areas should take a palette that fits each mood. Could the colour wheel / torus idea be applied to the notes? | Not started. Look test first. | Needs a go |
| Bass fretboard option. | Bass strings are the guitar's low four, so areas and scale layers carry over. | Needs a go |
| Save favourite progressions and recordings. | Can be kept on the device with no account. | Needs a go |
| A screen with every chord and extension for each mood, where the user picks their own progression. | Not started. | Needs a go |
| Built-in beats and chord accompaniment per feel from the Native Instruments library; full suite is the premium product, a lot free. | Library is on this PC (about 300 products, `D:\Vault
ative instrument libraries`), Studio One 7 and Kontakt 8 to render from. Licence read 2026-12-04, see below. | Ryan's call on the licence route, then a go |

Not yet heard from him on: CAGED areas, the pink chord dots, logo C.

### Favourites and saving a loop (built 2026-12-05 on Ryan's go: "Yes, build both")

Both were asks from his first test. Not yet used by him.

- **Favourites.** A star beside the chart's name in all three views (key F) keeps the chart on screen exactly as dealt: mood, key, feel, progression, chord colours, the licks showing and the CAGED area. A fourth display pane, **Favs** (Rig view), lists them newest first; press one to bring it back, × to remove it, and the "Removed ... put it back" row to undo the last removal. They live in this browser only (`localStorage`, key `mb.favs`, 200 at most): not on other browsers, not backed up, and a site at moodalboard.com will have its own separate list. Export and import are not built.
- **Save (looper, key S).** Writes the loop as a 16-bit WAV to Downloads, named after the chart the take was recorded over plus the time. It is his take as the looper cut it; the band is not in it. Recordings are not kept inside the app.
- Rules the code keeps (found by an independent review, seven defects fixed before commit): an entry this build cannot use (a feel or chord it does not know) is carried along and written back, never dropped; an unreadable list is copied to `mb.favs.bad` before anything is written; a press on a hollow star never deletes (another tab may have kept the chart already); the list keeps its scroll position through a redraw and a second delete within 400 ms is ignored, so the wrong row is not removed; a chart is refused at keep time if it would not come back on the next load.
- The nine keys under the display only just fit: key spacing, the looper's gaps and the level meter were narrowed to make room. Adding a tenth key will not fit without a redesign of that row.
- **Open for Ryan:** the display's top line is crowded. With the star and the Band key naming its feel, the left side is cut after the key and mode, losing the mood name and the feel.
- `save-loop-snippet.txt` in the project folder is a one-off console line that saves a take from a tab still running the build before the Save key existed. Delete it once he no longer needs it.

### Native Instruments licence, as read 2026-12-04 (a reading, not legal advice)

Source: NI End User License Agreement, version 2026-07-01, section 3.7, and NI's support article on commercial use.

- **Shipping NI samples or single notes inside the app so it can play any chord itself: forbidden.** The licence bars using the sounds "as a sound library for any kind of... sample-based product" and distributing individual samples.
- **Full backing tracks Ryan plays or programs with NI instruments and bounces to audio (drums + bass + keys together): probably allowed.** That is a music production, which the licence permits commercially. Not confirmed by NI for a play-along app.
- **Drum-only loops bounced from NI kits and shipped as files: grey, leaning risky.** NI bars making "loop libraries... or similar products" from its sounds. Free or paid makes no difference.
- **NI's own loops, grooves and expansion patterns bounced as they come: treat as forbidden.**
- Third-party Kontakt libraries each have their own terms; some are stricter.
- NI says nothing about apps or games. Anything not expressly granted needs NI's written consent (support form, or post to the legal department in Berlin).

### Looper: known limits after phase 1 (found in review, left for later)

- Tested with Chrome's simulated microphone and synthetic takes only. A real guitar through the StudioLive is the test that counts.
- Snap needs a clear last hit in the final four seconds of the take. If it cannot find one it says so and keeps the other ending.
- A new note has to be about 2.5 times louder than whatever is still ringing when Rec is pressed, or the take waits for the next one.
- An interface that sends the guitar on input 3 or higher is not heard (only the first two inputs are kept).
- Firefox and Safari are untested. Firefox may refuse the microphone when its sample rate differs from the output's.
- A four-minute stereo take uses a few hundred MB of memory while it is being cut. Fine on this PC; a phone may not manage it.

## Sound (started 2026-12-04)

Ryan's direction, in his words: "be creative, let's unleash the full power of what we have here". Two lanes, both wanted:

1. **NI lane, tailored to the lessons.** Our own code writes the band's parts as MIDI from the same chord chart the app shows; Kontakt plays them; a finished mix is bounced. Sound test 1 is Funk (his favourite feel).
2. **Suno lane, raw backing tracks.** Prompted in Suno on his Pro plan, which he says covers all commercial use. Not started. Read Suno's current terms before anything public.

**Sound test 1 result (2026-12-04):** the five A Dorian Funk charts are bounced (`sound/tracks/`, 9.6 s loops at 100 bpm). Ryan asked for horns and keys, then organ too, so the band is six pieces: Abbey Road 70s Tight Kit, Scarbee MM-Bass, Scarbee Clavinet, Session Horns Pro (Keyswitch patch, staccato on F#-1), Scarbee Mark I Rhodes, Vintage Organs B3. The first three-piece bounce had a silent bass on every low A and G (the Scarbee bass is written an octave up); fixed, and `render.py` now warns when a written note makes no sound. In the app, on A Dorian + Funk, a **Band** key appears in the display header (key B) and plays the loop for the chart on screen; it stops when the chart changes. Rig view only, local address or website only. Measured: seamless join, parts on the written steps, mix about -15 dB average. Ryan heard the six-piece on 2026-12-04: "sounds really great", no changes asked. Coverage is still only these five charts in A; widening it needs his go.

**"Do all of that in one go" (Ryan, 2026-12-04 evening), built the same day:**

1. Funk in all 12 keys and 2. in all seven moods: 37 charts, 444 loops, in `sound/tracks/funk/`.
3. A second feel: Jazz, as a trio (Abbey Road 50s kit with ride-cymbal time, the Kontakt factory Jazz Upright walking, The Grandeur piano comping). 36 charts, 432 loops, in `sound/tracks/jazz/`. Jazz was Claude's pick and its parts and sounds have NOT been heard by Ryan.
4. The looper is tied to the band: record a loop while the band plays and it is cut to whole bars (1, 2, 4, 8, 12 or 16) and kept in step with the band through any stop and start. The loop takes the shortest length that fits the chart and holds everything played (silence is added, playing is not thrown away). Snap does not apply to a locked loop. How tightly it sits depends on the audio delay the browser reports for his interface: his ear decides, and the [ and ] keys move it 5 ms at a time. Not yet handled: with the band coming out of open speakers, the band's own hits can start the take.

The Band key (B) now shows in all three views whenever a loop exists for the chart on screen.

Result: 876 loops (444 Funk, 432 Jazz), 146 MB, bounced in about 25 minutes with no silent notes and no rough joins; every note checked against its mode beforehand; app sweep of 15,924 redraws clean; an independent review of the band and looper-lock code found four real defects, all fixed. Owed from Ryan: his ear on Jazz (never heard), on Funk outside A Dorian, and on how tightly a locked loop sits.

How the NI lane works (all in `sound/`):

- `make/band.py` writes each feel's parts from a chord chart. Every passing and approach note is taken from the chart's mode. `python band.py` drops example `.mid` files in `sound/midi/`.
- `make/charts.js <feel>` exports every chart the app has for a feel to `charts/<feel>.json` (run again whenever the app's charts change).
- `make/check_parts.py` checks every note of every chart in every key against its mode and the instruments' reach.
- `make/kload.py "<instrument .nki>" <name>` loads an instrument into Kontakt with nobody at the mouse and saves it as `patches/<name>.kstate`. Options: `--settle=seconds`, `--snap=picture.png` (to read an instrument's panel and key switches).
- `make/render.py <feel>` bounces every chart in every key that does not exist yet (resumable; `--redo` to replace, `--modes`, `--keys` to narrow) and rewrites `tracks/index.json`, the list the app reads.
- `RESEARCH-funk.md` holds the rules the Funk parts are written from and which free material we may use.
- **Rendered audio is not in git** (`sound/tracks/` is ignored: about 170 MB for two feels). It lives on this PC and is rebuilt by `render.py`; a batch of 440 loops takes about half an hour.
- The renderer is the free tool `pedalboard` (Spotify), installed 2026-12-04 inside Claude's own Python only. Scripts must be run from a Claude session; they will not import from a normal terminal.
- Traps, each one cost time: Kontakt plays silence until the script has let it finish starting (`kload.pump`); a render with `reset=True` silences it again; the file drop must go to Kontakt's own inner panel; each Kontakt takes one to three minutes to start; basses are written an octave above their sound and are silent below their range (`SHIFT` in render.py); scripted "Session" instruments with a welcome screen (Session Bassist Upright) never finish loading unattended, so use plain sampled instruments.
- Licence rule built into `render.py`: only the full mix is kept, never single instruments.
- The whole model, when every feel has a band: about 440 loops and 85 MB per feel, so roughly 8,000 loops and 1.5 GB for 18 feels. Too big to ship inside the app; the app only fetches the loop on screen (about 190 KB), so the library belongs on storage beside the site.

### The channel-A run (2026-12-04 night, unattended at Ryan's word: "run everything for ALL pedals we have on this channel")

Every pedal on channel A now has a band. **None of what is listed here as new has been heard by anyone.** It was written from the research digests, checked note by note against the mode, and balanced by measurement against the Funk mix Ryan approved; his ear is the only judge.

| Pedal | Feels the charts are dealt (the Band key names the one playing) | Who is in the band | State |
|---|---|---|---|
| Funk | James Brown (every second chart, the band he approved), Meters, Tower of Power, Headhunters | drums, bass, clavinet, horns, Rhodes, organ, congas: each house its own line-up | 444 loops (bounced again; the loops he heard are in `tracks_old/funk-v1`) |
| Jazz | medium swing, two-feel, modal, bossa, ballad, jazz-funk, up | drums, upright or electric bass, piano or Rhodes | 432 loops, new |
| Blues | Chicago shuffle, Texas shuffle, slow blues, boogie, rhumba, half-time shuffle, flat tire | drums, upright bass, piano, organ, and now horns in four of the feels; a room for each | 468 loops, bounced again |
| Soul | Motown, Stax, Muscle Shoals, Hi, Philadelphia, 12/8 ballad | by house: tambourine, congas, vibes, clean guitar, piano, Wurlitzer, Rhodes, organ, strings, horns come and go | 480 loops, new (the first Soul he liked is in `tracks_old/soul-v1`) |
| Jam Band | rolling, lope, half-time | drums, bass, organ, piano | 540 loops (unchanged this run) |
| Country (new pedal) | train beat, two-beat, country shuffle, Bakersfield, outlaw, 12/8 ballad, country rock | drums, upright or electric bass, acoustic guitar, piano (slip-note fills), strings standing in for fiddle and steel, organ | 468 loops, new |
| Reggae (new pedal) | one drop, rockers, steppers, rocksteady, ska | drums, bass (upright for ska), organ bubble, piano bang, horns. The guitar chop is left to the player on purpose | 420 loops, new |
| Rock (redone) | muscle rock, boogie shuffle, slow burn (70s kit, one rhythm guitar on the left, the right side left open for the player); arena, four on the floor, driving eighths (80s kit with a plate on it, the guitar doubled left and right) | drums, bass, overdriven rhythm guitar. No keyboards | 504 loops, new |
| Metal (redone) | gallop, thrash, half-time stomp, double kick, heavy drive | drums, bass, two rhythm guitars (two separate performances, left and right) | 588 loops, new |

Result of the final bounce: 4,344 loops across nine feels, about 45 minutes with eight feels bouncing side by side, no silent notes and no rough joins reported; 483 loops sampled, every one the exact length its tempo and bar count give; the app finds a loop for every chart of every channel-A pedal in every mood and key (4,344 of 4,344); the Band key was pressed in a test browser on Country, Reggae, Rock and Soul and each played.

**First verdict (Ryan, 2026-12-05): "some real loud bass on this jazz track".** Measured: the Jazz loops carried far more low end than the Funk mix he approved, and much of it came from the kit's bass drum, not only the upright. Both are now trimmed under 150 Hz (`TONE` for jazz in `render.py`), the bass sits lower in every Jazz feel, and all 432 Jazz loops were bounced again. Which Jazz feel he was on is not known yet. Other feels that read bass-heavy on the same measure, left alone until he hears them: the Blues shuffles, some Country and Metal feels, the Meters and Tower of Power funk houses.

What changed underneath:

- **A part may sit out.** Each feel lists the parts that are not in every family (`sits_out` in `band.py`), so a house has its own line-up. `render.py` skips an instrument with nothing to play.
- **A room per family** (`FAMILY_MIX` in `render.py`): a reverb send with the bass kept out of it, how wide the picture is (the 1960s rooms are near mono), a presence lift (Motown) or a darker top (Stax, Hi), and per-family level changes. The numbers are first guesses from the research, set without hearing them.
- **The Band key shows the feel** ("Band · Stax"), and the list the app reads carries it (`fam`).
- **Jazz swing follows the tempo** (wider on the ballad, straighter when fast), and the piano swings a little less than the ride, as measured on records.
- `make/probe.py <patch>` maps a saved instrument key by key (which keys sound, how long, how bright, what pitch). `make/tune.py <feel>` plays one Dorian chart through every family, keeps the instruments in `sound/.work`, and `tune.py <feel> mix` re-balances from those in seconds.
- New saved instruments in `sound/patches/`: `ct_guitar` (factory Acoustic Picked), `g_funk`, `g_elek`, `g_jazz` (factory electric guitars), `tamb` (Drum Lab tambourine, key 58), `congas` (Cuba Conga Set: open 66, low open 54, muted 61, slap 67), `vibes`, `rock80_drums` (Abbey Road 80s Chrome), `organ_m3`, `fiddle`, `bari` (loaded, not yet used).
- **Trap:** `kload.py` must be given the instrument path with backslashes. With forward slashes Kontakt ignores the drop and nothing is saved.
- **Trap:** changing a feel's families changes its tempos, and the looper locks to the tempo in the list. After any change to families, bounce that feel again (`--redo`) before trusting `tracks/index.json`.
- The first Soul and Jazz loops (the ones Ryan played with) are kept in `sound/tracks_old/` (`soul-v1`, `jazz-v1`), not listed by the app. Putting one back is a folder move and `python render.py --index`, but the list will then carry the new families' tempos, so move the old `band.py` back with it or bounce again.
- Research the parts were written from: `RESEARCH-soul.md`, `RESEARCH-rock-metal.md`, `RESEARCH-jamaica.md` (with flamenco and classical notes for later pedals), `RESEARCH-jazz-gypsy-latin.md`, `RESEARCH-country-roots.md`, plus second passes in `RESEARCH-funk.md` and `RESEARCH-blues.md`.

An independent review of the new part-writing code (2026-12-04 night) found sixteen defects before the final bounce; all were fixed first: strokes of the same pitch running into each other (Rock shuffle, Metal stomp and thrash, the Country ballad guitar), a Reggae horn note held against the chord under it, long horn chords held across a chord change, bass lead-ins that jumped more than an octave (a smoothing pass now keeps every bass within about an octave of its last note, except the James Brown bass, left exactly as approved), a Tower of Power lead-in that never played, guide tones that were not the third and seventh, and others. The reviewer's check script is kept at `sound/make/audit.py` (`python audit.py <feel>`: overlaps, leaps, smears, off-grid notes).

**Rock and Metal guitars are an interim sound.** They are Kontakt's own two factory rock guitars (already amped; nothing else on this PC would load unattended: the Session Guitarist instruments stop at a welcome screen). Ryan said these two feels need tones that are legit. The research ranks the routes: (1) Ryan records his own DI chugs and power chords and they are re-amped, (2) a sampled DI guitar library made for this (Shreddage 3 Stratus about $149, Heavier7Strings about $199: purchases, his call), (3) amp captures over either. Hear one Rock and one Metal chart before deciding anything.

Not done in this run, on purpose: dub (needs echo throws written into the mix), the organ-trio and gypsy-jazz houses (no organ bass or gypsy rhythm guitar sample), Jam Band houses (Dead, Allman, Phish: researched, not written), the Suno lane, any download.

Queued by Ryan during the test, not started (each is its own piece of work):

- Lessons on Django Reinhardt for the Gypsy Jazz feel.
- Go back through all the free Marbin lessons for anything else that fits the board.
- "Get those tabs then translate into NI": turn lesson material into parts played by the NI instruments. Method only: other people's tabs and transcriptions are not copied into the product.
- He offered to answer any question about instrumentation: ask him.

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

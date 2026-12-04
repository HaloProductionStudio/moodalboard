// MoodalBoard self-test: checks the music data inside index.html without a browser.
// Run: node test/selftest.js          (add --verbose to print every progression and lick)
const fs = require('fs');
const path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const m = /\/\*DATA-START\*\/([\s\S]*?)\/\*DATA-END\*\//.exec(html);
if (!m) { console.error('DATA block not found'); process.exit(1); }
const api = new Function(m[1] + '; return {MODES, QUAL, STYLES, PALETTE, TUNING, OPEN_PC, keysFor, modeInfo, chordInfo, parseProg, parseTok, lickShift, renderTab, lickOutside, lickPitches, allLicks, pickLicks, capoTip, capoInfo, keyParts, degNote, degSemis, dressProg, dressOptions, progsFor, baseType, chordVoicing, progVoicings, masterShape};')();
const { MODES, QUAL, STYLES } = api;
const verbose = process.argv.includes('--verbose');
let fails = 0;
const fail = msg => { fails++; console.log('FAIL  ' + msg); };
const shapeText = v => v.frets.map(f => f == null ? 'x' : f).join(v.frets.some(f => f > 9) ? ' ' : '');

// Chords and lick notes that are meant to sit outside the mode. Anything else outside is a mistake.
const OUTSIDE_CHORDS = { 'dorian/jazz': ['b2:m11'], 'dorian/gypsy': ['5:7'], 'aeolian/gypsy': ['5:7'], 'aeolian/jazz': ['5:7'], 'aeolian/soul': ['5:7'] };
const OUTSIDE_LICKS = {
  'dorian/Tag with a blue note': ['b5'], 'dorian/Circling the 6th': ['b6'], 'dorian/Enclosure': ['7', 'b5'],
  'dorian/Half-step approaches': ['7', 'b5', 'b6'], 'mixolydian/Blues third': ['b3']
};

// 1. Spelling: every mode in all 12 keys uses seven different letters and no double accidentals.
console.log('--- Mode spelling (key names chosen per mode) ---');
MODES.forEach(mode => {
  const keys = api.keysFor(mode);
  keys.forEach(k => {
    const names = mode.degrees.map(d => api.degNote(k, d).strict);
    if (names.includes(null)) fail(`${mode.id} ${k}: needs a double accidental`);
    if (new Set(names.map(n => n && n[0])).size !== 7) fail(`${mode.id} ${k}: repeats a letter (${names})`);
  });
  if (!mode.degrees.includes(mode.char)) fail(`${mode.id}: characteristic degree ${mode.char} is not in the mode`);
  console.log(mode.name.padEnd(11), mode.mood.padEnd(12), keys.join(' '));
});

let progCount = 0, chordCount = 0, shapeCount = 0, lickCount = 0;
MODES.forEach(mode => {
  const keys = api.keysFor(mode), semis = mode.degrees.map(api.degSemis), charSemi = api.degSemis(mode.char);
  STYLES.forEach(s => {
    const id = mode.id + '/' + s.id;
    const progs = api.progsFor(mode, s);

    // 2. Every feel has enough progressions in every mode, with sane bar counts.
    if (progs.length < 3) fail(`${id}: only ${progs.length} progressions`);
    const outside = new Set();
    progs.forEach(p => {
      progCount++;
      const bars = api.parseProg(p.bars);
      if (![4, 8, 12].includes(bars.length)) fail(`${id} / ${p.name}: ${bars.length} bars`);
      if (!p.note) fail(`${id} / ${p.name}: no note`);
      bars.forEach(bar => { if (bar.length > 2) fail(`${id} / ${p.name}: more than two chords in a bar`); });

      // 3. Every colour a chord can take: quality exists, name is clean in all keys, and it stays inside the
      //    mode unless listed above.
      const toks = new Set();
      bars.flat().forEach(tok => api.dressOptions(s, mode, tok).forEach(t => toks.add(t)));
      toks.forEach(tok => {
        const t = api.parseTok(tok);
        if (!(t.q in QUAL)) { fail(`${id} / ${p.name}: unknown quality "${t.q}" in ${tok}`); return; }
        if (api.chordInfo('A', mode, tok).outside) outside.add(t.deg + ':' + t.q);
        chordCount++;
      });

      // 4. The dresser itself returns only explicit chords, and the same degree keeps one colour per progression.
      for (let i = 0; i < 6; i++) {
        const dressed = api.dressProg(s, mode, bars, Math.random);
        const seen = {};
        dressed.flat().forEach(tok => { const t = api.parseTok(tok); if (!(t.q in QUAL)) fail(`${id} / ${p.name}: dresser produced ${tok}`); const k = t.deg; (seen[k] = seen[k] || new Set()).add(t.q); });
        if (!mode.own) Object.keys(seen).forEach(k => { if (seen[k].size > 1) fail(`${id} / ${p.name}: degree ${k} got two colours`); });
      }

      // 5. Chord shapes in every key: a shape exists, sounds only chord tones, has the 3rd and the naming
      //    note, and fits under one hand.
      keys.forEach(k => {
        api.progVoicings(s, mode, k, [[...toks]]).forEach(({ tok, v }) => {
          shapeCount++;
          const where = `${id} ${k} ${tok}`;
          if (!v) { fail(where + ': no shape'); return; }
          const c = api.chordInfo(k, mode, tok), want = new Set(c.tones.map(x => x.pc)), t = api.parseTok(tok);
          if (/undefined|\?|null/.test(c.name + c.rn + c.tones.map(x => x.name).join(''))) fail(`${where}: bad name ${c.name}`);
          const played = v.frets.map((f, i) => f == null ? null : (api.OPEN_PC[i] + f + v.capo) % 12).filter(x => x != null);
          if (played.some(pc => !want.has(pc))) fail(`${where}: ${shapeText(v)} sounds notes not in ${c.name}`);
          if (new Set(played).size < (t.q === '5' ? 2 : 3)) fail(`${where}: ${shapeText(v)} has too few different notes`);
          const rootPc = api.degNote(k, t.deg).pc, iv = QUAL[t.q].iv, namePc = (rootPc + iv[iv.length - 1]) % 12;
          if (!played.includes(namePc)) fail(`${where}: ${shapeText(v)} is missing the note that makes it ${c.name}`);
          if (iv.includes(3) && !played.includes((rootPc + 3) % 12)) fail(`${where}: ${shapeText(v)} has no minor 3rd`);
          if (iv.includes(4) && !played.includes((rootPc + 4) % 12)) fail(`${where}: ${shapeText(v)} has no major 3rd`);
          if (t.bass && v.fam === 'open' && played[0] !== api.degNote(k, t.bass).pc) fail(`${where}: ${shapeText(v)} bass note is wrong`);
          const fretted = v.frets.filter(f => f > 0);
          if (fretted.length && Math.max(...fretted) - Math.min(...fretted) > 4) fail(`${where}: ${shapeText(v)} stretch too wide`);
          if (v.frets.some(f => f != null && (f < 0 || f > 14))) fail(`${where}: ${shapeText(v)} off the neck`);
          if (v.capo && !v.shapeName) fail(`${where}: capo shape has no name`);
        });
      });
      if (verbose) console.log(`${id.padEnd(22)} ${p.name.padEnd(26)} ${api.dressProg(s, mode, bars, Math.random).map(b => b.map(t => api.chordInfo('A', mode, t).name).join(' ')).join(' | ')}`);
    });
    const want = (OUTSIDE_CHORDS[id] || []).slice().sort().join(','), got = [...outside].sort().join(',');
    if (want !== got) fail(`${id}: outside chords expected [${want}] got [${got}]`);

    // 6. Licks: only the listed notes fall outside the mode; signature licks play the mode's own note; every
    //    lick lands on playable frets in every key with a clean tab; three licks come back per stomp.
    const licks = api.allLicks(mode, s);
    if (licks.filter(l => l.sig).length < 2) fail(`${id}: fewer than two signature licks`);
    licks.forEach(l => {
      lickCount++;
      const out = api.lickOutside(l.ev, semis).sort().join(',');
      const wantOut = (OUTSIDE_LICKS[mode.id + '/' + l.name] || []).slice().sort().join(',');
      if (out !== wantOut) fail(`${id} / ${l.name}: outside notes expected [${wantOut}] got [${out}]`);
      const pitches = api.lickPitches(l.ev);
      if (l.sig && !pitches.includes(charSemi)) fail(`${id} / ${l.name}: signature lick never plays the ${mode.char}`);
      l.ev.filter(e => !e.bar).forEach(e => { const strings = e.notes.map(n => n.s); if (new Set(strings).size !== strings.length) fail(`${id} / ${l.name}: two notes on one string`); if (e.notes.some(n => n.s < 1 || n.s > 6)) fail(`${id} / ${l.name}: off the strings`); });
      const base = l.ev.filter(e => !e.bar).flatMap(e => e.notes.map(n => n.f));
      if (Math.max(...base) - Math.min(...base) > 11) fail(`${id} / ${l.name}: spans ${Math.min(...base)}-${Math.max(...base)} in A`);
      keys.forEach(k => {
        const sh = api.lickShift(l.ev, api.keyParts(k).pc);
        const frets = base.map(f => f + sh);
        if (Math.min(...frets) < 0 || Math.max(...frets) > 19) fail(`${id} / ${l.name} in ${k}: frets ${Math.min(...frets)}-${Math.max(...frets)}`);
        api.renderTab(l.ev, sh).forEach(seg => { if (new Set(seg.split('\n').map(x => x.length)).size !== 1) fail(`${id} / ${l.name} in ${k}: ragged tab`); });
      });
      if (verbose) console.log(`${id.padEnd(22)} ${(l.sig ? '* ' : '  ') + l.name.padEnd(30)} outside: ${out || 'none'}`);
    });
    for (let i = 0; i < 4; i++) { const got3 = api.pickLicks(mode, s, Math.random); if (got3.length !== 3 || got3.some(x => !x)) fail(`${id}: pickLicks returned ${got3.length}`); if (!got3.some(l => l.sig)) fail(`${id}: no signature lick in the pick`); }

    // 7. Rhythm pattern matches its slot count.
    if (s.pat.split(' ').length !== s.count) fail(`${s.id}: pattern has ${s.pat.split(' ').length} slots, count says ${s.count}`);
  });
});
console.log(`\n${progCount} progressions, ${chordCount} chord colours, ${shapeCount} chord shapes, ${lickCount} licks checked`);

// 8. A sample of each mode so the output can be read by eye.
console.log('\n--- One sample per mode (key of A, funk, then bluegrass) ---');
MODES.forEach(mode => ['funk', 'bluegrass'].forEach(fid => {
  const s = STYLES.find(x => x.id === fid), p = api.progsFor(mode, s)[0], bars = api.dressProg(s, mode, api.parseProg(p.bars), () => 0);
  const k = api.keysFor(mode)[9];
  console.log(`${mode.name.padEnd(11)} ${fid.padEnd(10)} ${p.name.padEnd(18)} ` + api.progVoicings(s, mode, k, bars).map(({ tok, v }) => api.chordInfo(k, mode, tok).name + ' ' + (v ? shapeText(v) + (v.capo ? ' (capo ' + v.capo + ', ' + v.shapeName + ')' : '') : 'NONE')).join(' | '));
}));
console.log('\n--- Sample tab: Lydian "Sharp-four hang" in A, then Phrygian "Half step home" in E ---');
[['lydian', 0, 9], ['phrygian', 0, 4]].forEach(([mid, li, pc]) => {
  const mode = MODES.find(x => x.id === mid), l = api.allLicks(mode, STYLES[0])[li];
  console.log(api.renderTab(l.ev, api.lickShift(l.ev, pc)).join('\n\n') + '\n');
});

// 9. The one master shape: in every mode and key it sits on the neck, holds only notes of the mode, and
//    holds all seven of them.
let shapeChecks = 0;
MODES.forEach(mode => api.keysFor(mode).forEach((k, pc) => {
  shapeChecks++;
  const sh = api.masterShape(pc, mode), mi = api.modeInfo(k, mode), got = new Set();
  if (sh.lo < 0 || sh.hi > 15) fail(`${mode.id} ${k}: master shape at frets ${sh.lo}-${sh.hi}`);
  for (let s = 1; s <= 6; s++) sh.frets[s].forEach(f => { const p = (api.TUNING[s] + f) % 12; got.add(p); if (!mi.byPc[p]) fail(`${mode.id} ${k}: master shape has a note outside the mode`); });
  if (got.size !== 7) fail(`${mode.id} ${k}: master shape holds ${got.size} different notes`);
  if (!mode.listen || mode.listen.length < 2 || !mode.feel3) fail(`${mode.id}: missing feel words or listening list`);
}));
console.log(shapeChecks + ' master shapes checked');

// 10. CAGED, after Dani Rabin (Marbin). Grips hold exactly their triad; every mode and key has five areas in
//     C-A-G-E-D order up the neck, each holding the home grip and all seven notes of the mode and nothing else;
//     the forms a progression takes in each area match the tables he gives in his lessons; licks moved into an
//     area keep their notes.
const cg = new Function(m[1] + '; return {CAGED_ORDER, CAGED_GRIPS, CAGED_SCALE, triadKind, modeKind, cagedGrips, cagedAreas, cagedVoicing, lickInArea};')();
const TRIAD = { maj: [0, 4, 7], min: [0, 3, 7], dim: [0, 3, 6], pow: [0, 7] };
Object.keys(cg.CAGED_GRIPS).forEach(kind => cg.CAGED_ORDER.forEach(form => {
  const [ref, offs] = cg.CAGED_GRIPS[kind][form], got = new Set(), pl = offs.filter(x => x != null);
  offs.forEach((o, i) => { if (o == null) return; const rel = ((api.TUNING[6 - i] + o - api.TUNING[ref]) % 12 + 12) % 12; got.add(rel); if (!TRIAD[kind].includes(rel)) fail(`CAGED ${kind} ${form} grip: string ${6 - i} is not a chord tone`); });
  if (got.size !== TRIAD[kind].length) fail(`CAGED ${kind} ${form} grip holds ${got.size} different tones`);
  if (Math.max(...pl) - Math.min(...pl) > 3) fail(`CAGED ${kind} ${form} grip spans more than four frets`);
  if (pl.length < (kind === 'pow' ? 3 : 4)) fail(`CAGED ${kind} ${form} grip has too few strings`);
}));
let areaChecks = 0;
MODES.forEach(mode => api.keysFor(mode).forEach((k, pc) => {
  const areas = cg.cagedAreas(pc, mode), mi = api.modeInfo(k, mode), where = `${mode.id} ${k}`;
  if (areas.length !== 5) { fail(`${where}: ${areas.length} CAGED areas`); return; }
  const order = areas.map(a => a.form).join(''), cyc = 'CAGEDCAGED';
  if (!cyc.includes(order)) fail(`${where}: areas run ${order}, not in C-A-G-E-D order`);
  areas.forEach(a => {
    areaChecks++;
    const got = new Set();
    if (a.lo < 0 || a.hi > 15 || a.hi - a.lo > 4) fail(`${where} ${a.form} area: frets ${a.lo}-${a.hi}`);
    for (let st = 1; st <= 6; st++) { if (a.frets[st].length < 2) fail(`${where} ${a.form} area: string ${st} has ${a.frets[st].length} note(s)`);
      a.frets[st].forEach(f => { const p2 = (api.TUNING[st] + f) % 12; got.add(p2); if (!mi.byPc[p2]) fail(`${where} ${a.form} area has a note outside the mode`); }); }
    if (got.size !== 7) fail(`${where} ${a.form} area holds ${got.size} different notes`);
    a.grip.forEach((f, i) => { if (f != null && !a.frets[6 - i].includes(f)) fail(`${where} ${a.form} area: the grip is not inside the area`); });
    const tones = new Set(a.grip.map((f, i) => f == null ? null : ((api.TUNING[6 - i] + f - pc) % 12 + 12) % 12).filter(x => x != null));
    if ([...tones].sort().join() !== TRIAD[a.kind].slice().sort().join()) fail(`${where} ${a.form} area: grip tones ${[...tones]}`);
  });
}));
// His tables, key of C: the form each chord takes in the area named by the I chord's form.
const MARBIN = { A: { '4:': 'D', '5:': 'E', '6:m': 'G', '2:m': 'C', '3:m': 'D' }, G: { '4:': 'C', '5:': 'D', '6:m': 'E', '2:m': 'A', '3:m': 'C' },
  E: { '4:': 'A', '5:': 'C', '6:m': 'D', '2:m': 'G', '3:m': 'A' }, D: { '4:': 'G', '5:': 'A', '6:m': 'C', '2:m': 'E', '3:m': 'G' }, C: { '4:': 'E', '5:': 'G', '6:m': 'A', '2:m': 'D', '3:m': 'E' } };
const ion = MODES.find(x => x.id === 'ionian');
cg.cagedAreas(0, ion).forEach(a => Object.keys(MARBIN[a.form]).forEach(tok => {
  const v = cg.cagedVoicing('C', ion, tok, a);
  if (!v || v.form !== MARBIN[a.form][tok]) fail(`C major, ${a.form} area: ${tok} came out as the ${v && v.form} form, his table says ${MARBIN[a.form][tok]}`);
}));
// Every chord of every progression finds a grip in every area, mostly inside it, and built on the right triad.
let gripChecks = 0, lickMoves = 0, lickStay = 0;
MODES.forEach(mode => STYLES.forEach(st => api.progsFor(mode, st).forEach(pr => [0, 4, 9].forEach(pc => {
  const k = api.keysFor(mode)[pc], bars = api.dressProg(st, mode, api.parseProg(pr.bars), () => 0.5);
  cg.cagedAreas(pc, mode).forEach(a => new Set(bars.flat()).forEach(tok => {
    gripChecks++;
    const v = cg.cagedVoicing(k, mode, tok, a), t = api.parseTok(tok), root = api.degNote(k, t.deg).pc;
    if (!v) { fail(`${mode.id} ${k} ${st.id} ${tok}: no CAGED grip in the ${a.form} area`); return; }
    const pl = v.frets.filter(f => f != null), off = pl.filter(f => f < a.lo - 2 || f > a.hi + 2).length;
    if (off) fail(`${mode.id} ${k} ${st.id} ${tok}: ${v.form} grip at ${shapeText(v)} sits away from the ${a.form} area (frets ${a.lo}-${a.hi})`);
    v.frets.forEach((f, i) => { if (f == null) return; const rel = ((api.TUNING[6 - i] + f - root) % 12 + 12) % 12; if (!TRIAD[v.kind].includes(rel)) fail(`${mode.id} ${k} ${tok}: CAGED grip has a wrong note`); });
  }));
}))));
MODES.forEach(mode => STYLES.forEach(st => api.allLicks(mode, st).forEach(l => [0, 4, 9].forEach(pc => {
  const sh = api.lickShift(l.ev, pc), want = l.ev.filter(e => !e.bar).map(e => e.notes.map(n => (api.TUNING[n.s] + n.f + sh) % 12).sort().join('.')).join(' ');
  cg.cagedAreas(pc, mode).forEach(a => {
    const ev = cg.lickInArea(l.ev, sh, a);
    if (!ev) { lickStay++; return; }
    lickMoves++;
    const got = ev.filter(e => !e.bar).map(e => e.notes.map(n => (api.TUNING[n.s] + n.f) % 12).sort().join('.')).join(' ');
    if (got !== want) fail(`${mode.id} ${st.id} "${l.name}" key ${pc}: moved into the ${a.form} area it plays different notes`);
    if (ev.length !== l.ev.length) fail(`${mode.id} ${st.id} "${l.name}": moved lick lost events`);
    ev.forEach(e => { if (e.bar) return; const ss = e.notes.map(n => n.s); if (new Set(ss).size !== ss.length) fail(`"${l.name}": two notes on one string`);
      e.notes.forEach(n => { if (n.f < 0 || n.f > 16 || n.f < a.lo - 1 || n.f > a.hi + 1) fail(`"${l.name}" in the ${a.form} area: fret ${n.f}`); }); });
  });
}))));
console.log(`${areaChecks} CAGED areas, ${gripChecks} chord grips in areas checked; licks moved into an area ${lickMoves} times, ${lickStay} did not fit`);

/* 11. Metal is power chords and plain triads: never a seventh or an extension, in any mode (Ryan's first test, 2026-12-04:
      the then-empty Metal pedal left another feel's maj7 and m7 chords on screen). A feel may only be in STYLES with content
      of its own, so a pedal can never borrow another feel's chords silently. */
{
  const metal = api.STYLES.find(s => s.id === 'metal');
  if (!metal) fail('metal: feel is missing');
  else {
    let n = 0;
    api.MODES.forEach(mode => {
      const progs = api.progsFor(mode, metal);
      if (progs.length < 5) fail(`${mode.id}/metal: only ${progs.length} progressions`);
      progs.forEach(p => api.parseProg(p.bars).flat().forEach(tok => api.dressOptions(metal, mode, tok).forEach(t => {
        const q = api.parseTok(t).q; n++;
        if (!['5', '', 'm', 'dim'].includes(q)) fail(`${mode.id}/metal / ${p.name}: ${t} is not a power chord or a plain triad`);
      })));
    });
    console.log(`${n} Metal chord colours checked: power chords and triads only`);
  }
  api.STYLES.forEach(s => { if (!api.PALETTE[s.id]) fail(`${s.id}: no chord colours`); if (!s.progs.length || !s.licks.length || !s.patterns.length) fail(`${s.id}: feel is in STYLES without content`); });
}

console.log(fails ? `\n${fails} FAILURE(S)` : '\nALL CHECKS PASSED');
process.exit(fails ? 1 : 0);

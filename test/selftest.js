// MoodalBoard self-test: checks the music data inside index.html without a browser.
// Run: node test/selftest.js
const fs = require('fs');
const path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const m = /\/\*DATA-START\*\/([\s\S]*?)\/\*DATA-END\*\//.exec(html);
if (!m) { console.error('DATA block not found'); process.exit(1); }
const api = new Function(m[1] + '; return {KEYS, MODES, QUAL, STYLES, TUNING, modeInfo, chordInfo, parseProg, parseTok, parseLick, lickShift, renderTab, lickOutside, lickPitches, capoTip, keyParts, degNote, dressProg, OPEN_PC, chordVoicing, progVoicings, FAMILIES};')();
const { KEYS, MODES, QUAL, STYLES } = api;
const dorian = MODES.find(x => x.id === 'dorian');
let fails = 0;
const fail = msg => { fails++; console.log('FAIL  ' + msg); };

// 1. Mode spelling in all 12 keys: seven distinct letters, no fallback names.
console.log('--- Dorian spelling ---');
KEYS.forEach(k => {
  const names = dorian.degrees.map(d => api.degNote(k, d).strict);
  if (names.includes(null)) fail(k + ' has an unspellable degree');
  if (new Set(names.map(n => n && n[0])).size !== 7) fail(k + ' repeats a letter: ' + names);
  console.log(k.padEnd(3), names.join(' '), '| parent', api.modeInfo(k, dorian).parent);
});

// 2. Every chord token parses, every quality exists, every dress alternative stays inside the mode
//    unless the authored chord was already outside.
console.log('\n--- Chords (key of A) ---');
const expectedOutside = {
  jazz: ['b2:m11'],
  gypsy: ['5:7']
};
STYLES.forEach(s => {
  const outside = new Set();
  s.progs.forEach(p => {
    const bars = api.parseProg(p.bars);
    if (![4, 8, 12].includes(bars.length)) fail(`${s.id} / ${p.name}: ${bars.length} bars`);
    bars.forEach(bar => {
      if (bar.length > 2) fail(`${s.id} / ${p.name}: more than two chords in a bar`);
      bar.forEach(tok => {
        const t = api.parseTok(tok);
        if (!(t.q in QUAL)) { fail(`${s.id} / ${p.name}: unknown quality "${t.q}" in ${tok}`); return; }
        const variants = [tok].concat(((s.dress || {})[tok] || []).map(q => t.deg + ':' + q));
        variants.forEach(v => { if (api.chordInfo('A', dorian, v).outside) outside.add(v); });
      });
    });
    console.log(`${s.id.padEnd(10)} ${p.name.padEnd(28)} ${bars.map(b => b.map(t => api.chordInfo('A', dorian, t).name).join(' ')).join(' | ')}`);
  });
  Object.keys(s.dress || {}).forEach(k => { if (!s.progs.some(p => api.parseProg(p.bars).flat().includes(k))) fail(`${s.id}: dress key ${k} is never used`); });
  const want = (expectedOutside[s.id] || []).slice().sort().join(',');
  const got = [...outside].sort().join(',');
  if (want !== got) fail(`${s.id}: outside chords expected [${want}] got [${got}]`);
});

// 3. Chord names in every key: no "undefined", no "?".
KEYS.forEach(k => STYLES.forEach(s => s.progs.forEach(p => api.parseProg(p.bars).flat().forEach(tok => {
  const c = api.chordInfo(k, dorian, tok);
  if (/undefined|\?|null/.test(c.name + c.rn + c.tones.map(t => t.name).join(''))) fail(`${k} ${s.id} ${tok}: bad name ${c.name}`);
}))));

// 4. Licks: notes outside the mode must match what the lick's note says is intended.
console.log('\n--- Licks (notes outside Dorian) ---');
const expectedLickOutside = {
  'Tag with a blue note': ['b5'],
  'Circling the 6th': ['b6'],
  'Enclosure': ['7', 'b5'],
  'Half-step approaches': ['7', 'b5', 'b6']
};
const dorSemis = api.modeInfo('A', dorian).semis;
STYLES.forEach(s => s.licks.forEach(l => {
  const ev = api.parseLick(l.tab);
  const out = api.lickOutside(ev, dorSemis).sort().join(',');
  const want = (expectedLickOutside[l.name] || []).slice().sort().join(',');
  if (out !== want) fail(`${s.id} / ${l.name}: outside notes expected [${want}] got [${out}]`);
  const hasSix = api.lickPitches(ev).includes(9);
  if (!hasSix) fail(`${s.id} / ${l.name}: never plays the natural 6th`);
  // every key must land on playable frets
  KEYS.forEach(k => {
    const sh = api.lickShift(ev, api.keyParts(k).pc);
    const frets = ev.filter(e => !e.bar).flatMap(e => e.notes.map(n => n.f + sh));
    if (Math.min(...frets) < 0 || Math.max(...frets) > 19) fail(`${s.id} / ${l.name} in ${k}: frets ${Math.min(...frets)}-${Math.max(...frets)}`);
    const tab = api.renderTab(ev, sh);
    tab.forEach(seg => { const w = seg.split('\n').map(x => x.length); if (new Set(w).size !== 1) fail(`${s.id} / ${l.name} in ${k}: ragged tab`); });
  });
  console.log(`${s.id.padEnd(10)} ${l.name.padEnd(26)} outside: ${out || 'none'}`);
}));

// 5. Rhythm patterns match their slot count.
STYLES.forEach(s => { if (s.pat.split(' ').length !== s.count) fail(`${s.id}: pattern has ${s.pat.split(' ').length} slots, count says ${s.count}`); });

// 6. Capo tips.
console.log('\n--- Capo ---');
console.log(KEYS.map(k => k + ': ' + api.capoTip(api.keyParts(k).pc)).join('\n'));

// 7. Sample tab in two keys.
console.log('\n--- Sample tab: Hammer-on climb in A, then in F ---');
const ev = api.parseLick(STYLES[0].licks[1].tab);
['A', 'F'].forEach(k => console.log(api.renderTab(ev, api.lickShift(ev, api.keyParts(k).pc)).join('\n\n') + '\n'));

// 8. Chord shapes: every chord (and every dress variant) in every key gets a shape, and the shape
//    only sounds notes of that chord, includes the note that names it, and fits under one hand.
console.log('\n--- Chord shapes ---');
let shapeCount = 0;
const shapeText = v => v.frets.map(f => f == null ? 'x' : f).join(v.frets.some(f => f > 9) ? ' ' : '');
STYLES.forEach(s => KEYS.forEach(k => s.progs.forEach(p => {
  const toks = new Set();
  api.parseProg(p.bars).flat().forEach(tok => { toks.add(tok); const t = api.parseTok(tok); ((s.dress || {})[tok] || []).forEach(q => toks.add(t.deg + ':' + q)); });
  api.progVoicings(s, k, [[...toks]]).forEach(({ tok, v }) => {
    shapeCount++;
    const where = `${s.id} ${k} ${tok}`;
    if (!v) { fail(where + ': no shape'); return; }
    const c = api.chordInfo(k, dorian, tok), want = new Set(c.tones.map(t => t.pc)), t = api.parseTok(tok);
    const pcs = v.frets.map((f, i) => f == null ? null : (api.OPEN_PC[i] + f + v.capo) % 12);
    const played = pcs.filter(x => x != null);
    const wrong = played.filter(pc => !want.has(pc));
    if (wrong.length) fail(`${where}: ${shapeText(v)} sounds notes not in ${c.name}`);
    if (new Set(played).size < (t.q === '5' ? 2 : 3)) fail(`${where}: ${shapeText(v)} has too few different notes`);
    const rootPc = api.degNote(k, t.deg).pc, iv = QUAL[t.q].iv, namePc = (rootPc + iv[iv.length - 1]) % 12;
    if (!played.includes(namePc)) fail(`${where}: ${shapeText(v)} is missing the note that makes it ${c.name}`);
    if (iv.includes(3) && !played.includes((rootPc + 3) % 12)) fail(`${where}: ${shapeText(v)} has no minor 3rd`);
    if (iv.includes(4) && !played.includes((rootPc + 4) % 12)) fail(`${where}: ${shapeText(v)} has no major 3rd`);
    if (t.bass && v.fam === 'open' && played[0] !== (api.degNote(k, t.bass).pc)) fail(`${where}: ${shapeText(v)} bass note is wrong`);
    const fretted = v.frets.filter(f => f > 0);
    if (fretted.length && Math.max(...fretted) - Math.min(...fretted) > 4) fail(`${where}: ${shapeText(v)} stretch too wide`);
    if (v.frets.some(f => f != null && (f < 0 || f > 14))) fail(`${where}: ${shapeText(v)} off the neck`);
  });
})));
console.log(shapeCount + ' shapes checked');
[['funk', 'A', 0], ['jazz', 'A', 3], ['gypsy', 'D', 1], ['bluegrass', 'B', 1], ['newgrass', 'F#', 3], ['rock', 'A', 1], ['soul', 'Eb', 4]].forEach(([id, k, pi]) => {
  const s = STYLES.find(x => x.id === id), p = s.progs[pi];
  console.log(`${id.padEnd(10)} ${k.padEnd(3)} ${p.name.padEnd(22)} ` + api.progVoicings(s, k, api.parseProg(p.bars)).map(({ tok, v }) => api.chordInfo(k, dorian, tok).name + ' ' + (v ? shapeText(v) + (v.capo ? ' (capo ' + v.capo + ', ' + v.shapeName + ')' : '') : 'NONE')).join(' | '));
});

console.log(fails ? `\n${fails} FAILURE(S)` : '\nALL CHECKS PASSED');
process.exit(fails ? 1 : 0);

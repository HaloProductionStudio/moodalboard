/* Shared pieces for the three layout mock-ups. Fixed scenario: A Dorian, funk, "Turnaround". */
const $ = id => document.getElementById(id);
const M = MODES.find(m => m.id === 'dorian'), KEY = 'A', KEYPC = 9, S = STYLES.find(s => s.id === 'funk');
const PROG = S.progs.find(p => p.name === 'Turnaround'), BARS = parseProg(PROG.bars), TOKS = BARS.flat(), MI = modeInfo(KEY, M);
const VMAP = {}; progVoicings(S, M, KEY, BARS).forEach(x => { VMAP[x.tok] = x.v; });
const LICKS = allLicks(M, S).map(l => Object.assign(l, { shift: lickShift(l.ev, KEYPC) }));
const KEYNAMES = keysFor(M);
const sel = { chord: null, lick: null };
let view = 'chords', chip = null;

const screws = '<span class="screw tl"></span><span class="screw tr"></span><span class="screw bl"></span><span class="screw br"></span>';
const formula = () => M.degrees.map(d => d === M.char ? `<span class="six">${pretty(d)}</span>` : pretty(d)).join(' ');

function modePedal() {
  return `<div class="pedal ctl">${screws}<span class="legend ctl-title">Mode</span>
    <div class="rotary rot-mode"><div class="knob" style="--angle:${-120 + MODES.indexOf(M) * 40}deg"></div>${MODES.map((m, i) => `<button class="rot-label" style="--a:${-120 + i * 40}deg" aria-pressed="${m === M}">${m.short}</button>`).join('')}</div>
    <div class="readout"><div class="readout-main">${M.name}</div><div class="readout-mood">${M.mood}</div><div class="readout-sub">${formula()}</div></div></div>`;
}
function keyPedal() {
  return `<div class="pedal ctl">${screws}<span class="legend ctl-title">Key</span>
    <div class="rotary rot-key"><div class="knob" style="--angle:${KEYPC * 30}deg"></div>${KEYNAMES.map((k, i) => `<button class="rot-label" style="--a:${i * 30}deg" aria-pressed="${i === KEYPC}">${pretty(k)}</button>`).join('')}</div>
    <div class="key-row"><button class="step">‹</button><div class="readout"><div class="readout-main">${KEY} ${M.name}</div><div class="readout-sub">notes of ${MI.parent} major</div></div><button class="step">›</button></div></div>`;
}
function miniPedal(label, main, sub) {
  return `<div class="pedal ctl mini">${screws}<span class="legend ctl-title">${label}</span>
    <div class="key-row"><button class="step">‹</button><div class="readout"><div class="readout-main">${main}</div><div class="readout-mood">${sub}</div></div><button class="step">›</button></div></div>`;
}
function feelPedals() {
  return STYLES.map((s, i) => `<button class="pedal stomp feel-${s.id}" aria-pressed="${s === S}">${screws}<span class="art"></span><span class="led"></span>
    <span class="stomp-name">${s.name}</span><span class="stomp-sub">${s.sub}</span><span class="switch"><i></i></span><span class="stomp-num">${i + 1}</span></button>`).join('');
}
function genPedal() {
  return `<button class="pedal gen">${screws}<span class="led"></span><span><span class="gen-name">Generate</span><br><span class="gen-sub">new changes</span></span><span class="switch"><i></i></span></button>`;
}

function chordHTML(tok, id, cls, withDiagram) {
  const c = chordInfo(KEY, M, tok);
  return `<button class="${cls}" data-ci="${id}" aria-pressed="${sel.chord === id}"><b>${c.name}</b><small>${c.rn}${withDiagram ? '' : '<i style="font-style:normal"> · ' + fretText(VMAP[tok]) + '</i>'}</small>${withDiagram ? diagramSVG(VMAP[tok], MI) : ''}</button>`;
}
function barsHTML(barCls, chordCls, withDiagram) {
  let id = 0;
  return BARS.map(bar => `<div class="${barCls}${bar.length > 1 ? ' split' : ''}">${bar.map(t => chordHTML(t, id++, chordCls, withDiagram)).join('')}</div>`).join('');
}
function tabHTML(l) { return `<div class="tab">${renderTab(l.ev, l.shift).map(x => `<pre>${x}</pre>`).join('')}</div>`; }
function rhythmHTML() {
  const C = ['1', 'e', '&', 'a', '2', 'e', '&', 'a', '3', 'e', '&', 'a', '4', 'e', '&', 'a'], SYM = { B: 'B', D: '↓', U: '↑', X: '×', '.': '·' };
  return `<div class="rhythm" style="--n:${S.count}">${S.pat.split(' ').map((p, i) => `<div class="${i % 4 === 0 ? 'beat' : ''}"><small>${C[i]}</small><b class="${p.endsWith('>') ? 'acc' : ''}${p[0] === '.' ? ' rest' : ''}">${SYM[p[0]]}</b></div>`).join('')}</div>`;
}
function listenHTML(cls) { return `<ul class="${cls}">${M.listen.map(x => `<li><b>${x[0]}</b> ${x[1]}</li>`).join('')}</ul>`; }

/* Fretboard. o.chord = a chord shape to finger on the neck; o.lick = a lick to trace in order. */
function neckSVG(o = {}) {
  const gap = o.gap || 27, r = o.r || 11.5, W = 1000, nut = 56, right = 990, FR = 15, y0 = 26, top = y0 - 14, bodyH = 5 * gap + 28, H = top + bodyH + 25;
  const K = (right - nut) / (1 - Math.pow(2, -FR / 12)), fx = n => nut + K * (1 - Math.pow(2, -n / 12)), sy = s => y0 + (s - 1) * gap, px = f => f === 0 ? nut - 28 : (fx(f - 1) + fx(f)) / 2;
  const focus = o.chord || o.lick;
  let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Fretboard">`;
  s += `<rect class="nk-wood" x="${nut}" y="${top}" width="${right - nut}" height="${bodyH}" rx="3"/>`;
  for (let f = 1; f <= FR; f += 2) s += `<rect class="nk-wood2" x="${fx(f - 1)}" y="${top}" width="${fx(f) - fx(f - 1)}" height="${bodyH}" opacity=".35"/>`;
  [3, 5, 7, 9, 15].forEach(f => { s += `<circle class="nk-inlay" cx="${px(f)}" cy="${y0 + 2.5 * gap}" r="5"/>`; });
  s += `<circle class="nk-inlay" cx="${px(12)}" cy="${y0 + 0.5 * gap}" r="5"/><circle class="nk-inlay" cx="${px(12)}" cy="${y0 + 4.5 * gap}" r="5"/>`;
  for (let f = 1; f <= FR; f++) s += `<line class="nk-fret" x1="${fx(f)}" x2="${fx(f)}" y1="${top}" y2="${top + bodyH}"/>`;
  s += `<rect class="nk-nut" x="${nut - 5}" y="${top - 2}" width="7" height="${bodyH + 4}" rx="2"/>`;
  for (let i = 1; i <= 6; i++) s += `<line class="nk-string" x1="${nut}" x2="${right}" y1="${sy(i)}" y2="${sy(i)}" stroke-width="${1 + (i - 1) * 0.42}"/>`;
  [3, 5, 7, 9, 12, 15].forEach(f => { s += `<text class="nk-num" x="${px(f)}" y="${top + bodyH + 18}">${f}</text>`; });
  const dot = (st, f, cls, label) => `<g class="nk-dot ${cls}${o.big ? ' big' : ''}"><circle cx="${px(f)}" cy="${sy(st)}" r="${r}"/><text x="${px(f)}" y="${sy(st) + 0.5}">${label}</text></g>`;
  for (let st = 1; st <= 6; st++) for (let f = 0; f <= FR; f++) {
    if (o.chord && f === 0) continue;
    const t = MI.byPc[(TUNING[st] + f) % 12]; if (t) s += dot(st, f, t.role + (focus ? ' dim' : ''), t.name);
  }
  if (o.chord) o.chord.frets.forEach((f, i) => {
    const st = 6 - i;
    if (f == null) { s += `<text class="nk-mute" x="${nut - 28}" y="${sy(st) + 4.5}">×</text>`; return; }
    const pc = (OPEN_PC[i] + f) % 12, t = MI.byPc[pc];
    s += dot(st, f, (t ? t.role : 'out') + ' hit', t ? t.name : pcName(KEY, MI, pc));
  });
  if (o.lick) {
    const pts = []; o.lick.ev.filter(e => !e.bar).forEach(e => e.notes.forEach(n => pts.push([n.s, n.f + o.lick.shift])));
    s += `<polyline class="nk-path" points="${pts.map(p => px(p[1]) + ',' + sy(p[0])).join(' ')}"/>`;
    const seen = {};
    pts.forEach((p, i) => { const k = p.join('.'); if (k in seen) return; seen[k] = 1; const t = MI.byPc[(TUNING[p[0]] + p[1]) % 12]; s += dot(p[0], p[1], (t ? t.role : 'out') + ' hit', i + 1); });
  }
  return s + '</svg>';
}
function showNeck(o = {}) {
  const tok = sel.chord != null ? TOKS[sel.chord] : null, lick = sel.lick != null ? LICKS[sel.lick] : null;
  $('neck').innerHTML = neckSVG(Object.assign({ chord: tok ? VMAP[tok] : null, lick: tok ? null : lick }, o));
  $('cap').innerHTML = tok ? `<b>${chordInfo(KEY, M, tok).name}</b> fingered on the neck (${fretText(VMAP[tok])}). Click the chord again for the whole mode.`
    : lick ? `<b>${lick.name}</b>: follow the numbers along the gold line. Click the lick again for the whole mode.`
    : `${KEY} ${M.name}: ${M.degrees.map(d => MI.byPc[degNote(KEY, d).pc].name).join(' · ')}`;
}
function wire(redraw) {
  document.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.ci != null) { const i = +b.dataset.ci; sel.chord = sel.chord === i ? null : i; if (sel.chord != null) sel.lick = null; redraw(); }
    else if (b.dataset.li != null) { const i = +b.dataset.li; sel.lick = sel.lick === i ? null : i; if (sel.lick != null) sel.chord = null; redraw(); }
    else if (b.dataset.view) { view = b.dataset.view; redraw(); }
    else if (b.dataset.chip) { chip = chip === b.dataset.chip ? null : b.dataset.chip; redraw(); }
  });
  redraw();
}
/* The three views are one app: Rig is the main look, Sheet is for charts and lessons, Neck is for the hands. */
function viewSwitch(cur) {
  const items = [['a', 'Rig'], ['b', 'Sheet'], ['c', 'Neck']];
  return `<div class="viewsw">View${items.map(x => `<a href="${x[0]}.html"${x[0] === cur ? ' aria-current="page"' : ''}>${x[1]}</a>`).join('')}</div>`;
}
function labBar(cur) {
  const items = [['a', 'A · Rig view'], ['b', 'B · Sheet view'], ['c', 'C · Neck view']];
  document.body.insertAdjacentHTML('afterbegin', `<nav class="labbar"><a href="index.html">Layout lab</a>${items.map(x => `<a href="${x[0]}.html"${x[0] === cur ? ' aria-current="page"' : ''}>${x[1]}</a>`).join('')}<span>Mock-up, fixed on A Dorian funk. Chords, licks and view buttons work. Pedals do not.</span></nav><div class="fold"><i>bottom of a 1440 × 900 screen</i></div>`);
}

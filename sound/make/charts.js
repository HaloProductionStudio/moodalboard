// Every chart the app can show for one feel, written out for the band (sound/make/band.py).
// The app colours a bare scale degree at random from the feel's palette (m7 or m9, 9 or 13...). The band needs one fixed
// answer, so it takes the first colour that fits the mode: the plainest one, which sits under any of the others.
//   node charts.js funk  ->  ../charts/funk.json
const fs = require('fs');
const path = require('path');
const src = fs.readFileSync(path.join(__dirname, '..', '..', 'index.html'), 'utf8');
const data = /\/\*DATA-START\*\/([\s\S]*?)\/\*DATA-END\*\//.exec(src)[1];
const api = new Function(data + '; return {MODES, STYLES, PALETTE, QUAL, keysFor, progsFor, parseProg, parseTok, baseType, fitsMode, degSemis};')();

const feel = process.argv[2];
const style = api.STYLES.find(s => s.id === feel);
if (!style) { console.error('no such feel: ' + feel); process.exit(1); }

function plain(mode, bars) {
  const pick = {};
  return bars.map(bar => bar.map(tok => {
    if (tok.includes(':')) return tok;                       // Dorian's hand-written charts are already explicit
    const [deg, bass] = tok.split('/');
    if (!(deg in pick)) {
      const type = api.baseType(mode, deg);
      const wanted = (deg === '1' && mode.tonic && mode.tonic[style.id]) || api.PALETTE[style.id][0][type];
      const ok = wanted.filter(q => api.fitsMode(mode, deg, q));
      pick[deg] = ok.length ? ok[0] : type;
    }
    return deg + ':' + pick[deg] + (bass ? '/' + bass : '');
  }).join(' ')).join(' | ');
}

const out = { feel, tempoText: style.tempo, modes: [] };
let n = 0;
api.MODES.forEach(mode => {
  const charts = api.progsFor(mode, style).map(p => ({ name: p.name, bars: plain(mode, api.parseProg(p.bars)) }));
  n += charts.length;
  out.modes.push({ id: mode.id, name: mode.name, semis: mode.degrees.map(api.degSemis), keys: api.keysFor(mode), charts });
});
const dir = path.join(__dirname, '..', 'charts');
fs.mkdirSync(dir, { recursive: true });
fs.writeFileSync(path.join(dir, feel + '.json'), JSON.stringify(out, null, 1));
console.log(feel + ': ' + n + ' charts in ' + out.modes.length + ' moods -> ' + n * 12 + ' loops in 12 keys');
out.modes.forEach(m => console.log('  ' + m.name.padEnd(11) + m.charts.length + '  ' + m.charts.map(c => c.bars.split('|').length).join(',') + ' bars'));

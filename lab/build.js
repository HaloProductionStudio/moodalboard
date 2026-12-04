// Layout lab: pulls the live app's styles, music data and chord-diagram code out of ../index.html so the
// mock-ups always show real content.  Run: node lab/build.js
// FROZEN 2026-12-04: the real build replaced the app's styles and code, so the lab pages now run on the snapshot
// already in _app.css and _data.js. Do not re-run this; it stops with an error on the new index.html by design.
const fs = require('fs');
const path = require('path');
const src = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const css = /<style>([\s\S]*?)<\/style>/.exec(src)[1];
const data = /\/\*DATA-START\*\/([\s\S]*?)\/\*DATA-END\*\//.exec(src)[1];
const a = src.indexOf('function diagramSVG(v, mi){'), b = src.indexOf('function renderChanges(){');
if (a < 0 || b < 0) throw new Error('diagram code not found');
fs.writeFileSync(path.join(__dirname, '_app.css'), css);
fs.writeFileSync(path.join(__dirname, '_data.js'), data + '\n' + src.slice(a, b));
console.log('wrote lab/_app.css and lab/_data.js');

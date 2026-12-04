// Layout lab: pulls the live app's styles, music data and chord-diagram code out of ../index.html so the
// mock-ups always show real content.  Run: node lab/build.js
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

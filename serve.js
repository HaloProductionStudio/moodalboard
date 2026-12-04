// MoodalBoard on a local address.
// Why: opened as a file, a browser asks for the microphone again and again. From http://localhost it asks once and remembers.
// Run:  node serve.js      then open  http://localhost:8377/
// Serves this folder only, to this computer only (127.0.0.1). No dependencies.
const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = 8377;
const ROOT = __dirname;
const TYPES = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml',
  '.woff2': 'font/woff2', '.woff': 'font/woff', '.ttf': 'font/ttf', '.otf': 'font/otf', '.txt': 'text/plain; charset=utf-8',
  '.md': 'text/plain; charset=utf-8', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg'
};

const server = http.createServer((req, res) => {
  let rel;
  try { rel = decodeURIComponent(new URL(req.url, 'http://localhost').pathname); } catch (e) { res.writeHead(400); res.end('Bad request'); return; }
  if (rel === '/ping') { res.writeHead(200, { 'Content-Type': 'text/plain', 'Cache-Control': 'no-store' }); res.end('moodalboard'); return; }
  if (rel.endsWith('/')) rel += 'index.html';
  const file = path.normalize(path.join(ROOT, rel));
  // nothing outside this folder, and nothing hidden (.git and the like)
  if (file !== ROOT && !file.startsWith(ROOT + path.sep)) { res.writeHead(403); res.end('Forbidden'); return; }
  if (rel.split('/').some(part => part.startsWith('.'))) { res.writeHead(404); res.end('Not found'); return; }
  fs.stat(file, (err, st) => {
    if (err || !st.isFile()) { res.writeHead(404, { 'Content-Type': 'text/plain' }); res.end('Not found'); return; }
    res.writeHead(200, {
      'Content-Type': TYPES[path.extname(file).toLowerCase()] || 'application/octet-stream',
      'Content-Length': st.size,
      'Cache-Control': 'no-store'           // always the newest build
    });
    if (req.method === 'HEAD') { res.end(); return; }
    fs.createReadStream(file).pipe(res);
  });
});
server.on('error', err => {
  if (err.code === 'EADDRINUSE') { console.log('MoodalBoard is already running on http://localhost:' + PORT + '/'); process.exit(0); }
  throw err;
});
server.listen(PORT, '127.0.0.1', () => console.log('MoodalBoard: http://localhost:' + PORT + '/'));

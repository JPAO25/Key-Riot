'use strict';
// The five boards: how the lanes run, where the keys sit and what shape they are. Everything drawn on a board goes through X, Y and K below,
// so notes, traps, effects and touch all follow whichever one the player picks in Settings.
const BOARD = {
  highway: { name: 'Highway', say: 'The classic road, seen from above, with metal keys', key: 'pad', size: 1.06 },
  lanes: { name: 'Lanes', say: 'Four wide, straight lanes with long bars and big touch pads', key: 'slab', size: 1.02 },
  fan: { name: 'Fan', say: 'Lanes fan out to round pads set in a curve', key: 'round', size: .86 },
  split: { name: 'Split', say: 'Two lanes on each side, one side for each thumb', key: 'hex', size: .9 },
  rise: { name: 'Rise', say: 'Keys at the top, and the notes climb up to them on strings', key: 'diamond', size: .98 } };
const SHAPE = { round: 0, diamond: 1, slab: 2, hex: 3 }, FACE = ['note', 'gem', 'star', 'rec', 'grec', 'hit', 'ghit'], TALL = { pad: 264 / 384, round: 1, diamond: 1, slab: 200 / 384, hex: 360 / 384 };   // rows and columns of img/keys.webp
let keyArt = null;
const boardArt = () => save.board === 'highway' && mode === 'menu' && $('setup').hidden ? null : keyArt || (keyArt = img('keys', 'img/keys.webp').then(() => {
  if (!IMG.keys) { keyArt = null; return; }
  const c = IMG.dullKeys = document.createElement('canvas'), H = c.height = IMG.keys.naturalHeight; c.width = 256; c.getContext('2d').drawImage(IMG.keys, 256, 0, 256, H, 0, 0, 256, H); drain(c);   // colourless notes for the blackout effect
}));

// A high camera: gentle perspective, so notes stay well apart all the way down. s is 1 at the keys and FAR where notes appear.
const HK = .8, FAR = 1 / (1 + HK);
let geo = {};
function layout(p) {
  const kind = save.board, live = G && mode !== 'menu', duel = live && G.boss, vs = live && G.vs, slim = w < h * 1.15;
  let top = duel ? (slim ? h * .47 : h * .2) : vs ? Math.min(h * .2, 170) : h * .1, hit = h * .8;
  let ext = duel ? Math.min(w * .44, h * .33, slim ? 1e9 : w * .2, 370) : vs ? Math.min(w * .215, h * .33) : Math.min(w * .46, h * .35, 380), hw = ext, gap = 0;
  if (kind === 'lanes') { hit = h * .77; if (!duel && !vs) ext = hw = Math.min(w * .485, h * .4, 430); }
  if (kind === 'fan') { hw = ext * .95; hit = h * .81; }
  if (kind === 'split') { if (!duel && !vs) ext = Math.min(w * .48, h * .5, 520); gap = duel || vs ? .16 : slim ? .2 : .5; hw = ext / (1 + gap); }
  if (kind === 'rise') { hw = ext * .94; hit = (duel ? (slim ? h * .5 : h * .22) : vs ? top : h * (slim ? .15 : .12)) + hw * .62; top = h * .92; }
  geo = { kind, hw, ext, gap: gap * hw, lw: hw / 2, cx: vs ? w * (p && p.i ? .75 : .25) : w / 2, top, hit, hor: (top - hit * FAR) / (1 - FAR), bow: kind === 'fan' ? hw * .34 : 0, sway: 0, cut: 0 };
}
const S = z => 1 / (1 + HK * Math.max(z, -.16));
const K = s => geo.kind === 'fan' ? .34 + .66 * (s - FAR) / (1 - FAR) : geo.kind === 'lanes' || geo.kind === 'rise' ? 1 : s;                                       // how big things are at s
const Y = (s, u = 0) => geo.kind === 'lanes' || geo.kind === 'rise' ? geo.hit + (geo.top - geo.hit) * (1 / s - 1) / HK : geo.hor + (geo.hit - geo.hor) * s - geo.bow * u * u * K(s);
const X = (u, s) => geo.cx + (geo.gap ? Math.sign(u) * (geo.gap + geo.hw / 2) + (u - Math.sign(u) / 2) * geo.hw * s : u * geo.hw * K(s))
  + (geo.cut ? (Math.floor(s * 7 + geo.cut) % 2 ? 1 : -1) * geo.hw * .17 * (1 - s) * 1.6 : 0) + (geo.sway ? Math.sin(s * 9 + geo.sway) * geo.hw * .2 * (1 - s) * 2 : 0);
const laneU = l => (l - 1.5) / 2;
const halves = m => geo.gap ? [[-m, -1e-6], [1e-6, m]] : [[-m, m]];                                    // the split board is two roads
function quad(u0, u1, s0, s1) {
  g.beginPath(); const N = geo.sway ? 10 : geo.cut ? 40 : geo.bow ? 6 : 1, M = geo.bow && u1 - u0 > .3 ? 12 : 1;
  for (let i = 0; i <= N; i++) { const s = s0 + (s1 - s0) * i / N; g.lineTo(X(u0, s), Y(s, u0)); }
  for (let i = 1; i < M; i++) { const u = u0 + (u1 - u0) * i / M; g.lineTo(X(u, s1), Y(s1, u)); }
  for (let i = N; i >= 0; i--) { const s = s0 + (s1 - s0) * i / N; g.lineTo(X(u1, s), Y(s, u1)); }
  for (let i = M - 1; i > 0; i--) { const u = u0 + (u1 - u0) * i / M; g.lineTo(X(u, s0), Y(s0, u)); }
  g.closePath();
}
const roads = (m, s0, s1) => { for (const [a, b] of halves(m)) { quad(a, b, s0, s1); g.fill(); } };
function across(s) {
  g.beginPath(); for (const [a, b] of halves(1)) { g.moveTo(X(a, s), Y(s, a)); const M = geo.bow ? 12 : 1; for (let i = 1; i <= M; i++) { const u = a + (b - a) * i / M; g.lineTo(X(u, s), Y(s, u)); } } g.stroke();
}
function sprite(k, l, s, scale = 1) {
  const u = laneU(l), x = X(u, s), y = Y(s, u), B = BOARD[geo.kind], own = B.key !== 'pad' && k !== 'trap' && IMG.keys, W_ = geo.lw * K(s) * (k === 'trap' || !own ? Math.min(1.06, B.size * 1.1) : B.size) * scale, H = W_ * (own ? TALL[B.key] : TALL.pad);
  if (own) { const ph = 256 * TALL[B.key], sy = (SHAPE[B.key] * 4 + l) * 256 + (256 - ph) / 2; g.drawImage(k === 'dull' ? IMG.dullKeys : IMG.keys, k === 'dull' ? 0 : FACE.indexOf(k) * 256, sy, 256, ph, x - W_ / 2, y - H / 2, W_, H); return; }
  const i = IMG[k === 'trap' ? k : k + l];
  if (i) g.drawImage(i, x - W_ / 2, y - H / 2, W_, H);
  else { g.fillStyle = LANE[l]; g.beginPath(); g.ellipse(x, y, W_ * .4, H * .4, 0, 0, 7); g.fill(); }
}
function glow(l, s, col, a) {
  const u = laneU(l), x = X(u, s), y = Y(s, u), R = geo.lw * K(s) * .78, b = g.createRadialGradient(x, y, R * .3, x, y, R); b.addColorStop(0, col); b.addColorStop(1, col + '00');
  g.save(); g.globalAlpha *= a; g.translate(0, y * .28); g.scale(1, .72); g.fillStyle = b; g.fillRect(x - R, y - R, R * 2, R * 2); g.restore();
}
// The board itself, under the notes: its floor, lit lanes, beat lines and edges.
function bed(P, t, beat, p, ah, ink, edgeCol) {
  const top = S(1), bot = S(-.16), kind = geo.kind, rise = kind === 'rise', lit = l => P.down[l] ? 1 : t < P.flash[l] ? 0 : Math.max(0, 1 - (t - P.flash[l]) * 6);
  const down = (a, b, stops) => { const q = g.createLinearGradient(0, Y(a), 0, Y(b)); for (const [at, c] of stops) q.addColorStop(at, c); return q; };
  const floor = { highway: '#0a0610', lanes: '#070b1c', fan: '#14060e', split: '#0b0c10', rise: '#0a0610' }[kind];
  g.fillStyle = down(top, bot, [[0, floor + 'a0'], [.16, floor + 'e0'], [1, floor + 'f2']]); roads(1, top, bot);
  if (kind === 'lanes') {                                         // long touch pads run from the bars to the bottom of the screen
    const y0 = Y(bot); g.fillStyle = floor + 'f2'; g.fillRect(X(-1, 1), y0 - 1, geo.hw * 2, h - y0 + 1);
    for (let l = 0; l < 4; l++) {
      const x = X(l / 2 - 1, 1) + 4, y = geo.hit + geo.lw * .34, H = Math.max(20, h - y - 8), k = lit(l); g.fillStyle = ink(l); g.globalAlpha = .13 + .5 * k; g.beginPath(); g.roundRect(x, y, geo.lw - 8, H, Math.min(16, geo.lw * .16)); g.fill();
      g.globalAlpha = .55 + .45 * k; g.strokeStyle = ink(l); g.lineWidth = 2; g.stroke(); g.globalAlpha = .07; quad(l / 2 - 1, l / 2 - .5, top, 1); g.fill();
    }
  }
  if (kind === 'fan') { g.strokeStyle = '#ff9ab8'; g.lineWidth = 1; for (let i = 0; i < 22; i++) { g.globalAlpha = .05 + .07 * i / 22; across(top + (bot - top) * i / 21); } }   // grooves, like a record
  for (let l = 0; l < 4; l++) {
    const k = lit(l); if (k <= 0) continue;
    g.globalAlpha = k; g.fillStyle = down(.62, 1, [[0, ink(l) + '00'], [1, ink(l) + '88']]); const [a, b] = geo.gap ? [l / 2 - 1 + (l === 2 ? 1e-6 : 0), l / 2 - .5 - (l === 1 ? 1e-6 : 0)] : [l / 2 - 1, l / 2 - .5]; quad(a, b, .62, bot); g.fill();
  }
  // beat lines sit on the same clock as the music
  for (let b = Math.floor(beat - .5); b * G.beat < t + ah; b++) {
    const z = (b * G.beat - t) / ah; if (z < -.16) continue; const s = S(z), bar = b % 4 === 0;
    g.strokeStyle = bar ? '#ffffff' : '#b8a8c4'; g.globalAlpha = (bar ? .5 : .2) * Math.min(1, (1 - z) * 5); g.lineWidth = (bar ? 3.5 : 2) * K(s) + .3; across(s);
  }
  if (rise) for (let l = 0; l < 4; l++) {                          // a string for each lane, shaking when its key is played
    const u = laneU(l), k = lit(l); g.globalAlpha = .55 + .45 * k; g.strokeStyle = ink(l); g.lineWidth = 2.5 + 2 * k; g.beginPath();
    for (let i = 0; i <= 40; i++) { const s = top + (1 - top) * i / 40; g.lineTo(X(u, s) + (calm || !k ? 0 : Math.sin(i * .9 + t * 70) * k * geo.lw * .05 * Math.sin(i / 40 * Math.PI)), Y(s)); } g.stroke();
  }
  const rail = (u, edge) => { const c = edge ? edgeCol : '#8a7a96', q = edge ? .014 : .004; g.fillStyle = down(top, .7, [[0, c + '00'], [1, c]]); g.globalAlpha = edge ? .65 + .35 * p : .4; const a = u - q, b = u + q; if (geo.gap && Math.abs(u) < .1) quad(u < 0 ? a - q : 1e-6, u < 0 ? -1e-6 : b + q, top, bot); else quad(a, b, top, bot); g.fill(); };
  if (geo.gap) [[-1, 1], [-.5], [-.001, 1], [.001, 1], [.5], [1, 1]].forEach(([u, e]) => rail(u, e)); else for (let i = 0; i <= 4; i++) if (!rise || i % 4 === 0) rail(i / 2 - 1, i % 4 === 0);
  g.globalAlpha = 1;
}
// Which lane a finger on the glass means: the nearest one, with a little room outside the edges.
function tapLane(x) {
  let best = -1, d = Math.max(geo.lw * .75, geo.gap + geo.lw * .5); for (let l = 0; l < 4; l++) { const q = Math.abs(x - X(laneU(l), 1)); if (q <= d) { d = q; best = l; } } return best;
}

// ---------- the picker in Settings: small live pictures of each board
function boardCards() {
  if (!$('boards').children.length) $('boards').innerHTML = Object.entries(BOARD).map(([k, b]) => `<button data-v="${k}"><canvas width="220" height="300" aria-hidden="true"></canvas>${b.name}</button>`).join('');
  for (const b of $('boards').children) b.setAttribute('aria-pressed', b.dataset.v === save.board);
  $('boardsay').textContent = BOARD[save.board].say + '.';
}
async function boardShots() {
  boardCards(); await Promise.all([art, boardArt()]); if (mode !== 'menu' || $('setup').hidden) return; const was = [w, h, g, G, save.board];
  const notes = [[.1, 1], [.28, 0], [.42, 2], [.58, 3], [.76, 1]].map(([t, lane]) => ({ t, lane, j: -1 })), P = { ...player(0, song(), 'easy'), notes, ah: 1 };
  try { G = { beat: .5, s: song(), vs: false, boss: null, P: [P] }; for (const b of $('boards').children) { save.board = b.dataset.v; const c = b.firstElementChild; w = 330; h = 450; g = c.getContext('2d'); g.setTransform(c.width / w, 0, 0, c.height / h, 0, 0); g.clearRect(0, 0, w, h); road(P, 0, 0, 0, .5); } }
  finally { [w, h, g, G, save.board] = was; }
}
function bindBoards() { $('boards').onclick = e => { const b = e.target.closest('button'); if (!b) return; save.board = b.dataset.v; store(); boardCards(); }; }

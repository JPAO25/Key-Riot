'use strict';
// ---------- audio
let ctx, out, mus, leadGain, songs = [], buffers = {};
function audio() {
  if (!ctx) {
    ctx = new (window.AudioContext || window.webkitAudioContext)({ latencyHint: 'interactive' });
    out = ctx.createGain(); out.connect(ctx.destination);
    mus = ctx.createGain(); mus.connect(out); leadGain = ctx.createGain(); leadGain.connect(mus);
  }
  if (ctx.state !== 'running') ctx.resume();
  return ctx;
}
// Where the ear is on the audio clock at a performance.now() moment, in seconds.
let clk = null;
function sampleClock() {
  const now = performance.now(); let s = null;
  const ts = ctx.getOutputTimestamp && ctx.getOutputTimestamp();
  if (ts && ts.performanceTime > 0 && ts.contextTime > 0) {
    const guess = ts.contextTime + (now - ts.performanceTime) / 1000;
    if (Math.abs(ctx.currentTime - guess) < .6) s = ts.contextTime - ts.performanceTime / 1000;
  }
  if (s === null) s = ctx.currentTime - (ctx.outputLatency || ctx.baseLatency || 0) - now / 1000;
  clk = clk === null || Math.abs(s - clk) > .06 ? s : clk + (s - clk) * .04;
}
const heard = ms => ms / 1000 + clk;

async function getBytes(url, onPart) {
  const r = await fetch(url); if (!r.ok) throw new Error(url);
  if (!r.body) { const b = await r.arrayBuffer(); onPart(b.byteLength); return b; }
  const rd = r.body.getReader(), parts = []; let n = 0;
  for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; onPart(value.length); }
  const u = new Uint8Array(n); let p = 0; for (const x of parts) { u.set(x, p); p += x.length; }
  return u.buffer;
}
// Browsers pad MP3s differently. Each file opens with a marker spike 0.4 s before beat one:
// find it, measure this browser's true offset, then erase it.
function align(buf) {
  const d = buf.getChannelData(0), end = Math.floor(buf.sampleRate * .42); let max = 0, i = 0;
  for (let k = 0; k < end; k++) max = Math.max(max, Math.abs(d[k]));
  while (i < end && Math.abs(d[i]) < max * .5) i++;
  for (let c = 0; c < buf.numberOfChannels; c++) buf.getChannelData(c).fill(0, 0, end);
  return { buf, zero: i / buf.sampleRate + .4 };
}
async function loadSong(key) {
  if (buffers[key]) return buffers[key];
  let got = 0; const total = 4.5e6;
  const part = n => { got += n; $('lmsg').textContent = (got / 1e6).toFixed(1) + ' MB of about ' + (total / 1e6) + ' MB'; };
  const raw = await Promise.all(['back', 'lead'].map(p => getBytes(`audio/${key}-${p}.mp3`, part)));
  $('lmsg').textContent = 'Tuning up';
  const dec = await Promise.all(raw.map(b => new Promise((ok, no) => ctx.decodeAudioData(b, ok, no))));
  buffers = { [key]: dec.map(align) };          // keep one song in memory
  return buffers[key];
}
function tick(at, hi) {
  const o = ctx.createOscillator(), g = ctx.createGain(); o.frequency.value = hi ? 1760 : 1175; o.type = 'triangle';
  g.gain.setValueAtTime(.0001, at); g.gain.exponentialRampToValueAtTime(.5, at + .002); g.gain.exponentialRampToValueAtTime(.0001, at + .07);
  o.connect(g).connect(out); o.start(at); o.stop(at + .09); return o;
}
function thunk() {
  const o = ctx.createOscillator(), g = ctx.createGain(), t = ctx.currentTime; o.type = 'square';
  o.frequency.setValueAtTime(130, t); o.frequency.exponentialRampToValueAtTime(60, t + .06);
  g.gain.setValueAtTime(.09, t); g.gain.exponentialRampToValueAtTime(.0001, t + .08); o.connect(g).connect(out); o.start(t); o.stop(t + .1);
}

// ---------- images
const IMG = {}, tint = {};
const img = (k, src) => new Promise(ok => { const i = new Image(); i.onload = i.onerror = () => ok(IMG[k] = i.naturalWidth ? i : null); i.src = src; });
const art = Promise.all([['base', 'jpg'], ['beam', 'jpg'], ['wall', 'jpg'], ['spot', 'jpg'], ['crowd', 'webp'],
  ['trap', 'webp'],
  ...Object.keys(BOSS).flatMap(b => [[b + '_a', 'webp'], [b + '_b', 'webp']]),
  ...[0, 1, 2, 3].flatMap(l => ['note', 'gem', 'star', 'rec', 'grec', 'hit', 'ghit'].map(k => [k + l, 'webp']))].map(([k, e]) => img(k, `img/${k}.${e}`)));
function dullGems() {                                              // colourless notes for the blackout effect
  for (let l = 0; l < 4; l++) {
    const i = IMG['gem' + l]; if (!i || IMG['dull' + l]) continue;
    const c = document.createElement('canvas'), W_ = c.width = i.naturalWidth, H = c.height = i.naturalHeight, q = c.getContext('2d');
    q.drawImage(i, 0, 0); q.globalCompositeOperation = 'saturation'; q.fillStyle = '#808080'; q.fillRect(0, 0, W_, H); q.globalCompositeOperation = 'destination-in'; q.drawImage(i, 0, 0); IMG['dull' + l] = c;
  }
}
function dress(key) {
  dullGems();
  for (const k of ['beam', 'wall', 'spot']) {
    if (!IMG[k]) continue;
    const c = tint[k] || (tint[k] = document.createElement('canvas')), w = c.width = IMG[k].naturalWidth, h = c.height = IMG[k].naturalHeight, g = c.getContext('2d');
    g.drawImage(IMG[k], 0, 0); g.globalCompositeOperation = 'multiply'; g.fillStyle = LOOK[key][k]; g.fillRect(0, 0, w, h);
  }
}

// ---------- game state
let G = null, mode = 'menu';
const song = () => songs.find(s => s.key === save.song);
function rand(seed) { let a = seed; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function player(i, s, diff) {
  const D = DIFF[diff], notes = s.charts[diff].map(([t, lane, hold]) => ({ t, lane, hold, j: -1 }));
  return { i, diff, D, notes, traps: [], head: 0, score: 0, bonus: 0, streak: 0, max: 0, n: [0, 0, 0, 0, 0], early: 0, late: 0, stray: 0, sum: 0,
    crowd: save.mode === 'boss' ? 100 : 55, devs: [], holds: 0, down: [0, 0, 0, 0], flash: [-9, -9, -9, -9], fx: [], word: null, eff: {}, note: null, ah: D.ahead / speed(), mute: false, boosts: 0, sprung: 0 };
}
// Boosts replace ordinary notes. Traps sit alone in a lane that is empty around them, so avoiding one never costs a real note.
function sprinkle(p, s, seed) {
  const r = rand(seed), beat = 60 / s.bpm; let next = 8 * beat, trap = 14 * beat;
  for (const n of p.notes) {
    if (n.t >= next && !n.hold) { n.boost = GOOD[Math.floor(r() * 4)]; next = n.t + (10 + r() * 8) * beat; }
    else if (n.t >= trap && n.t < s.end - 3) {
      const free = [0, 1, 2, 3].filter(l => !p.notes.some(m => m.lane === l && m.t - .4 < n.t && m.t + m.hold + .4 > n.t));
      if (free.length) { p.traps.push({ t: n.t, lane: free[Math.floor(r() * free.length)], curse: BAD[Math.floor(r() * BAD.length)] }); trap = n.t + (8 + r() * 8) * beat; }
    }
  }
}
function newGame(demo) {
  const s = song(), beat = 60 / s.bpm, vs = save.mode === 'vs', P = [player(0, s, save.diff)]; if (vs) P.push(player(1, s, save.diff2));
  if (save.fx) P.forEach((p, i) => sprinkle(p, s, s.bpm * 7 + (vs && save.diff === save.diff2 ? 0 : i)));
  G = { s, demo, beat, vs, P, T0: 0, src: [], now: -9, mute: false, lastFrame: 0, boss: null };
  P.forEach((p, i) => equip(p, i ? save.hero2 : save.hero, save.mode === 'boss' ? save.boss : null, p.notes.length));
  if (save.mode === 'boss') {
    const B = BOSS[save.boss], bar = 4 * beat, step = Math.round(15 / bar) * bar, W = [];
    for (let t = step; t < s.end - 4; t += step) {        // two bars of glowing notes, then the attack lands
      const g_ = P[0].notes.filter(n => n.t >= t - 2 * bar - .01 && n.t < t - .01); if (g_.length < 3) continue;
      const w_ = { t, from: t - 2 * bar, notes: g_, atk: B.atk[W.length % B.atk.length], done: false }; g_.forEach(n => n.guard = w_); W.push(w_);
    }
    G.boss = { ...B, key: save.boss, max: P[0].notes.length * B.hp, hp: P[0].notes.length * B.hp, W, hurt: -9, act: -9, say: null, deadAt: null, finT: null };
  }
}
function runFrom(p) {
  stopSrc(); clk = null; sampleClock(); mus.gain.cancelScheduledValues(0); mus.gain.setValueAtTime(1, ctx.currentTime);
  const t = ctx.currentTime + .15; G.T0 = t - p;
  const [b, l] = buffers[G.s.key];
  for (const [x, node] of [[b, mus], [l, leadGain]]) {
    const n = ctx.createBufferSource(); n.buffer = x.buf; n.connect(node);
    n.start(Math.max(t, G.T0), x.zero + Math.max(0, p)); G.src.push(n);
  }
  for (let i = 1; i <= 4; i++) if (-i * G.beat >= p - .001) G.src.push(tick(G.T0 - i * G.beat, i === 4));
  for (const p_ of G.P) p_.mute = false; lead(true); if (G.boss && G.boss.finT !== null) outro();
}
function stopSrc() { if (G) { for (const n of G.src) { try { n.stop(); } catch (e) {} n.disconnect(); } G.src = []; } }
function lead(on) { if (G.mute === !on) return; G.mute = !on; leadGain.gain.setTargetAtTime(on ? 1 : .12, ctx.currentTime, .012); }
const songTime = ms => heard(ms) - G.T0 - save.offset / 1000;
const mult = p => Math.min(4, 1 + Math.floor(p.streak / 10));
const has = (p, k) => p.eff[k] > G.now;
const rate = p => mult(p) * (has(p, 'double') ? 2 : 1) * (has(p, 'half') ? .5 : 1);
const winOf = p => p.D.win * (has(p, 'steady') ? 1.4 : 1);
function give(p, k, from) {
  const E = EFF[k]; if (!E.good && from && p.ward > 0 && !G.boss) { p.ward--; p.note = { text: 'Blocked ' + E.name.toLowerCase(), good: true, at: G.now }; return; }
  p.eff[k] = G.now + E.sec; p.note = { text: (from ? from + ': ' : '') + E.name, good: E.good, at: G.now };
  if (k === 'shield') p.shield = 3; if (k === 'cheer') p.crowd = Math.min(100, p.crowd + 25);
}
const leadMix = () => lead(!G.P.every(p => p.mute));
function hurtBoss(x) {
  const b = G.boss; if (!b || b.finT !== null) return; b.hp = Math.max(0, b.hp - x); b.hurt = G.now; if (b.hp <= 0) finale();
}
// The boss is beaten, but the music isn't over: play on to the end of the phrase and land the last hit on its downbeat.
function finale() {
  const b = G.boss, p = G.P[0], bar = 4 * G.beat, phrase = bar * (bar > 2.5 ? 2 : 4); let T = Math.ceil((G.now + 4.5) / phrase) * phrase;
  if (T > G.s.end - 5) T = Math.max(G.s.end, G.now + .2);
  b.finT = T; b.finFrom = G.now; for (const a of b.W) if (!a.done) a.done = a.skip = true;
  for (const k of BAD) p.eff[k] = 0;
  p.notes = p.notes.filter(n => n.t < T + .02); p.traps = p.traps.filter(x => x.t < G.now + .5);
  const last = p.notes.filter(n => n.t > T - .02 && n.j < 0);
  for (const n of p.notes) if (n.t < T - .02) { n.hold = Math.min(n.hold, Math.max(0, T - n.t - .16)); if (n.t > G.now) n.fin = true; if (n.t > T - .09 && n.j < 0) n.cut = true; }
  p.notes = p.notes.filter(n => !n.cut);
  for (const l of [1, 2, 0, 3]) if (last.length < 2 && !last.some(n => n.lane === l)) { const n = { t: T, lane: l, hold: 0, j: -1 }; last.push(n); p.notes.push(n); }
  last.forEach(n => { n.fin = n.last = true; n.hold = 0; });
  b.say = { text: b.name + ' is reeling! Finish the phrase', good: true, at: G.now, long: true }; outro();
}
function outro() {                                                // let the final downbeat ring, then fade
  const T = G.boss.finT, at = Math.max(ctx.currentTime, G.T0 + T); if (T < G.s.end) { mus.gain.setValueAtTime(1, at + .12); mus.gain.exponentialRampToValueAtTime(.0001, at + 2.7); }
  const n = ctx.createBufferSource(), len = ctx.sampleRate * 2.4, buf = ctx.createBuffer(1, len, ctx.sampleRate), d = buf.getChannelData(0); for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.exp(-i / ctx.sampleRate / .55);
  const f = ctx.createBiquadFilter(), g_ = ctx.createGain(); f.type = 'highpass'; f.frequency.value = 3200; g_.gain.value = .2; n.buffer = buf; n.connect(f).connect(g_).connect(out); n.start(at); G.src.push(n);
  const o = ctx.createOscillator(), q = ctx.createGain(); o.frequency.setValueAtTime(120, at); o.frequency.exponentialRampToValueAtTime(38, at + .25); q.gain.setValueAtTime(.0001, at); q.gain.exponentialRampToValueAtTime(.6, at + .004); q.gain.exponentialRampToValueAtTime(.0001, at + 1.1); o.connect(q).connect(out); o.start(at); o.stop(at + 1.2); G.src.push(o);
}
function judge(p, note, j, dt) {
  note.j = j; note.dt = dt; const J = JUDGE[j]; stroke(p, note.lane, j === 4); p.n[j]++; p.sum += J.acc;
  const saved = j === 4 && has(p, 'shield') && p.shield > 0;
  if (saved) { p.shield--; if (!p.shield) p.eff.shield = 0; }
  else p.crowd = Math.max(0, Math.min(100, p.crowd + (J.crowd < 0 ? J.crowd * p.D.hurt * p.guard : J.crowd * (G.boss ? .35 : 1))));
  if (j === 4) { if (!saved) { if (p.streak > 4) p.lost = p.streak; p.streak = 0; } p.mute = true; }
  else {
    p.streak++; p.max = Math.max(p.max, p.streak); p.score += J.pts * rate(p) * (note.last ? 5 : note.fin ? 1.5 : 1); p.mute = false; p.devs.push(dt);
    p.charge = Math.min(100, p.charge + J.acc * p.gain);
    if (j > 0) dt < 0 ? p.early++ : p.late++;
    if (note.hold) note.on = true;
    p.fx.push({ lane: note.lane, at: G.now, j, seed: Math.random() * 9 });
    if (note.boost && j < 3) {
      p.boosts++;
      if (G.vs && p.boosts % 2) { const k = BAD[(p.boosts * 5 + note.lane) % BAD.length]; give(G.P[1 - p.i], k, 'Sent to you'); p.note = { text: 'You sent ' + EFF[k].name.toLowerCase(), good: true, at: G.now }; }
      else give(p, note.boost);
    }
    hurtBoss(J.acc * (1 + .1 * (mult(p) - 1)) * (has(p, 'double') ? 1.5 : 1) * p.dmg);
  }
  leadMix(); p.word = { j, dt, at: G.now, saved };
  counts(p); abilityHud(p); if (G.demo && p.charge >= 100 && (!G.boss || G.boss.W.some(a => a.told && !a.done))) useAbility(p.i);
  if (p.crowd <= 0 && !G.demo && (G.boss ? G.boss.finT === null : save.fail && !G.vs)) finish(true);
}
function press(i, lane, ms) {
  const p = G.P[i]; if (mode !== 'play' || !p) return;
  const t = songTime(ms), k = winOf(p), W = JUDGE[3].win * k; p.flash[lane] = t; p.down[lane]++;
  if (G.demo) return;
  let n = null;
  for (let q = p.head; q < p.notes.length && p.notes[q].t < t + W; q++) if (p.notes[q].lane === lane && p.notes[q].j < 0 && p.notes[q].t > t - W) { n = p.notes[q]; break; }
  if (!n) {
    const trap = p.traps.find(x => !x.hit && x.lane === lane && Math.abs(x.t - t) < .14);
    if (trap) { trap.hit = true; p.sprung++; p.streak = 0; give(p, trap.curse, 'Trap'); thunk(); }
    else if (t > -1) { p.stray++; stroke(p, lane, true); if (p.diff !== 'easy') p.streak = 0; thunk(); }
    counts(p); return;
  }
  const dt = t - n.t; judge(p, n, JUDGE.findIndex(J => Math.abs(dt) <= J.win * k), dt);
}
function release(i, lane, ms) {
  const p = G && G.P[i]; if (!p || mode !== 'play') return;
  p.down[lane] = Math.max(0, p.down[lane] - 1); if (p.down[lane]) return;
  const t = songTime(ms);
  for (const n of p.notes) if (n.on && n.lane === lane) endHold(p, n, t);
}
function endHold(p, n, t) { n.on = false; if (t >= n.t + n.hold - .15) { n.held = true; p.holds++; } else n.drop = t; }
function update(t) {
  const dt = Math.max(0, Math.min(.1, t - G.lastFrame)); G.lastFrame = t;
  for (const p of G.P) {
    const W = JUDGE[3].win * winOf(p), ah = Math.max(.34, p.D.ahead / speed() / (has(p, 'rush') ? 1.55 : 1)); p.ah += (ah - p.ah) * Math.min(1, dt * 5);
    for (let i = p.head; i < p.notes.length; i++) {
      const n = p.notes[i]; if (n.t > t + W) break;
      if (n.j < 0) {
        if (G.demo && t >= n.t) { p.flash[n.lane] = n.t; judge(p, n, 0, 0); }
        else if (t > n.t + W) judge(p, n, 4, 0);
        if (mode !== 'play') return;
      }
      if (n.on) { p.bonus += dt * 120 * rate(p); if (t >= n.t + n.hold) endHold(p, n, t); }
    }
    while (p.head < p.notes.length && p.notes[p.head].j >= 0 && !p.notes[p.head].on && p.notes[p.head].t + p.notes[p.head].hold < t - 1) p.head++;
    if (p.mute && !p.notes.slice(p.head, p.head + 6).some(n => Math.abs(n.t - t) < 1.2)) { p.mute = false; leadMix(); }
  }
  const b = G.boss;
  if (b) {
    for (const a of b.W) {
      if (a.done || b.finT !== null) continue;
      if (!a.told && t >= a.from - 1.2) { a.told = true; if (G.P[0].ward > 0) { G.P[0].ward--; cancelAttack(a, G.P[0], HEROES[G.P[0].hero].name + ' cancels the attack!'); continue; } b.say = { text: 'Attack coming! Hit every glowing note', at: t, long: true }; }
      if (t < a.t + .2) break;
      a.done = true; const p = G.P[0], miss = a.notes.filter(n => n.j === 4 || n.j < 0).length;
      if (miss === 0) { b.say = { text: 'Blocked! Big damage', good: true, at: t }; hurtBoss(b.max * .06); }
      else { b.act = t; p.crowd = Math.max(0, p.crowd - b.hit * p.D.hurt * p.guard * Math.min(1, .5 + miss / a.notes.length)); give(p, a.atk, b.name); b.say = { text: miss + ' got through', at: t }; counts(p); if (p.crowd <= 0 && !G.demo) return finish(true); }
    }
    if (b.finT !== null && b.deadAt === null && t >= b.finT) { b.deadAt = b.hurt = b.finT; b.say = { text: b.name + ' is down!', good: true, at: t, long: true }; }
    if (b.deadAt !== null && t > b.deadAt + 3.2) return finish(false);
  }
  if (t > G.s.end + (b && b.finT !== null ? 4 : 2)) finish(!!(b && b.finT === null));
}
const accuracy = p => { const n = p.n.reduce((a, b) => a + b); return n ? p.sum / n * 100 : 100; };
const total = p => Math.round(p.score + p.bonus);

// ---------- HUD
$('counts').innerHTML = JUDGE.map(J => `<dt style="--k:${J.col}">${J.name}</dt><dd id="n-${J.id}">0</dd>`).join('') +
  '<dt style="--k:#8d7f96">Early</dt><dd id="n-early">0</dd><dt style="--k:#8d7f96">Late</dt><dd id="n-late">0</dd><dt style="--k:#8d7f96">Stray keys</dt><dd id="n-stray">0</dd>';
function counts(p = G.P[0]) {
  if (G.vs) { $('vm' + p.i).textContent = `${mult(p)}x, streak ${p.streak}, ${accuracy(p).toFixed(1)}%`; $('vc' + p.i).innerHTML = JUDGE.map((J, i) => `<b style="color:${J.col}" title="${J.name}">${p.n[i]}</b>`).join(''); return; }
  JUDGE.forEach((J, i) => $('n-' + J.id).textContent = p.n[i]);
  $('n-early').textContent = p.early; $('n-late').textContent = p.late; $('n-stray').textContent = p.stray;
  $('streak').textContent = p.streak; $('mult').textContent = mult(p) + 'x'; $('acc').textContent = accuracy(p).toFixed(1) + '%';
  const m = $('meter').firstChild; m.style.width = p.crowd + '%'; m.style.background = p.crowd > 60 ? '#58e04a' : p.crowd > 28 ? '#ffd43a' : '#ff5a4d';
}

// ---------- drawing
const cv = $('c'), g = cv.getContext('2d'); let w = 0, h = 0;
function size() {
  w = innerWidth; h = innerHeight; const r = Math.min(devicePixelRatio || 1, 2, Math.sqrt(2.6e6 / (w * h)));
  cv.width = Math.round(w * r); cv.height = Math.round(h * r); g.setTransform(cv.width / w, 0, 0, cv.height / h, 0, 0);
}
addEventListener('resize', size); size();
// A high camera: gentle perspective, so notes stay well apart all the way down.
const HK = .8, FAR = 1 / (1 + HK);
let geo = {};
function layout(p) {
  const vs = G && G.vs && mode !== 'menu', top = G && G.boss ? h * .3 : vs ? Math.min(h * .2, 170) : h * .1, hit = h * .8;
  const hw = vs ? Math.min(w * .215, h * .33) : Math.min(w * .46, h * .35, 380), cx = vs ? w * (p && p.i ? .75 : .25) : w / 2;
  geo = { hw, lw: hw / 2, cx, hit, hor: (top - hit * FAR) / (1 - FAR), sway: 0 };
}
const S = z => 1 / (1 + HK * Math.max(z, -.16));
const Y = s => geo.hor + (geo.hit - geo.hor) * s;
const X = (u, s) => geo.cx + u * geo.hw * s + (geo.sway ? Math.sin(s * 9 + geo.sway) * geo.hw * .2 * (1 - s) * 2 : 0);
const laneU = l => (l - 1.5) / 2;
function quad(u0, u1, s0, s1) {
  g.beginPath(); const N = geo.sway ? 10 : 1;
  for (let i = 0; i <= N; i++) { const s = s0 + (s1 - s0) * i / N; g.lineTo(X(u0, s), Y(s)); }
  for (let i = N; i >= 0; i--) { const s = s0 + (s1 - s0) * i / N; g.lineTo(X(u1, s), Y(s)); }
  g.closePath();
}
function sprite(k, l, s, scale = 1) {
  const i = IMG[k === 'trap' ? k : k + l], W_ = geo.lw * s * 1.06 * scale, H = W_ * 264 / 384;
  if (i) g.drawImage(i, X(laneU(l), s) - W_ / 2, Y(s) - H / 2, W_, H);
  else { g.fillStyle = LANE[l]; g.beginPath(); g.ellipse(X(laneU(l), s), Y(s), W_ * .4, H * .4, 0, 0, 7); g.fill(); }
}
function glow(l, s, col, a) {
  const x = X(laneU(l), s), y = Y(s), R = geo.lw * s * .78, b = g.createRadialGradient(x, y, R * .3, x, y, R); b.addColorStop(0, col); b.addColorStop(1, col + '00');
  g.save(); g.globalAlpha *= a; g.translate(0, y * .28); g.scale(1, .72); g.fillStyle = b; g.fillRect(x - R, y - R, R * 2, R * 2); g.restore();
}
function shout(text, x, y, px, col, a = 1) { g.globalAlpha = a; g.font = `${px}px "Dela Gothic One",sans-serif`; g.lineWidth = px * .2; g.lineJoin = 'round'; g.strokeStyle = '#0a0610'; g.fillStyle = col; g.strokeText(text, x, y); g.fillText(text, x, y); g.globalAlpha = 1; }
function stage(beat, power) {
  const f = beat - Math.floor(beat), p = calm ? .5 : Math.exp(-f * 3.2), even = Math.floor(beat) % 2 === 0;
  const r = Math.max(w / 1600, h / 900) * 1.06, W_ = 1600 * r, H = 900 * r, x = (w - W_) / 2, y = Math.min(0, (h - H) / 2 - h * .02);
  g.globalAlpha = 1; g.fillStyle = '#050308'; g.fillRect(0, 0, w, h);
  if (IMG.base) g.drawImage(IMG.base, x, y, W_, H);
  g.globalCompositeOperation = 'lighter';
  const L = { wall: .35 + .5 * p * power, beam: (.22 + .5 * (even ? p : .15)) * power, spot: (.2 + .5 * (even ? .15 : p)) * power };
  for (const k in L) if (tint[k]) { g.globalAlpha = Math.min(1, L[k]); g.drawImage(tint[k], x, y, W_, H); }
  g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1;
  if (IMG.crowd) { const b = calm ? 0 : Math.abs(Math.sin(beat * Math.PI)) * h * .014 * power; g.drawImage(IMG.crowd, x, y + h * .035 - b, W_, H); }
}
function draw(t, ms) {
  const beat = t / G.beat, p = calm ? .4 : Math.exp(-(beat - Math.floor(beat)) * 3.5);
  stage(beat, .45 + Math.max(...G.P.map(q => q.crowd)) / 100 * .6);
  if (G.boss) drawBoss(t, beat);
  for (const q of G.P) drawHero(q, t);
  for (const q of G.P) road(q, t, ms, beat, p);
  overlay(t);
}
function road(P, t, ms, beat, p) {
  layout(P); geo.sway = has(P, 'wobble') ? ms / 260 : 0;
  const ah = P.ah, look = LOOK[G.s.key], plain = P.D.plain, grey = has(P, 'grey'), ink = l => grey ? '#a8a0ad' : LANE[l], small = has(P, 'tiny') ? .6 : 1;
  const top = S(1), bot = S(-.16);
  // road
  let gr = g.createLinearGradient(0, Y(top), 0, Y(bot)); gr.addColorStop(0, '#0a0610a0'); gr.addColorStop(.16, '#0a0610e0'); gr.addColorStop(1, '#0a0610f2');
  g.fillStyle = gr; quad(-1, 1, top, bot); g.fill();
  for (let l = 0; l < 4; l++) {
    const k = P.down[l] ? 1 : Math.max(0, 1 - (t - P.flash[l]) * 6); if (k <= 0 || t < P.flash[l]) continue;
    const a = g.createLinearGradient(0, Y(.62), 0, geo.hit); a.addColorStop(0, ink(l) + '00'); a.addColorStop(1, ink(l) + '88');
    g.globalAlpha = k; g.fillStyle = a; quad(l / 2 - 1, l / 2 - .5, .62, bot); g.fill(); g.globalAlpha = 1;
  }
  // beat lines sit on the same clock as the music
  for (let b = Math.floor(beat - .5); b * G.beat < t + ah; b++) {
    const z = (b * G.beat - t) / ah; if (z < -.16) continue; const s = S(z), bar = b % 4 === 0;
    g.strokeStyle = bar ? '#ffffff' : '#b8a8c4'; g.globalAlpha = (bar ? .5 : .2) * Math.min(1, (1 - z) * 5); g.lineWidth = (bar ? 3.5 : 2) * s + .3;
    g.beginPath(); g.moveTo(X(-1, s), Y(s)); g.lineTo(X(1, s), Y(s)); g.stroke();
  }
  for (let i = 0; i <= 4; i++) {
    const u = i / 2 - 1, edge = i % 4 === 0, a = g.createLinearGradient(0, Y(top), 0, Y(.7)), c = edge ? look.card : '#8a7a96';
    a.addColorStop(0, c + '00'); a.addColorStop(1, c); g.fillStyle = a; g.globalAlpha = edge ? .65 + .35 * p : .4;
    const q = edge ? .014 : .004; quad(u - q, u + q, top, bot); g.fill();
  }
  g.globalAlpha = 1;
  // targets
  for (let l = 0; l < 4; l++) sprite(P.down[l] || t - P.flash[l] < .09 && t >= P.flash[l] ? (plain ? 'ghit' : 'hit') : plain ? 'grec' : 'rec', l, 1, 1 + (P.down[l] ? 0 : .025 * p));
  // notes, far to near
  let last = P.head; while (last < P.notes.length && P.notes[last].t < t + ah) last++;
  for (let i = last - 1; i >= P.head; i--) {
    const n = P.notes[i], z = (n.t - t) / ah;
    if (n.hold && !n.held && (n.j < 0 || n.on || n.drop || n.j === 4)) {
      const a = Math.max(-.16, n.on ? 0 : z), b = Math.min(1, (n.t + n.hold - t) / ah), u = laneU(n.lane);
      if (b > a) {
        g.globalAlpha = n.drop || n.j === 4 ? .25 : n.on ? .95 : .7; g.fillStyle = ink(n.lane); const q = n.on ? .085 + .015 * Math.sin(ms / 30) : .075;
        quad(u - q, u + q, S(b), S(a)); g.fill(); g.fillStyle = '#ffffff'; g.globalAlpha *= .55; quad(u - .02, u + .02, S(b), S(a)); g.fill();
      }
    }
    if ((n.j < 0 || n.j === 4) && z > -.16) {
      g.globalAlpha = n.j === 4 ? .3 : Math.min(1, (1 - z) * 8); const s = S(z);
      if (has(P, 'flicker') && n.j < 0) g.globalAlpha *= calm ? .45 : .56 + .44 * Math.sin(ms / 150);
      if (n.j < 0 && n.guard && !n.guard.done) glow(n.lane, s, '#ffffff', .75 + .25 * p);
      if (n.j < 0 && n.fin) glow(n.lane, s, '#ffd43a', n.last ? 1 : .55 + .3 * p);
      if (n.j < 0 && n.boost) glow(n.lane, s, '#ffd43a', .8 + .2 * p);
      sprite(grey ? 'dull' : n.boost ? 'star' : plain ? 'gem' : 'note', n.lane, s, small);
    }
  }
  for (const x of P.traps) { const z = (x.t - t) / ah; if (x.hit || z > 1 || z < -.16) continue; g.globalAlpha = Math.min(1, (1 - z) * 8); glow(x.lane, S(z), '#ff2418', .4 + .3 * p); sprite('trap', x.lane, S(z), 1); }
  g.globalAlpha = 1;
  if (has(P, 'fog')) { const a = Math.min(1, P.eff.fog - t, 6 - (P.eff.fog - t)), f = g.createLinearGradient(0, Y(top), 0, Y(.93)); f.addColorStop(0, '#b9b3c6'); f.addColorStop(.62, '#a59fb4'); f.addColorStop(1, '#a59fb400'); g.globalAlpha = Math.max(0, a); g.fillStyle = f; quad(-1.06, 1.06, top, .93); g.fill(); g.globalAlpha = 1; }
  if (has(P, 'ink')) {                                           // blots slide slowly over the middle of the highway
    const a = Math.max(0, Math.min(1, (P.eff.ink - t) * 1.5, (6 - P.eff.ink + t) * 4)); g.fillStyle = '#4a2f8f'; g.strokeStyle = '#8f6cf0'; g.lineWidth = 3;
    [[-.55, .66, .95], [.35, .71, 1], [-.12, .8, .85], [.72, .83, .7]].forEach(([u, s_, r_], i) => {
      const s1 = s_ + (calm ? 0 : (6 - P.eff.ink + t) * .008), x = X(u, s1), y = Y(s1), R = geo.lw * .5 * r_; g.globalAlpha = a * .96;
      g.beginPath(); for (let k = 0; k <= 26; k++) { const q = k / 26 * Math.PI * 2, d = R * (1 + .16 * Math.sin(q * 5 + i * 2) + .1 * Math.sin(q * 8 + i)); g.lineTo(x + Math.cos(q) * d * 1.15, y + Math.sin(q) * d * .8); } g.stroke(); g.fill();
      for (let k = 0; k < 4; k++) { const q = k * 1.7 + i; g.beginPath(); g.arc(x + Math.cos(q) * R * 1.45, y + Math.sin(q) * R * 1.05, R * .12, 0, 7); g.fill(); }
    }); g.globalAlpha = 1;
  }
  // hit bursts
  g.globalCompositeOperation = 'lighter';
  P.fx = P.fx.filter(f => t - f.at < .45);
  for (const f of P.fx) {
    const k = (t - f.at) / .45, x = X(laneU(f.lane), 1), y = geo.hit, R = geo.lw; if (k < 0) continue;
    const b = g.createRadialGradient(x, y, 0, x, y, R * (.5 + k)); b.addColorStop(0, '#ffffff'); b.addColorStop(.25, LANE[f.lane]); b.addColorStop(1, LANE[f.lane] + '00');
    g.globalAlpha = (1 - k) ** 2 * (f.j ? .55 : .9); g.fillStyle = b; g.fillRect(x - R * 1.5, y - R * 1.5, R * 3, R * 3);
    if (!calm && f.j < 2) { g.fillStyle = LANE[f.lane]; g.globalAlpha = 1 - k; for (let i = 0; i < 10; i++) { const a = f.seed + i * 2.4, v = R * (.8 + (i * 37 % 10) / 9), q = 5 * (1 - k) + 1; g.fillRect(x + Math.cos(a) * v * k * 1.3, y - Math.abs(Math.sin(a)) * v * 2.2 * k + R * 1.6 * k * k, q, q); } }
  }
  g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.textAlign = 'center';
  // key caps, hidden on Expert once the song starts
  const cap = G.vs ? (P.i ? ARW : PADS[save.pad].caps) : PADS[save.pad].caps.map((c, l) => ARW[l] + ' ' + c), px = Math.max(13, geo.lw * .19), ky = geo.hit + geo.lw * .6;
  if (!plain || t < 0) { g.font = `700 ${px}px Barlow,sans-serif`; cap.forEach((s, l) => { g.fillStyle = P.down[l] ? '#fff' : ink(l); g.fillText(s, X(laneU(l), 1.04), ky); }); }
  // the timing word sits below the targets, never over incoming notes
  if (P.word && t - P.word.at < .6) {
    const k = (t - P.word.at) / .6, J = JUDGE[P.word.j], big = geo.lw * .36 * (calm ? 1 : 1 + .2 * Math.exp(-k * 14)), y = Math.min(h - 8, ky + geo.lw * .42), a = Math.min(1, (1 - k) * 3), e = Math.round(P.word.dt * 1000);
    shout(P.word.saved ? 'Shielded' : J.name, geo.cx - (P.word.j > 0 && P.word.j < 4 ? geo.lw * .55 : 0), y, big, J.col, a);
    if (P.word.j > 0 && P.word.j < 4) { g.globalAlpha = a; g.font = `700 ${Math.max(15, big * .5)}px Barlow,sans-serif`; g.lineWidth = 5; const s = Math.abs(e) + ' ms ' + (e < 0 ? 'early' : 'late'); g.strokeText(s, geo.cx + geo.lw * 1.05, y); g.fillStyle = '#fff'; g.fillText(s, geo.cx + geo.lw * 1.05, y); g.globalAlpha = 1; }
  }
  if (t < 0) { const n = Math.ceil(-t / G.beat); if (n <= 4) shout(n, geo.cx, h * .52, geo.hw * .5, '#ffd43a'); }
  // active effects ride the rail as shrinking bars
  let ey = Y(.66); for (const k in P.eff) if (has(P, k)) { const E = EFF[k], x = X(-1, .6) - 8, lw = Math.min(110, geo.lw); g.fillStyle = '#0a0610cc'; g.fillRect(x - lw, ey, lw, 8); g.fillStyle = E.good ? '#58e04a' : '#ff5a4d'; g.fillRect(x - lw, ey, lw * Math.min(1, (P.eff[k] - t) / E.sec), 8); g.font = '700 14px Barlow,sans-serif'; g.textAlign = 'right'; g.lineWidth = 4; g.strokeStyle = '#0a0610'; const nm = E.name.split(':')[0]; g.strokeText(nm, x, ey - 5); g.fillText(nm, x, ey - 5); g.textAlign = 'center'; ey += 34; }
  if (P.note && t - P.note.at < 1.8) shout(P.note.text, geo.cx, G.boss ? h * .41 : Y(.585), Math.min(26, geo.hw * .105), P.note.good ? '#7dff6a' : '#ff7a6d', Math.min(1, (1.8 - t + P.note.at) * 2));
}
const flashImg = {};
function drawBoss(t, beat) {
  const b = G.boss, reel = b.finT !== null && b.deadAt === null, mad = t - b.act < 1.2 || b.W.some(a => !a.done && t > a.from - 1.2 && t < a.t + .2), im = IMG[b.key + (mad ? '_b' : '_a')]; if (!im) return;
  const H = h * .355, W_ = H * 4 / 3, hit = calm ? 0 : Math.max(0, 1 - (t - b.hurt) * 7), dead = b.deadAt === null ? 0 : Math.min(1, (t - b.deadAt) / 1.6), lunge = t - b.act < .5 && t >= b.act ? Math.sin((t - b.act) * Math.PI * 2) * h * .05 : 0;
  const x = w / 2 - W_ / 2 + Math.sin(t * 60) * hit * 5, y = h * .015 + (calm ? 0 : Math.abs(Math.sin(beat * Math.PI)) * -h * .008) + lunge + dead * dead * h * .5;
  const gl = g.createRadialGradient(w / 2, y + H * .5, 0, w / 2, y + H * .5, H * .8); gl.addColorStop(0, b.glow + (mad ? '77' : '44')); gl.addColorStop(1, b.glow + '00'); g.globalAlpha = 1 - dead; g.fillStyle = gl; g.fillRect(w / 2 - H, y - H * .3, H * 2, H * 1.6);
  g.save(); g.globalAlpha = 1 - dead; g.translate(x + W_ / 2, y + H / 2); g.rotate(dead * .7 + (reel && !calm ? Math.sin(t * 5) * .11 : 0)); g.drawImage(im, -W_ / 2, -H / 2, W_, H);
  if (hit > .05) { let f = flashImg[im.src]; if (!f) { f = flashImg[im.src] = document.createElement('canvas'); f.width = im.naturalWidth; f.height = im.naturalHeight; const q = f.getContext('2d'); q.drawImage(im, 0, 0); q.globalCompositeOperation = 'source-atop'; q.fillStyle = '#fff'; q.fillRect(0, 0, f.width, f.height); } g.globalAlpha = hit * .13 * (1 - dead); g.drawImage(f, -W_ / 2, -H / 2, W_, H); }
  g.restore();
}
function overlay(t) {
  g.textAlign = 'center'; const b = G.boss;
  if (b) {
  const bw = Math.min(420, w * .42), bx = w / 2 - bw / 2, by = h * .325 - 22; g.textAlign = 'center';
  g.fillStyle = '#0a0610d8'; g.fillRect(bx - 4, by - 4, bw + 8, 22); if (b.finT === null) { g.fillStyle = '#ff3b30'; g.fillRect(bx, by, bw * b.hp / b.max, 14); } else { g.fillStyle = '#ffd43a'; g.fillRect(bx, by, bw * Math.max(0, Math.min(1, (b.finT - t) / (b.finT - b.finFrom))), 14); }
  shout(b.finT !== null && b.deadAt === null ? 'Finish!' : b.name, w / 2, by - 8, 19, '#fff6ea');
  }
  if (b && b.say && t - b.say.at < (b.say.long ? 3 : 1.8)) shout(b.say.text, w / 2, h * .365, Math.min(28, w * .032), b.say.good ? '#7dff6a' : '#ffd43a');
  if (G.vs) { g.fillStyle = '#ffffff22'; g.fillRect(w / 2 - 1, h * .2, 2, h * .8); }
  const L = G.s.lyrics.find(l => t > l[0] - 1 && t < l[1] + .25);
  if (L && !b) {                                                    // sing-along line, lit word by word
    const px = Math.max(16, Math.min(30, w * .024)), y = G.vs ? Math.min(h * .2, 170) - 10 : h * .062; g.font = `700 ${px}px Barlow,sans-serif`; g.textAlign = 'left';
    const parts = L[3].map((x, i) => x[1].endsWith('-') ? x[1].slice(0, -1) : x[1] + ' '), W_ = parts.map(q => g.measureText(q).width), sum = W_.reduce((a, c) => a + c, 0); let x = w / 2 - sum / 2;
    g.fillStyle = '#0a0610d0'; g.fillRect(x - 14, y - px, sum + 24, px * 1.4); parts.forEach((q, i) => { g.fillStyle = t >= L[3][i][0] ? '#ffd43a' : '#fff6ea'; g.fillText(q, x, y); x += W_[i]; }); g.textAlign = 'center';
  }
  if (G.demo) { g.font = '700 16px Barlow,sans-serif'; g.fillStyle = '#fff'; g.textAlign = 'left'; g.fillText('Demo', 14, h - 14); g.textAlign = 'center'; }
  if (G.vs) G.P.forEach(p => $('vs' + p.i).textContent = total(p).toLocaleString()); else $('score').textContent = total(G.P[0]).toLocaleString();
  $('prog').firstChild.style.width = Math.max(0, Math.min(100, t / G.s.end * 100)) + '%';
}
function frame(ms) {
  requestAnimationFrame(frame);
  if (mode === 'play') {
    sampleClock(); const t = G.now = songTime(performance.now()); update(t); if (mode === 'play') draw(t, ms);
  } else if (mode === 'menu' || mode === 'load' || mode === 'res') { layout(); const s = song(); if (s) stage(calm ? .5 : ms / 60000 * s.bpm * .5, .8); }
  else if (mode === 'cal') { sampleClock(); const b = (heard(performance.now()) - C.T0) / .6; $('dot').style.opacity = b < 0 ? .2 : .2 + .8 * Math.exp(-(b % 1) * 5); if (heard(performance.now()) > C.end) calStop(); }
}

// ---------- screens
const SCR = ['menu', 'load', 'paused', 'calib', 'res', 'setup', 'heroes'];
function show(id) { SCR.forEach(s => $(s).hidden = s !== id); $('hud').hidden = !(id === null || id === 'paused'); }
let menuTicket = 0;
async function begin(demo) {
  audio(); const mine = ++menuTicket; mode = 'load'; show('load');
  try { await Promise.all([loadSong(save.song), art]); }
  catch (e) { console.error(e); mode = 'menu'; show('menu'); $('start').textContent = 'Could not load. Try again'; return; }
  if (mine !== menuTicket) return;
    await ctx.resume(); dress(save.song); newGame(demo); $('hud').className = save.mode; $('mlabel').textContent = G.boss ? 'Your energy' : 'Crowd'; G.P.forEach(p => { counts(p); abilityHud(p); }); await Promise.all(G.P.map(p => dressHero(p.hero))); show(null); document.activeElement?.blur(); mode = 'play';
  runFrom(-4 * G.beat - .4); G.lastFrame = -9;
}
function pause() { if (mode !== 'play') return; mode = 'paused'; G.at = G.now; for (const p of G.P) { p.down = [0, 0, 0, 0]; for (const n of p.notes) if (n.on) { n.on = false; n.drop = G.now; } } stopSrc(); show('paused'); $('resume').focus(); }
function resume() { if (mode !== 'paused') return; audio(); const p = Math.max(G.at - 2, -4 * G.beat - .4); show(null); document.activeElement?.blur(); G.lastFrame = 99; mode = 'play'; runFrom(p); for (const q of G.P) { q.word = null; q.fx = []; q.str = null; } }
function toMenu() { menuTicket++; stopSrc(); mode = 'menu'; paint(); show('menu'); $('start').focus(); }
function finish(failed) {
  mode = 'res'; stopSrc(); if (G.vs) return versus(); $('vres').hidden = true; $('sres').hidden = false; const p = G.P[0], B = G.boss, a = accuracy(p), sc = total(p), gr = failed ? 'F' : a >= 95 ? 'S' : a >= 88 ? 'A' : a >= 78 ? 'B' : a >= 65 ? 'C' : 'D';
  const id = bestId(), old = save.best[id], best = !failed && !G.demo && (!old || sc > old.score);
  if (best) { save.best[id] = { score: sc, acc: +a.toFixed(1), grade: gr }; store(); }
  $('grade').textContent = gr; $('rtitle').textContent = `${G.s.title}, ${p.D.name}${B ? (failed ? `: ${B.name} wins` : `: ${B.name} beaten`) : failed ? ': the crowd walked out' : G.demo ? ' (demo, not saved)' : best ? ': new best' : ''}`;
  $('rscore').textContent = sc.toLocaleString();
  const hn = p.notes.filter(n => n.hold).length;
  $('rstat').innerHTML = [['Accuracy', a.toFixed(1) + '%'], ['Best streak', p.max], ['Holds kept', p.holds + ' of ' + hn], ['Stray keys', p.stray], ...(save.fx ? [['Boosts', p.boosts], ['Traps hit', p.sprung]] : []), ...(B ? [['Attacks cancelled', p.cancels], ['Attacks blocked', B.W.filter(x => x.done && !x.skip && x.notes.every(n => n.j >= 0 && n.j < 4)).length + ' of ' + B.W.filter(x => x.done && !x.skip).length]] : [])].map(([k, v]) => `<span>${k} <b>${v}</b></span>`).join('');
  const m = Math.max(1, ...p.n);
  $('rbars').innerHTML = JUDGE.map((J, i) => `<div class="bar" style="--k:${J.col}"><span>${J.name}</span><i style="width:${Math.max(1, p.n[i] / m * 100)}%"></i><b>${p.n[i]}</b></div>`).join('');
  showReward(reward([{ p, acc: a, failed: !!failed, boss: B && B.key }])); show('res'); hist();
  const d = [...p.devs].sort((x, y) => x - y), med = d.length ? Math.round(d[d.length >> 1] * 1000) : 0;
  $('rtime').textContent = d.length ? `${p.early} early, ${p.late} late. Typical hit: ${med === 0 ? 'dead on' : Math.abs(med) + ' ms ' + (med < 0 ? 'early' : 'late')}.` : 'No notes hit.';
  $('fix').hidden = G.demo || d.length < 30 || Math.abs(med) < 12; $('fix').textContent = `Shift sync by ${med} ms`; $('fix').onclick = () => { setOff(save.offset + med); $('fix').hidden = true; };
  $('again').focus();
}
const bestId = () => save.song + '-' + save.diff + (save.mode === 'boss' ? '-' + save.boss : '') + (save.fx ? '-fx' : '');
function versus() {
  const [a, b] = G.P, x = total(a), y = total(b); $('sres').hidden = true; $('vres').hidden = false; if (!G.demo) save.duels = (save.duels || 0) + 1; showReward(reward([a, b].map((p, i) => ({ p, acc: accuracy(p), failed: false, won: i ? y > x : x > y })))); show('res'); $('fix').hidden = true;
  $('vwin').textContent = x === y ? 'Dead heat' : `Player ${x > y ? 1 : 2} wins${G.demo ? ' (demo)' : ''}`;
  $('vcols').innerHTML = G.P.map(p => `<div><h2>Player ${p.i + 1}, ${p.D.name}</h2><div class="num" style="font-size:36px">${total(p).toLocaleString()}</div><p>${accuracy(p).toFixed(1)}% accuracy, best streak ${p.max}</p>` + JUDGE.map((J, i) => `<div class="bar" style="--k:${J.col}"><span>${J.name}</span><i style="width:${Math.max(1, p.n[i] / Math.max(1, ...a.n, ...b.n) * 100)}%"></i><b>${p.n[i]}</b></div>`).join('') + '</div>').join('');
  $('again').focus();
}
function hist() {
  const c = $('hist'), W_ = c.clientWidth, H = c.clientHeight; c.width = W_ * 2; c.height = H * 2; const q = c.getContext('2d'); q.scale(2, 2);
  const N = 33, lim = .165 * G.P[0].D.win, b = Array(N).fill(0); G.P[0].devs.forEach(d => b[Math.max(0, Math.min(N - 1, Math.round((d / lim + 1) / 2 * (N - 1))))]++);
  const m = Math.max(1, ...b), bw = W_ / N;
  b.forEach((v, i) => { const e = Math.abs(i / (N - 1) * 2 - 1) * .165, J = JUDGE.find(j => e <= j.win + 1e-6) || JUDGE[3]; q.fillStyle = J.col; q.fillRect(i * bw + 1, H - 20 - v / m * (H - 24), bw - 2, Math.max(2, v / m * (H - 24))); });
  q.fillStyle = '#cdbfd0'; q.font = '600 14px Barlow,sans-serif'; q.fillText('Early', 0, H - 3); q.textAlign = 'center'; q.fillText('On the beat', W_ / 2, H - 3); q.textAlign = 'right'; q.fillText('Late', W_, H - 3);
}

// ---------- calibration
let C = null;
function calStart() {
  audio(); clk = null; sampleClock(); C = { T0: ctx.currentTime + .8, taps: [], src: [] }; C.end = C.T0 + .6 * 40;
  for (let i = 0; i < 40; i++) C.src.push(tick(C.T0 + i * .6, i % 4 === 0)); $('cmsg').textContent = '0 of 16'; $('cdone').textContent = 'Cancel'; mode = 'cal'; show('calib');
  document.activeElement?.blur();
}
function calTap(ms) {
  const x = (heard(ms) - C.T0) / .6, i = Math.round(x); if (i < 0) return; C.taps.push((x - i) * 600);
  $('cmsg').textContent = C.taps.length + ' of 16'; if (C.taps.length < 16) return;
  const s = C.taps.slice(3).sort((a, b) => a - b), md = Math.round(s[s.length >> 1]); setOff(md); C.src.forEach(o => { try { o.stop(); } catch (e) {} }); mode = 'caldone';
  $('cmsg').textContent = `Sync offset set to ${save.offset} ms.`; $('cdone').textContent = 'Done'; $('cdone').focus();
}
function calStop() { C.src.forEach(o => { try { o.stop(); } catch (e) {} }); mode = 'menu'; paint(); show('setup'); $('sdone').focus(); }

// ---------- menu
const setOff = v => { save.offset = Math.max(-300, Math.min(300, Math.round(v))); store(); paint(); };
const segs = (id, o, cur) => $(id).innerHTML = Object.entries(o).map(([k, v]) => `<button data-v="${k}" aria-pressed="${k === cur}">${v}</button>`).join('');
const names = o => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, v.name]));
function paint() {
  const A = album === null ? null : GENRES[album], cover = q => `img/cover_${q.art}.webp`;
  if (!A) $('songs').innerHTML = '<div class="wall">' + GENRES.map((q, i) => `<button data-a="${i}" class="${q.songs.includes(save.song) ? 'cur' : ''}"><img src="${cover(q)}" alt="" width="800" height="800"><span><b>${q.name}</b><small>${q.songs.length} songs</small></span></button>`).join('') + '</div>';
  else $('songs').innerHTML = `<div class="album"><img src="${cover(A)}" alt="" width="800" height="800"><div><button data-back>← All albums</button><h2>${A.name}</h2><p>${A.songs.length} songs</p></div></div><div class="set" style="--c:${A.c}" role="group" aria-label="Setlist">` + A.songs.map((k, i) => {
    const s = songs.find(q => q.key === k); if (!s) return '';
    const b = save.best[k + '-' + save.diff + (save.mode === 'boss' ? '-' + save.boss : '') + (save.fx ? '-fx' : '')], sec = Math.round(s.length);
    return `<button data-s="${k}" aria-pressed="${k === save.song}"><i>${i + 1}</i><span><b>${s.title}</b><small>${/vocals/.test(s.style) ? 'With vocals, ' : ''}${s.charts[save.diff].length} notes${b && save.mode !== 'vs' ? `, best ${b.grade} ${b.score.toLocaleString()}` : ''}</small></span><em>${Math.floor(sec / 60)}:${String(sec % 60).padStart(2, '0')}</em></button>`;
  }).join('') + '</div>';
  $('start').textContent = 'Play ' + song().title;
  heroCards(); segs('modes', { solo: 'Solo', boss: 'Boss', vs: '2 players' }, save.mode); segs('diffs', names(DIFF), save.diff); segs('diffs2', names(DIFF), save.diff2); segs('pads', { wasd: 'Arrows + WASD', dfjk: 'Arrows + DFJK' }, save.pad);
  $('dl').textContent = save.mode === 'vs' ? `Player 1 (${PADS[save.pad].name})` : 'Difficulty'; $('p2').hidden = save.mode !== 'vs'; $('bossrow').hidden = save.mode !== 'boss';
  $('bosses').innerHTML = Object.entries(BOSS).map(([k, b]) => `<button data-v="${k}" aria-pressed="${k === save.boss}"><img src="img/${k}_a.webp" alt="" width="640" height="480">${b.name}</button>`).join('');
  $('tip').textContent = save.mode === 'boss' ? `${BOSS[save.boss].name}: ${BOSS[save.boss].say.toLowerCase()}. Every hit does damage. Hit all the glowing notes to block an attack. Empty its bar, then finish the phrase. ${HEROES[save.hero].name}'s ${HEROES[save.hero].skill} can cancel an attack${HEROES[save.hero].foe === save.boss ? ', and this is their rival, so it charges faster' : ''}.` : save.mode === 'vs' ? 'Same keyboard, same song, highest score wins.' + (save.fx ? ' Every other gold note you hit sends a curse to your rival.' : '') : save.diff === 'expert' ? 'Expert has no arrows, the most notes and the tightest timing.' : '';
  for (const k of ['fx', 'fail', 'turbo']) { $(k).textContent = save[k] ? 'On' : 'Off'; $(k).setAttribute('aria-pressed', save[k]); }
  $('sp-').disabled = $('sp+').disabled = save.turbo; $('spv').textContent = speed().toFixed(1) + 'x'; $('ofv').textContent = save.offset + ' ms';
  const c = PADS[save.pad].caps; $('keys').innerHTML = LANE.map((k, i) => `<b style="--k:${k}">${save.mode === 'vs' ? c[i] : ARW[i] + ' or ' + c[i]}</b>`).join('') + (save.mode === 'vs' ? '<span>Player 1</span>' + LANE.map((k, i) => `<b style="--k:${k}">${ARW[i]}</b>`).join('') + '<span>Player 2</span>' : '') + (save.fx ? '<span>Gold star: boost. Black mine with a red X: do not press.</span>' : `<span>Hold long tails. Space${save.mode === 'vs' ? ' (P1) or Enter (P2)' : ''} uses your ability. Esc pauses.</span>`);
}
const seg = (id, key) => $(id).onclick = e => { const b = e.target.closest('button'); if (!b) return; save[key] = b.dataset.v; store(); paint(); $(id).querySelector('[aria-pressed=true]').focus(); };
seg('modes', 'mode'); seg('diffs', 'diff'); seg('diffs2', 'diff2'); seg('pads', 'pad'); seg('bosses', 'boss');
$('songs').onclick = e => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.a) openAlbum(+b.dataset.a); else if ('back' in b.dataset) closeAlbum(); else pick(b.dataset.s);
};
function openAlbum(i) { album = i; pick(GENRES[i].songs.includes(save.song) ? save.song : GENRES[i].songs[0]); }
function closeAlbum() { const i = album; album = null; paint(); $('songs').querySelector(`[data-a="${i}"]`).focus(); }
function pick(k) { save.song = k; store(); dress(k); paint(); $('songs').querySelector('[aria-pressed=true]')?.focus(); }
const sp = d => { save.speed = Math.max(.6, Math.min(3, +(save.speed + d).toFixed(1))); store(); paint(); };
$('sp-').onclick = () => sp(-.1); $('sp+').onclick = () => sp(.1); $('of-').onclick = () => setOff(save.offset - 5); $('of+').onclick = () => setOff(save.offset + 5);
for (const k of ['fail', 'fx', 'turbo']) $(k).onclick = () => { save[k] = !save[k]; store(); paint(); };
$('set').onclick = () => { show('setup'); $('sdone').focus(); }; $('sdone').onclick = toMenu;
$('start').onclick = () => begin(false); $('demo').onclick = () => begin(true); $('cal').onclick = calStart; $('cdone').onclick = calStop;
$('pause').onclick = $('pause2').onclick = pause; $('resume').onclick = resume; $('restart').onclick = () => begin(G.demo); $('again').onclick = () => begin(G.demo); $('quit').onclick = $('tomenu').onclick = toMenu;

// ---------- input
const lane = c => c in ARROWS ? [G && G.vs ? 1 : 0, ARROWS[c]] : c in PADS[save.pad].keys ? [0, PADS[save.pad].keys[c]] : [];
addEventListener('keydown', e => {
  if (e.metaKey || e.ctrlKey || e.altKey) return;
  const [who, l] = lane(e.code);
  if (mode === 'play') { if (l !== undefined) { e.preventDefault(); if (!e.repeat) press(who, l, e.timeStamp); } else if (e.code === 'Space') { e.preventDefault(); if (!e.repeat) useAbility(0); } else if (G.vs && (e.code === 'Enter' || e.code === 'NumpadEnter')) { e.preventDefault(); if (!e.repeat) useAbility(1); } else if (e.code === 'Escape' || e.code === 'KeyP') { e.preventDefault(); pause(); } }
  else if (mode === 'cal') { if (l !== undefined) { e.preventDefault(); if (!e.repeat) calTap(e.timeStamp); } else if (e.code === 'Escape') calStop(); }
  else if (mode === 'paused' && e.code === 'Escape') resume();
  else if (mode === 'menu' && !$('heroes').hidden && e.code === 'Escape') toMenu();
  else if (mode === 'menu' && !$('menu').hidden && album !== null && e.code === 'Escape') closeAlbum();
  else if (mode === 'menu' && !$('menu').hidden && e.code in ARROWS && songs.length) {
    e.preventDefault();
    if (album === null) {                                        // arrows walk the covers, Enter opens one
      const c = [...$('songs').querySelectorAll('[data-a]')], at = c.indexOf(document.activeElement); c[at < 0 ? 0 : (at + (l === 1 || l === 3 ? 1 : c.length - 1)) % c.length].focus(); return;
    }
    if (l === 1 || l === 2) { const a = GENRES[album].songs, i = a.indexOf(save.song); pick(a[(i + (l === 1 ? 1 : a.length - 1)) % a.length]); }
    else { const d = Object.keys(DIFF), i = d.indexOf(save.diff) + (l === 3 ? 1 : -1); if (d[i]) { save.diff = d[i]; store(); paint(); } }
    $('start').focus();
  }
});
addEventListener('keyup', e => { const [who, l] = lane(e.code); if (l !== undefined) release(who, l, e.timeStamp); });
const fingers = {};
cv.addEventListener('pointerdown', e => { if (mode !== 'play') return; const i = G.vs && e.clientX > w / 2 ? 1 : 0; layout(G.P[i]); const l = Math.floor((e.clientX - geo.cx) / geo.lw + 2); if (l < 0 || l > 3) return; fingers[e.pointerId] = [i, l]; press(i, l, e.timeStamp); });
for (const k of ['pointerup', 'pointercancel']) addEventListener(k, e => { if (e.pointerId in fingers) { release(...fingers[e.pointerId], e.timeStamp); delete fingers[e.pointerId]; } });
addEventListener('blur', pause); document.addEventListener('visibilitychange', () => { if (document.hidden) pause(); });

// ---------- start
bindHeroes();
document.fonts?.load('20px "Dela Gothic One"');
fetch('songs.json').then(r => r.json()).then(async s => { const rank = GENRES.flatMap(q => q.songs); songs = s.sort((a, b) => rank.indexOf(a.key) - rank.indexOf(b.key)); if (!song()) save.song = s[0].key; if (!DIFF[save.diff]) save.diff = 'easy'; if (!PADS[save.pad]) save.pad = 'wasd'; paint(); $('start').focus(); await art; dress(save.song); });
requestAnimationFrame(frame);

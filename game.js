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
  const cut = songs.find(s => s.key === key).cut;                  // the hosted page keeps both stems in one file, split at this byte
  let got = 0; const total = cut ? 2.4e6 : 3.6e6;
  const part = n => { got += n; $('lmsg').textContent = (got / 1e6).toFixed(1) + ' MB of about ' + (total / 1e6) + ' MB'; };
  const raw = cut ? await getBytes(`audio/${key}.mp3`, part).then(b => [b.slice(0, cut), b.slice(cut)]) : await Promise.all(['back', 'lead'].map(p => getBytes(`audio/${key}-${p}.mp3`, part)));
  $('lmsg').textContent = 'Tuning up';
  const dec = await Promise.all(raw.map(b => new Promise((ok, no) => ctx.decodeAudioData(b, ok, no))));
  buffers = { [key]: dec.map(align) };          // keep one song in memory
  return buffers[key];
}
// ---------- samples: a click on a song plays its best 5 seconds. teasers.json says which bytes of the two MP3s to fetch.
let TEASE = {}, tease = null, teaseNo = 0;
const teased = {}, TEASE_SEC = 5;
async function getSlice(url, from, len, signal) {
  const r = await fetch(url, { headers: { Range: `bytes=${from}-${from + len - 1}` }, signal }); if (!r.ok) throw new Error(url);
  if (r.status === 206 || !r.body) { const b = await r.arrayBuffer(); return r.status === 206 ? b : b.slice(from, from + len); }
  const rd = r.body.getReader(), u = new Uint8Array(len); let at = 0;            // no partial downloads here: read as far as needed, then hang up
  while (at < from + len) { const { done, value } = await rd.read(); if (done) break; const a = Math.max(0, from - at), b = Math.min(value.length, from + len - at); if (b > a) u.set(value.subarray(a, b), at + a - from); at += value.length; }
  rd.cancel().catch(() => {}); return u.buffer;
}
function stopTease() {
  teaseNo++; const T = tease; tease = null; if (!T) return; T.stop.abort(); document.querySelector('.set .hear')?.classList.remove('hear');
  if (T.gain) { T.gain.gain.cancelScheduledValues(0); T.gain.gain.setTargetAtTime(0, ctx.currentTime, .025); for (const n of T.src) n.stop(ctx.currentTime + .15); }
}
async function playTease(key) {
  const again = tease && tease.key === key; stopTease(); if (again || !TEASE[key]) return;      // a second click stops it
  audio(); const no = teaseNo, T = tease = { key, stop: new AbortController(), src: [] }, q = TEASE[key], cut = songs.find(s => s.key === key).cut;
  try {
    const pair = teased[key] || await Promise.all([['back', q[0], q[1]], ['lead', q[2], q[3]]].map(async ([p, a, n]) => { const b = await getSlice(cut ? `audio/${key}.mp3` : `audio/${key}-${p}.mp3`, cut && p === 'lead' ? a + cut : a, n, T.stop.signal); return new Promise((ok, no_) => ctx.decodeAudioData(b, ok, no_)); }));
    teased[key] = pair; await ctx.resume(); if (no !== teaseNo) return;
    const t = ctx.currentTime + .03, end = t + TEASE_SEC, v = T.gain = ctx.createGain(); v.connect(out);
    v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(1, t + .04); v.gain.setValueAtTime(1, end - .7); v.gain.linearRampToValueAtTime(0, end);
    for (const b of pair) { const n = ctx.createBufferSource(); n.buffer = b; n.connect(v); n.start(t, .078); n.stop(end); T.src.push(n); }      // skip the three run-up frames
    T.from = performance.now(); $('songs').querySelector(`[data-s="${key}"]`)?.classList.add('hear');
    T.src[0].onended = () => { if (tease === T) stopTease(); };
  } catch (e) { if (tease === T) { tease = null; if (e.name !== 'AbortError') console.error(e); } }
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
  ...[0, 1, 2, 3].flatMap(l => ['note', 'gem', 'star', 'rec', 'grec', 'hit', 'ghit'].map(k => [k + l, 'webp']))].map(([k, e]) => img(k, ICON[k] || `img/${k}.${e}`)));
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
    crowd: facing() ? 100 : 55, devs: [], holds: 0, down: [0, 0, 0, 0], flash: [-9, -9, -9, -9], fx: [], word: null, eff: {}, note: null, ah: D.ahead / speed(), mute: false, boosts: 0, sprung: 0 };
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
  if (save.fx && !dueling()) P.forEach((p, i) => sprinkle(p, s, s.bpm * 7 + (vs && save.diff === save.diff2 ? 0 : i)));
  G = { s, demo, beat, vs, P, venue: facing() ? BOSS[save.boss].stage : run ? run.venue : null, T0: 0, src: [], now: -9, mute: false, lastFrame: 0, boss: null, duel: null };
  if (dueling()) newDuel();
  P.forEach((p, i) => equip(p, i ? save.hero2 : save.hero, facing() ? save.boss : null, p.notes.length));
  if (save.mode === 'boss') {
    const B = run ? { ...BOSS[save.boss], ...run.foe } : BOSS[save.boss], bars = Math.max(3, Math.round((B.gap || 15) / (4 * beat))), W = []; planAttacks(W, bars * 4 * beat, bars, B.atk);
    G.boss = { ...B, key: save.boss, max: P[0].notes.length * B.hp, hp: P[0].notes.length * B.hp, W, bars, mad: false, bolts: [], hurt: -99, act: -99, say: null, deadAt: null, finT: null };
  }
}
// Attacks from time t on, this many bars apart: two bars of glowing notes, then the attack lands.
function planAttacks(W, t, bars, atk) {
  const bar = 4 * G.beat;
  for (; t < G.s.end - 4; t += bars * bar) {
    const g_ = G.P[0].notes.filter(n => n.t >= t - 2 * bar - .01 && n.t < t - .01); if (g_.length < 3) continue;
    const w_ = { t, from: t - 2 * bar, notes: g_, atk: atk[W.length % atk.length], done: false }; g_.forEach(n => n.guard = w_); W.push(w_);
  }
}
// A boss down to 40% loses its temper: the attacks you can't see yet are planned again, closer together.
const FURY = .4;
function enrage() {
  const b = G.boss, bar = 4 * G.beat, soon = G.now + 3, keep = b.W.filter(a => a.done || a.from < soon); b.mad = true;
  for (const a of b.W) if (!keep.includes(a)) a.notes.forEach(n => delete n.guard);
  b.W = keep; const last = keep.length ? keep[keep.length - 1].t : 0; planAttacks(b.W, (Math.ceil(Math.max(last, soon) / bar - .001) + 2) * bar, Math.max(3, Math.round(b.bars * .6)), b.atk);
  b.fury = G.now; b.say = { text: b.name + ' is furious! Attacks come faster', at: G.now, long: true };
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
  for (const p_ of G.P) p_.mute = false; G.mute = false; leadGain.gain.cancelScheduledValues(0); leadGain.gain.setValueAtTime(G.duel && G.boss.finT === null ? 0 : 1, ctx.currentTime); if (G.duel) duelRewind(p); if (G.boss && G.boss.finT !== null) outro();
}
function stopSrc() { if (G) { for (const n of G.src) { try { n.stop(); } catch (e) {} n.disconnect(); } G.src = []; } }
function lead(on) { if (G.mute === !on || G.duel && G.boss.finT === null) return; G.mute = !on; leadGain.gain.setTargetAtTime(on ? 1 : .12, ctx.currentTime, .012); }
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
  const b = G.boss; if (!b || b.finT !== null) return; b.hp = Math.max(0, b.hp - x); if (x > b.max * .04) b.bolts.push({ at: G.now, big: true }); b.hurt = G.now; if (b.hp <= 0) finale(); else if (!G.duel && !b.mad && b.hp <= b.max * FURY) enrage();
}
// The boss is beaten, but the music isn't over: play on to the end of the phrase and land the last hit on its downbeat.
function finale() {
  const b = G.boss, p = G.P[0], bar = 4 * G.beat, phrase = bar * (bar > 2.5 ? 2 : 4); let T = Math.ceil((G.now + 4.5) / phrase) * phrase;
  if (T > G.s.end - 5) T = Math.max(G.s.end, G.now + .2);
  if (G.duel) duelEnding(T); b.finT = T; b.finFrom = G.now; if (G.duel) { G.mute = true; lead(true); } for (const a of b.W) if (!a.done) a.done = a.skip = true;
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
  else p.crowd = Math.max(0, Math.min(100, p.crowd + (J.crowd < 0 ? J.crowd * p.D.hurt * p.guard : J.crowd * (G.duel ? .5 : G.boss ? .35 : 1))));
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
    if (G.boss && G.boss.bolts.length < 8) G.boss.bolts.push({ at: G.now });
    if (G.duel && note.r) duelHit(p, note, J); else hurtBoss(J.acc * (1 + .1 * (mult(p) - 1)) * (has(p, 'double') ? 1.5 : 1) * p.dmg);
  }
  leadMix(); p.word = { j, dt, at: G.now, saved };
  counts(p); abilityHud(p); if (G.demo && p.charge >= 100 && (!G.boss || G.boss.W.some(a => a.told && !a.done))) useAbility(p.i);
  if (p.crowd <= 0 && !G.demo && (G.boss ? G.boss.finT === null : save.fail && !G.vs)) finish(true);
}
function press(i, lane, ms) {
  const p = G.P[i]; if (mode !== 'play' || !p) return;
  const t = songTime(ms), k = winOf(p), W = JUDGE[3].win * k; p.flash[lane] = t; p.down[lane]++;
  if (G.demo || G.duel && duelPress(p, lane, t)) return;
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
  if (G.duel) { duelUpdate(t); if (mode !== 'play') return; }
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
  if (G.boss) { $('dm').textContent = `${mult(p)}x, streak ${p.streak}, ${accuracy(p).toFixed(1)}%`; const e = $('de0').firstChild; e.style.width = p.crowd + '%'; e.style.background = p.crowd > 60 ? '#58e04a' : p.crowd > 28 ? '#ffd43a' : '#ff5a4d'; return; }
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
  const duel = G && G.boss && mode !== 'menu', vs = G && G.vs && mode !== 'menu', top = duel ? (w < h * 1.15 ? h * .47 : h * .2) : vs ? Math.min(h * .2, 170) : h * .1, hit = h * .8;
  const hw = duel ? Math.min(w * .44, h * .33, w >= h * 1.15 ? w * .2 : 1e9, 370) : vs ? Math.min(w * .215, h * .33) : Math.min(w * .46, h * .35, 380), cx = vs ? w * (p && p.i ? .75 : .25) : w / 2;
  geo = { hw, lw: hw / 2, cx, hit, hor: (top - hit * FAR) / (1 - FAR), sway: 0 };
}
const S = z => 1 / (1 + HK * Math.max(z, -.16));
const Y = s => geo.hor + (geo.hit - geo.hor) * s;
const X = (u, s) => geo.cx + u * geo.hw * s + (geo.cut ? (Math.floor(s * 7 + geo.cut) % 2 ? 1 : -1) * geo.hw * .17 * (1 - s) * 1.6 : 0) + (geo.sway ? Math.sin(s * 9 + geo.sway) * geo.hw * .2 * (1 - s) * 2 : 0);
const laneU = l => (l - 1.5) / 2;
function quad(u0, u1, s0, s1) {
  g.beginPath(); const N = geo.sway ? 10 : geo.cut ? 40 : 1;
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
  const V = venueNow(); if (V && V.base) return venueStage(V, p, even, beat, power);
  const r = Math.max(w / 1600, h / 900) * 1.06, W_ = 1600 * r, H = 900 * r, x = (w - W_) / 2, y = Math.min(0, (h - H) / 2 - h * .02);
  g.globalAlpha = 1; g.fillStyle = '#050308'; g.fillRect(0, 0, w, h);
  if (IMG.base) g.drawImage(IMG.base, x, y, W_, H);
  g.globalCompositeOperation = 'lighter';
  const L = { wall: .35 + .5 * p * power, beam: (.22 + .5 * (even ? p : .15)) * power, spot: (.2 + .5 * (even ? .15 : p)) * power };
  for (const k in L) if (tint[k]) { g.globalAlpha = Math.min(1, L[k]); g.drawImage(tint[k], x, y, W_, H); }
  g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1;
  if (IMG.crowd) { const b = calm ? 0 : Math.abs(Math.sin(beat * Math.PI)) * h * .014 * power; g.drawImage(IMG.crowd, x, y + h * .035 - b, W_, H); }
}
// Tour stages: the deck sits at 78% of the picture, so line that up with the players' feet.
const venueNow = () => { const k = G && G.venue && mode !== 'menu' ? G.venue : null; return k && VEN[k] && VEN[k].now; };
function venueStage(V, p, even, beat, power) {
  const slim = G.boss && w < h * 1.15, deck = slim ? h * .47 : h * .955, r = Math.max(w / 1600, (slim ? h * .5 : h) / 900 * 1.2), W_ = 1600 * r, H = 900 * r, x = (w - W_) / 2, y = Math.min(0, deck - H * .782);
  const L = { base: .82, wall: .30 + .45 * p * power, beam: (.16 + .42 * (even ? p : .15)) * power, spot: (.14 + .42 * (even ? .15 : p)) * power };
  for (const k in L) if (V[k]) { g.globalCompositeOperation = k === 'base' ? 'source-over' : 'lighter'; g.globalAlpha = Math.min(1, L[k]); g.drawImage(V[k], x, y, W_, H); }
  g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; if (y + H < h) { g.fillStyle = '#07050c'; g.fillRect(0, y + H - 2, w, h); }
}
function pit(beat, power) {                                       // the front rows, in front of the players
  if (!IMG.v_crowd) return; const slim = G.boss && w < h * 1.15, W_ = Math.max(w * 1.04, h * 1.5), H = W_ * 9 / 16, b = calm ? 0 : Math.abs(Math.sin(beat * Math.PI)) * h * .012 * power; if (slim) return;
  const more = run ? run.leg : 0;                                 // bigger tours pull bigger crowds, some holding up phone lights
  for (let i = more; i > 0; i--) { const s_ = 1 - i * .16, W2 = W_ * s_ * 1.25, H2 = H * s_ * 1.25, x = (w - W2) / 2; g.save(); g.globalAlpha = .9; g.translate(w, 0); g.scale(i % 2 ? -1 : 1, 1); g.translate(i % 2 ? 0 : -w, 0); g.drawImage(IMG.v_crowd, x, h * (1.03 - i * .012) - H2 + b * .6, W2, H2); g.restore(); }
  for (let i = 0; i < more * 16; i++) { const x = (i * .6180 % 1) * w, y = h * (.865 + (i * .377 % 1) * .07) - b; if (Math.abs(x - w / 2) < geo.hw * 1.15) continue; g.globalAlpha = .45 + (calm ? 0 : .3 * Math.sin(beat * .8 + i * 2.1)); g.fillStyle = i % 3 ? '#fff3d8' : '#cfe6ff'; g.beginPath(); g.arc(x, y, h * .0028, 0, 7); g.fill(); } g.globalAlpha = 1;
  g.drawImage(IMG.v_crowd, (w - W_) / 2, h * 1.075 - H - b, W_, H);
}
function draw(t, ms) {
  const beat = t / G.beat, p = calm ? .4 : Math.exp(-(beat - Math.floor(beat)) * 3.5);
  stage(beat, .45 + Math.max(...G.P.map(q => q.crowd)) / 100 * .6);
  if (G.boss) drawDuel(t, beat); else for (const q of G.P) drawHero(q, t);
  if (G.venue) pit(beat, .8);
  if (G.boss) { const a = Math.min(1, Math.max(0, (t + 4 * G.beat + .5) / .5)); if (a > 0) { g.save(); road(G.P[0], t, ms, beat, p, a); g.restore(); if (G.duel) drawTurn(t, p); } if (a < 1) versusCard(t); }
  else for (const q of G.P) road(q, t, ms, beat, p);
  overlay(t);
}
function road(P, t, ms, beat, p, open = 1) {
  layout(P); geo.sway = has(P, 'wobble') ? ms / 260 : 0; geo.cut = has(P, 'glitch') ? 1 + (calm ? 0 : Math.floor(ms / 420) * .5) : 0;
  const ah = P.ah * (has(P, 'tempo') ? 1 + .32 * Math.sin((6 - P.eff.tempo + t) * 2.1) : 1), look = LOOK[G.s.key], plain = P.D.plain, grey = has(P, 'grey'), ink = l => grey ? '#a8a0ad' : LANE[l], small = has(P, 'tiny') ? .6 : 1;
  const top = S(1), bot = S(-.16); if (open < 1) { g.beginPath(); g.rect(0, h - (h - Y(top) + 40) * open, w, h); g.clip(); }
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
    const n = P.notes[i], z = (n.t - t) / ah; if (n.hid && (n.j >= 0 || P.reveal !== n.r)) continue;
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
  if (has(P, 'dust')) {                                          // sand blowing across, thickest in the middle
    const a = Math.max(0, Math.min(1, P.eff.dust - t, (6 - P.eff.dust + t) * 3)); for (let i = 0; i < 15; i++) { const k = ((calm ? 0 : t * .22) + i * .618) % 1, s_ = .56 + (i * .382 % 1) * .33, x = X(-1.25 + k * 2.5, s_), y = Y(s_), R = geo.lw * (.75 + .35 * Math.sin(i * 2.7)) * s_, q = g.createRadialGradient(0, 0, 0, 0, 0, R); q.addColorStop(0, '#d0a873'); q.addColorStop(.5, '#b98f5ccc'); q.addColorStop(1, '#a87f4c00'); g.globalAlpha = a * .9 * Math.min(1, k * 6, (1 - k) * 6); g.fillStyle = q; g.save(); g.translate(x, y); g.scale(1.25, .62); g.fillRect(-R, -R, 2 * R, 2 * R); g.restore(); } g.globalAlpha = 1;
  }
  if (has(P, 'lights')) {                                        // darkness, with one lamp sweeping up and down the road
    const a = Math.max(0, Math.min(1, P.eff.lights - t, (6 - P.eff.lights + t) * 3)), c = calm ? .70 : .67 + .08 * Math.sin(ms / 620), y0 = Y(top), y1 = Y(bot), at = v => Math.max(0, Math.min(1, (Y(v) - y0) / (y1 - y0))), q = g.createLinearGradient(0, y0, 0, y1); q.addColorStop(0, '#05030a'); q.addColorStop(at(c - .10), '#05030a'); q.addColorStop(at(c), '#05030a00'); q.addColorStop(at(c + .09), '#05030a'); q.addColorStop(at(.86), '#05030a'); q.addColorStop(at(.95), '#05030a00'); q.addColorStop(1, '#05030a00'); g.globalAlpha = a * .93; g.fillStyle = q; quad(-1.04, 1.04, top, bot); g.fill(); g.globalAlpha = 1;
  }
  if (has(P, 'petals')) {                                        // marigolds drifting down the road
    const a = Math.max(0, Math.min(1, P.eff.petals - t, (6 - P.eff.petals + t) * 3)); for (let i = 0; i < 16; i++) { const k = ((calm ? 0 : t * .16) + i * .618) % 1, s_ = .55 + k * .37, u = (i * .7548 % 1) * 1.8 - .9 + (calm ? 0 : .08 * Math.sin(t * 2 + i)), x = X(u, s_), y = Y(s_), R = geo.lw * .24 * s_; g.globalAlpha = a * Math.min(1, (1 - k) * 6, k * 8 + .1); for (let j = 0; j < 8; j++) { const q = j * Math.PI / 4 + i; g.fillStyle = j % 2 ? '#ff8a0a' : '#ffb21a'; g.beginPath(); g.arc(x + Math.cos(q) * R * .55, y + Math.sin(q) * R * .45, R * .48, 0, 7); g.fill(); } g.fillStyle = '#e0560a'; g.beginPath(); g.arc(x, y, R * .4, 0, 7); g.fill(); } g.globalAlpha = 1;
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
  if (P.note && t - P.note.at < 1.8) shout(P.note.text, geo.cx, G.boss ? Y(.615) : Y(.585), Math.min(26, geo.hw * .105), P.note.good ? '#7dff6a' : '#ff7a6d', Math.min(1, (1.8 - t + P.note.at) * 2));
}
function overlay(t) {
  g.textAlign = 'center'; const b = G.boss;
  if (b) {
    const e = $('de1').firstChild, fin = b.finT !== null; e.style.width = (fin ? Math.max(0, Math.min(1, (b.finT - t) / (b.finT - b.finFrom))) : b.hp / b.max) * 100 + '%'; e.style.background = fin ? '#ffd43a' : '#ff3b30';
    const tx = fin && b.deadAt === null ? 'Finish the phrase!' : b.deadAt !== null ? 'Beaten' : G.duel ? duelText() : b.mad ? 'Furious: attacks come faster' : BOSS[b.key].say; if ($('ds').textContent !== tx) $('ds').textContent = tx;
  }
  if (b && b.say && t - b.say.at < (b.say.long ? 3 : 1.8)) shout(b.say.text, w / 2, w < h * 1.15 ? h * .5 : h * .232, Math.min(28, w * .032), b.say.good ? '#7dff6a' : '#ffd43a');
  if (G.vs) { g.fillStyle = '#ffffff22'; g.fillRect(w / 2 - 1, h * .2, 2, h * .8); }
  const L = G.s.lyrics.find(l => t > l[0] - 1 && t < l[1] + .25);
  if (L && !b) {                                                    // sing-along line, lit word by word
    const px = Math.max(16, Math.min(30, w * .024)), y = G.vs ? Math.min(h * .2, 170) - 10 : h * .062; g.font = `700 ${px}px Barlow,sans-serif`; g.textAlign = 'left';
    const parts = L[3].map((x, i) => x[1].endsWith('-') ? x[1].slice(0, -1) : x[1] + ' '), W_ = parts.map(q => g.measureText(q).width), sum = W_.reduce((a, c) => a + c, 0); let x = w / 2 - sum / 2;
    g.fillStyle = '#0a0610d0'; g.fillRect(x - 14, y - px, sum + 24, px * 1.4); parts.forEach((q, i) => { g.fillStyle = t >= L[3][i][0] ? '#ffd43a' : '#fff6ea'; g.fillText(q, x, y); x += W_[i]; }); g.textAlign = 'center';
  }
  if (G.demo) { g.font = '700 16px Barlow,sans-serif'; g.fillStyle = '#fff'; g.textAlign = 'left'; g.fillText('Demo', 14, h - 14); g.textAlign = 'center'; }
  if (G.vs) G.P.forEach(p => $('vs' + p.i).textContent = total(p).toLocaleString()); else $(b ? 'dscore' : 'score').textContent = total(G.P[0]).toLocaleString();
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
const SCR = ['menu', 'tour', 'load', 'paused', 'calib', 'res', 'setup', 'heroes'];
function show(id) { if (id !== 'menu') stopTease(); SCR.forEach(s => $(s).hidden = s !== id); $('hud').hidden = !(id === null || id === 'paused'); }
let menuTicket = 0;
async function begin(demo) {
  audio(); const mine = ++menuTicket; mode = 'load'; show('load');
  const V = facing() ? BOSS[save.boss].stage : run && run.venue;
  try { await Promise.all([loadSong(save.song), art, V && venue(V), V && !IMG.v_crowd && img('v_crowd', 'img/v_crowd.webp'), facing() && loadDuel(save.boss, save.hero)]); }
  catch (e) { console.error(e); if (run) { openTour(run.i, run.leg); $('tstory').textContent = 'That song could not load. Try again.'; return; } mode = 'menu'; show('menu'); $('start').textContent = 'Could not load. Try again'; return; }
  if (mine !== menuTicket) return;
  await ctx.resume(); dress(save.song); newGame(demo); $('hud').className = G.boss ? 'boss' : save.mode; if (G.boss) duelHud(); G.P.forEach(p => { counts(p); abilityHud(p); }); await Promise.all(G.P.map(p => dressHero(p.hero))); show(null); document.activeElement?.blur(); mode = 'play';
  $('quit').textContent = run ? 'Back to the map' : 'Song list'; runFrom(-4 * G.beat - (G.boss ? DUEL_LEAD : .4)); G.lastFrame = -99;
}
function skipIntro() { if (G && G.boss && G.now < -4 * G.beat - .6) { runFrom(-4 * G.beat - .4); G.lastFrame = -99; return true; } return false; }
function pause() { if (mode !== 'play') return; mode = 'paused'; G.at = G.now; for (const p of G.P) { p.down = [0, 0, 0, 0]; for (const n of p.notes) if (n.on) { n.on = false; n.drop = G.now; } } stopSrc(); show('paused'); $('resume').focus(); }
function resume() { if (mode !== 'paused') return; audio(); const p = Math.max(G.at - 2, -4 * G.beat - .4); show(null); document.activeElement?.blur(); G.lastFrame = 99; mode = 'play'; runFrom(p); for (const q of G.P) { q.word = null; q.fx = []; q.str = null; } }
function leave() { if (run) { const { i, leg: l } = run; menuTicket++; stopSrc(); mode = 'menu'; openTour(i, l); } else toMenu(); }
function toMenu() { menuTicket++; stopSrc(); mode = 'menu'; endRun(); paint(); show('menu'); $('start').focus(); }
function finish(failed) {
  mode = 'res'; stopSrc(); if (G.vs) return versus(); $('vres').hidden = true; $('sres').hidden = false; const p = G.P[0], B = G.boss, a = accuracy(p), sc = total(p), gr = failed ? 'F' : a >= 95 ? 'S' : a >= 88 ? 'A' : a >= 78 ? 'B' : a >= 65 ? 'C' : 'D';
  const id = bestId(), old = save.best[id], best = !failed && !G.demo && (!old || sc > old.score);
  if (best) { save.best[id] = { score: sc, acc: +a.toFixed(1), grade: gr }; store(); }
  $('grade').textContent = gr; $('rtitle').textContent = `${G.s.title}, ${p.D.name}${B ? (failed ? `: ${B.name} wins` : `: ${B.name} beaten`) : failed ? ': the crowd walked out' : G.demo ? ' (demo, not saved)' : best ? ': new best' : ''}`;
  $('rscore').textContent = sc.toLocaleString();
  const hn = p.notes.filter(n => n.hold).length;
  $('rstat').innerHTML = [['Accuracy', a.toFixed(1) + '%'], ['Best streak', p.max], ...(G.duel ? [] : [['Holds kept', p.holds + ' of ' + hn]]), ['Stray keys', p.stray], ...(save.fx && !G.duel ? [['Boosts', p.boosts], ['Traps hit', p.sprung]] : []), ...(G.duel ? duelStats() : B ? [['Attacks cancelled', p.cancels], ['Attacks blocked', B.W.filter(x => x.done && !x.skip && x.notes.every(n => n.j >= 0 && n.j < 4)).length + ' of ' + B.W.filter(x => x.done && !x.skip).length]] : [])].map(([k, v]) => `<span>${k} <b>${v}</b></span>`).join('');
  const m = Math.max(1, ...p.n);
  $('rbars').innerHTML = JUDGE.map((J, i) => `<div class="bar" style="--k:${J.col}"><span>${J.name}</span><i style="width:${Math.max(1, p.n[i] / m * 100)}%"></i><b>${p.n[i]}</b></div>`).join('');
  const T = run && !G.demo ? tourResult(p, !!failed, a) : null; $('tres').hidden = !T; $('tnext').hidden = !(T && T.next); $('tomenu').textContent = run ? 'Back to the map' : 'Song list'; $('again').className = T && T.next ? '' : 'go';
  if (T) { $('tres').innerHTML = `${starRow(T.got)}<div><h2>${T.head}</h2><p>${T.say}</p></div>`; $('tres').className = T.end ? 'end' : ''; if (T.next) { $('tnext').textContent = T.next[0]; $('tnext').onclick = T.next[1]; } }
  showReward(reward([{ p, acc: a, failed: !!failed, boss: B && B.key, duel: !!G.duel }])); show('res'); hist();
  const d = [...p.devs].sort((x, y) => x - y), med = d.length ? Math.round(d[d.length >> 1] * 1000) : 0;
  $('rtime').textContent = d.length ? `${p.early} early, ${p.late} late. Typical hit: ${med === 0 ? 'dead on' : Math.abs(med) + ' ms ' + (med < 0 ? 'early' : 'late')}.` : 'No notes hit.';
  $('fix').hidden = G.demo || d.length < 30 || Math.abs(med) < 12; $('fix').textContent = `Shift sync by ${med} ms`; $('fix').onclick = () => { setOff(save.offset + med); $('fix').hidden = true; };
  $(T && T.next ? 'tnext' : 'again').focus();
}
const bestId = (k = save.song) => k + '-' + save.diff + (facing() ? '-' + save.boss : '') + (dueling() ? '-call' : save.fx ? '-fx' : '');
function versus() {
  const [a, b] = G.P, x = total(a), y = total(b); $('sres').hidden = $('tres').hidden = $('tnext').hidden = true; $('again').className = 'go'; $('tomenu').textContent = 'Song list'; $('vres').hidden = false; if (!G.demo) save.duels = (save.duels || 0) + 1; showReward(reward([a, b].map((p, i) => ({ p, acc: accuracy(p), failed: false, won: i ? y > x : x > y })))); show('res'); $('fix').hidden = true;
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
  else $('songs').innerHTML = `<div class="album"><img src="${cover(A)}" alt="" width="800" height="800"><div><button data-back>← All albums</button><h2>${A.name}</h2><p>${A.songs.length} songs. Tap one to hear it.</p></div></div><div class="set" style="--c:${A.c}" role="group" aria-label="Setlist">` + A.songs.map((k, i) => {
    const s = songs.find(q => q.key === k); if (!s) return '';
    const b = save.best[bestId(k)], sec = Math.round(s.length);
    return `<button data-s="${k}" aria-pressed="${k === save.song}"><i>${i + 1}</i><span><b>${s.title}</b><small>${/vocals/.test(s.style) ? 'With vocals, ' : ''}${dueling() ? DUELS[k].r.length + ' rounds' : s.charts[save.diff].length + ' notes'}${b && save.mode !== 'vs' ? `, best ${b.grade} ${b.score.toLocaleString()}` : ''}</small></span><em>${Math.floor(sec / 60)}:${String(sec % 60).padStart(2, '0')}</em></button>`;
  }).join('') + '</div>';
  $('start').textContent = 'Play ' + song().title;
  const l = legNow(), F = frontier(l), n = allStars(); $('totour').style.backgroundImage = `linear-gradient(90deg,#1a0f24f2 30%,#1a0f2466),url(img/v_${TOUR[F].id}_base.jpg)`; $('totour').innerHTML = `<span><b>World Tour</b><small>${n ? (beaten(TOUR.length - 1, l) ? 'All four tours complete' : `${LEGS[l].name}, stop ${F + 1} of ${TOUR.length}: ${TOUR[F].city}`) + `, ${n} of ${maxStars} stars` : `Story mode: ${LEGS.length} tours, 10 cities, ${songs.length} songs, 10 bosses`}</small></span><em>${n ? 'Continue' : 'Start the tour'}</em>`;
  if (tease && tease.from) { const b = $('songs').querySelector(`[data-s="${tease.key}"]`); if (b) { b.classList.add('hear'); b.style.setProperty('--at', (tease.from - performance.now()) + 'ms'); } }
  heroCards(); segs('modes', { solo: 'Solo', boss: 'Boss', duel: 'Duel', vs: '2 players' }, save.mode); segs('diffs', names(DIFF), save.diff); segs('diffs2', names(DIFF), save.diff2); segs('pads', { wasd: 'Arrows + WASD', dfjk: 'Arrows + DFJK' }, save.pad);
  $('dl').textContent = save.mode === 'vs' ? `Player 1 (${PADS[save.pad].name})` : 'Difficulty'; $('p2').hidden = save.mode !== 'vs'; $('bossrow').hidden = !facing(); $('fxrow').hidden = dueling();
  $('bosses').innerHTML = Object.entries(BOSS).map(([k, b]) => `<button data-v="${k}" aria-pressed="${k === save.boss}"><img src="img/${k}_a.webp" alt="" width="640" height="480">${b.name}</button>`).join('');
  $('tip').textContent = dueling() ? `Call and response. ${BOSS[save.boss].name} plays a phrase and you play it back by ear. Then you improvise one it has to copy. The keys go from the lowest note on the left to the highest on the right, and you hear them before round one. ${DIFF[save.diff].name}: ${HELP[save.diff].say[0].toLowerCase() + HELP[save.diff].say.slice(1)}.` : save.mode === 'boss' ? `${BOSS[save.boss].name}: ${BOSS[save.boss].say.toLowerCase()}. Every hit does damage. Hit all the glowing notes to block an attack. Empty its bar, then finish the phrase. ${HEROES[save.hero].name}'s ${HEROES[save.hero].skill} can cancel an attack${HEROES[save.hero].foe === save.boss ? ', and this is their rival, so it charges faster' : ''}.` : save.mode === 'vs' ? 'Same keyboard, same song, highest score wins.' + (save.fx ? ' Every other gold note you hit sends a curse to your rival.' : '') : save.diff === 'expert' ? 'Expert has no arrows, the most notes and the tightest timing.' : '';
  for (const k of ['fx', 'fail', 'turbo']) { $(k).textContent = save[k] ? 'On' : 'Off'; $(k).setAttribute('aria-pressed', save[k]); }
  $('sp-').disabled = $('sp+').disabled = save.turbo; $('spv').textContent = speed().toFixed(1) + 'x'; $('ofv').textContent = save.offset + ' ms';
  const c = PADS[save.pad].caps; $('keys').innerHTML = LANE.map((k, i) => `<b style="--k:${k}">${save.mode === 'vs' ? c[i] : ARW[i] + ' or ' + c[i]}</b>`).join('') + (save.mode === 'vs' ? '<span>Player 1</span>' + LANE.map((k, i) => `<b style="--k:${k}">${ARW[i]}</b>`).join('') + '<span>Player 2</span>' : '') + (save.fx && !dueling() ? '<span>Gold star: boost. Black mine with a red X: do not press.</span>' : `<span>Hold long tails. Space${save.mode === 'vs' ? ' (P1) or Enter (P2)' : ''} uses your ability. Esc pauses.</span>`);
}
const seg = (id, key) => $(id).onclick = e => { const b = e.target.closest('button'); if (!b) return; save[key] = b.dataset.v; store(); paint(); $(id).querySelector('[aria-pressed=true]').focus(); };
seg('modes', 'mode'); seg('diffs', 'diff'); seg('diffs2', 'diff2'); seg('pads', 'pad'); seg('bosses', 'boss');
$('songs').onclick = e => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.a) openAlbum(+b.dataset.a); else if ('back' in b.dataset) closeAlbum(); else { pick(b.dataset.s); playTease(b.dataset.s); }
};
function openAlbum(i) { album = i; pick(GENRES[i].songs.includes(save.song) ? save.song : GENRES[i].songs[0]); }
function closeAlbum() { stopTease(); const i = album; album = null; paint(); $('songs').querySelector(`[data-a="${i}"]`).focus(); }
function pick(k) { if (tease && tease.key !== k) stopTease(); save.song = k; store(); dress(k); paint(); $('songs').querySelector('[aria-pressed=true]')?.focus(); }
const sp = d => { save.speed = Math.max(.6, Math.min(3, +(save.speed + d).toFixed(1))); store(); paint(); };
$('sp-').onclick = () => sp(-.1); $('sp+').onclick = () => sp(.1); $('of-').onclick = () => setOff(save.offset - 5); $('of+').onclick = () => setOff(save.offset + 5);
for (const k of ['fail', 'fx', 'turbo']) $(k).onclick = () => { save[k] = !save[k]; store(); paint(); };
$('set').onclick = () => { show('setup'); $('sdone').focus(); }; $('sdone').onclick = toMenu;
$('start').onclick = () => begin(false); $('demo').onclick = () => begin(true); $('cal').onclick = calStart; $('cdone').onclick = calStop;
$('pause').onclick = $('pause2').onclick = pause; $('resume').onclick = resume; $('restart').onclick = () => begin(G.demo); $('again').onclick = () => begin(G.demo); $('quit').onclick = $('tomenu').onclick = leave; $('pause3').onclick = pause;

// ---------- input
const lane = c => c in ARROWS ? [G && G.vs ? 1 : 0, ARROWS[c]] : c in PADS[save.pad].keys ? [0, PADS[save.pad].keys[c]] : [];
addEventListener('keydown', e => {
  if (e.metaKey || e.ctrlKey || e.altKey) return;
  const [who, l] = lane(e.code);
  if (mode === 'play' && (l !== undefined || e.code === 'Space' || e.code === 'Enter') && skipIntro()) { e.preventDefault(); return; }
  if (mode === 'play') { if (l !== undefined) { e.preventDefault(); if (!e.repeat) press(who, l, e.timeStamp); } else if (e.code === 'Space') { e.preventDefault(); if (!e.repeat) useAbility(0); } else if (G.vs && (e.code === 'Enter' || e.code === 'NumpadEnter')) { e.preventDefault(); if (!e.repeat) useAbility(1); } else if (e.code === 'Escape' || e.code === 'KeyP') { e.preventDefault(); pause(); } }
  else if (mode === 'cal') { if (l !== undefined) { e.preventDefault(); if (!e.repeat) calTap(e.timeStamp); } else if (e.code === 'Escape') calStop(); }
  else if (mode === 'paused' && e.code === 'Escape') resume();
  else if (mode === 'menu' && !$('heroes').hidden && e.code === 'Escape') heroesDone();
  else if (mode === 'menu' && !$('tour').hidden && e.code === 'Escape') toMenu();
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
cv.addEventListener('pointerdown', e => { if (mode !== 'play' || skipIntro()) return; const i = G.vs && e.clientX > w / 2 ? 1 : 0; layout(G.P[i]); const l = Math.floor((e.clientX - geo.cx) / geo.lw + 2); if (l < 0 || l > 3) return; fingers[e.pointerId] = [i, l]; press(i, l, e.timeStamp); });
for (const k of ['pointerup', 'pointercancel']) addEventListener(k, e => { if (e.pointerId in fingers) { release(...fingers[e.pointerId], e.timeStamp); delete fingers[e.pointerId]; } });
addEventListener('blur', pause); document.addEventListener('visibilitychange', () => { if (document.hidden) { pause(); stopTease(); } });

// ---------- start
bindHeroes(); bindTour();
document.fonts?.load('20px "Dela Gothic One"');
Promise.all(['songs.json', 'duels.json', 'teasers.json'].map(f => fetch(f).then(r => r.json()))).then(async ([s, d, q]) => { DUELS = d; TEASE = q; const rank = GENRES.flatMap(q => q.songs); songs = s.sort((a, b) => rank.indexOf(a.key) - rank.indexOf(b.key)); if (!song()) save.song = s[0].key; if (!DIFF[save.diff]) save.diff = 'easy'; if (!PADS[save.pad]) save.pad = 'wasd'; paint(); $('start').focus(); await art; dress(save.song); });
requestAnimationFrame(frame);

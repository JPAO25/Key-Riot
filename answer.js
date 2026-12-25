'use strict';
// Call and response duels. The boss plays a phrase, you answer it by ear, then you improvise one it has to survive.
// Everything runs over a song's backing track. Phrases come from duels.json, made by tools/duels.py.
let DUELS = {};
const dueling = () => save.mode === 'duel', facing = () => save.mode === 'boss' || dueling();
const HELP = {                                                     // how much you see while the boss plays
  easy: { light: 9, pips: true, say: 'The keys light up as the boss plays' },
  medium: { light: 9, pips: false, say: 'The keys light up as the boss plays' },
  hard: { light: 1, pips: true, say: 'You see the first key and the rhythm, and hear the rest' },
  vhard: { light: 1, pips: false, say: 'You see the first key, and hear the rest' },
  expert: { light: 0, pips: false, say: 'Your ears only' } };
const VOICE = ['pluck', 'keys', 'lead', 'fuzz', 'keys', 'pluck', 'brass', 'brass', 'chip', 'bow'];      // one for each album
const phrase = (x, st, sw) => { const o = []; for (let i = 0; i < x.length; i += 2) { const s = parseInt(x[i], 36); o.push({ s, lane: +x[i + 1], at: (s + (s % 2 ? sw : 0)) * st }); } return o; };

// ---------- the four notes: rendered once per song, so a key press sounds at once
let voices = {};
function tones(key) {
  if (voices.key === key) return voices; const D = DUELS[key], kind = VOICE[GENRES.findIndex(q => q.songs.includes(key))] || 'lead';
  voices = { key, you: D.notes.map(n => voice(kind, n, false)), boss: D.notes.map(n => voice(kind, n, true)), dud: voice('dud', D.notes[0] - 11, true) }; return voices;
}
function voice(kind, midi, dirty) {
  const R = ctx.sampleRate, len = Math.round(R * (kind === 'dud' ? .22 : .85)), d = new Float32Array(len), f = 440 * 2 ** ((midi - 69) / 12), T = 2 * Math.PI;
  const saw = (t, k) => { let y = 0; const top = Math.min(18, Math.floor(7000 / f)); for (let i = 1; i <= top; i++) y += Math.sin(T * f * k * i * t) / i; return y * .6; };
  if (kind === 'pluck' || kind === 'fuzz') {                        // a plucked string, clean or through a hot amp
    const N = R / f, n = Math.floor(N - .5), fr = N - .5 - n, a = new Float32Array(n + 2); let seed = midi * 7919, last = 0;
    for (let i = 0; i < a.length; i++) { seed = seed * 16807 % 2147483647; last = last * .35 + (seed / 1073741823 - 1) * .65; a[i] = last; }
    const y = new Float32Array(len); for (let i = 0; i < len; i++) { if (i < a.length) y[i] = a[i]; else { const p0 = y[i - n], p1 = y[i - n - 1], p2 = i - n - 2 >= 0 ? y[i - n - 2] : 0; y[i] = .997 * .5 * (p0 * (1 - fr) + p1 * fr + p1 * (1 - fr) + p2 * fr); } d[i] = kind === 'fuzz' ? Math.tanh(y[i] * 9) * .7 : y[i] * 1.5 + .35 * Math.sin(T * f * i / R) * Math.exp(-i / R / .3); }
  } else for (let i = 0; i < len; i++) {
    const t = i / R, a = Math.min(1, t / .004);
    d[i] = a * (kind === 'keys' ? Math.sin(T * f * t + 1.6 * Math.exp(-t / .12) * Math.sin(T * f * t)) * Math.exp(-t / .5) + .2 * Math.sin(T * f * 4 * t) * Math.exp(-t / .06)
      : kind === 'lead' ? (saw(t, 1.003) + saw(t, .997)) * .6 * (.6 + .4 * Math.exp(-t / .1))
      : kind === 'brass' ? saw(t, 1 + .003 * Math.sin(T * 5.2 * t) * Math.min(1, t / .3) / 5) * (.55 + .45 * Math.min(1, t / .05)) * Math.exp(-t / .9)
      : kind === 'chip' ? (Math.sin(T * f * t) > .3 ? .55 : -.45) * Math.exp(-t / .45)
      : kind === 'bow' ? saw(t, 1 + .004 * Math.sin(T * 5.5 * t) * Math.min(1, t / .25) / 6) * .8 * Math.min(1, .5 + t / .05)
      : Math.tanh(4 * Math.sin(T * (f * t + 1.5 * Math.exp(-t / .03)))) * Math.exp(-t / .05));
  }
  let e = 0; for (let i = 0; i < len; i++) { if (dirty && kind !== 'dud') d[i] = d[i] * .7 + .3 * Math.tanh(d[i] * 3); d[i] *= Math.min(1, (len - i) / (R * .3)) ** 1.5; if (i < R * .3) e += d[i] * d[i]; }
  const k = .2 / Math.sqrt(e / (R * .3)), buf = ctx.createBuffer(1, len, R), q = buf.getChannelData(0); for (let i = 0; i < len; i++) q[i] = .6 * Math.tanh(d[i] * k / .6); return buf;
}
function sound(buf, at, pan, gain = .85) {                         // each side plays one note at a time: a new note cuts the last one short
  const n = ctx.createBufferSource(), v = ctx.createGain(), s = ctx.createStereoPanner ? ctx.createStereoPanner() : null; n.buffer = buf; v.gain.value = gain; n.connect(v); at = Math.max(ctx.currentTime, at); const side = pan > 0 ? 'boss' : 'you', old = G.duel.ring?.[side]; if (old) old.gain.setTargetAtTime(0, at, .015); (G.duel.ring ||= {})[side] = v;
  if (s) { s.pan.value = pan; v.connect(s).connect(mus); } else v.connect(mus); n.start(at); G.src.push(n); n.onended = () => { const i = G ? G.src.indexOf(n) : -1; if (i >= 0) G.src.splice(i, 1); }; return n;
}
const yours = lane => sound(voices.you[lane], 0, -.25);

// ---------- setting up
// A round is four turns of L bars: call, answer, solo, echo. G.boss carries the health bars and the fighter drawing as usual.
function newDuel() {
  const s = G.s, D = DUELS[s.key], B = BOSS[save.boss], p = G.P[0], bar = 4 * G.beat, st = bar / 16, di = Object.keys(DIFF).indexOf(p.diff), turn = D.L * bar; tones(s.key);
  const rounds = D.r.map((x, i) => { const t0 = D.lead * bar + i * 4 * turn; return { i, t0, call: phrase(x[di], st, D.sw).map(n => ({ ...n, t: t0 + n.at })), solo: [], echo: null, judged: false, flair: 0 }; });
  p.notes = rounds.flatMap(r => r.call.map(n => ({ t: n.t + turn, lane: n.lane, hold: 0, j: -1, hid: true, r }))); p.traps = [];
  const max = rounds.length * [1, 1.12, 1.24, 1.32, 1.4][di] * (.72 + .28 * B.hp);
  G.boss = { ...B, key: save.boss, max, hp: max, W: [], bolts: [], hurt: -99, act: -99, say: null, deadAt: null, finT: null };
  const check = D.notes.map((n, l) => ({ t: bar + l * G.beat, lane: l }));      // before round one: hear your four notes, low to high
  G.duel = { D, rounds, turn, st, bar, check, help: HELP[p.diff], wards: 0, perfect: 0, fumbles: 0, flairs: [], r: rand(s.bpm * 31 + di), said: {} };
}
// Where the song is: which round, whose turn, and how far into it.
function turnAt(t) {
  const Q = G.duel, a = t - Q.rounds[0].t0; if (a < 0) return { k: 'intro', u: t, left: -a };
  const i = Math.floor(a / (4 * Q.turn)); if (i >= Q.rounds.length) return { k: 'over', u: 0, left: 0 };
  const x = a - i * 4 * Q.turn, n = Math.floor(x / Q.turn); return { k: ['call', 'answer', 'solo', 'echo'][n], r: Q.rounds[i], u: x - n * Q.turn, left: (n + 1) * Q.turn - x };
}

// ---------- playing
function duelPress(p, lane, t) {
  const Q = G.duel, T = turnAt(t), W = JUDGE[3].win * winOf(p) * 1.15; if (G.boss.finT !== null) return false;
  let n = null, near = null;
  for (const q of p.notes) { if (q.j >= 0 || Math.abs(q.t - t) > W) continue; if (q.lane === lane && (!n || Math.abs(q.t - t) < Math.abs(n.t - t))) n = q; if (!near || Math.abs(q.t - t) < Math.abs(near.t - t)) near = q; }
  if (n) { yours(lane); const dt = t - n.t, j = JUDGE.findIndex(J => Math.abs(dt) <= J.win * winOf(p) * 1.15); judge(p, n, j < 0 ? 3 : j, dt); return true; }
  if (T.k === 'answer') { yours(lane); if (near) { near.wrong = lane; judge(p, near, 4, 0); } else { p.stray++; stroke(p, lane, true); counts(p); } return true; }
  if (T.k === 'intro' && t > Q.bar) { yours(lane); stroke(p, lane); p.fx.push({ lane, at: G.now, j: 1, seed: Math.random() * 9 }); return true; }
  if (T.k === 'solo') soloNote(p, T.r, lane, t);
  return true;                                                    // not your turn: nothing sounds and nothing is lost
}
function soloNote(p, r, lane, t) {
  const Q = G.duel, u = t - r.t0 - 2 * Q.turn, s = Math.max(0, Math.round(u / Q.st)); if (s > 16 * Q.D.L - 4 || r.echo || r.solo.length >= 24) return;
  yours(lane); stroke(p, lane); p.fx.push({ lane, at: G.now, j: 1, seed: Math.random() * 9 });
  if (r.solo.some(n => n.s === s && n.lane === lane)) return; r.solo.push({ s, lane, at: (s + (s % 2 ? Q.D.sw : 0)) * Q.st, off: Math.abs(u - s * Q.st) }); r.flair = flair(r);
}
// How hard your phrase is to copy, 0 to 1: enough notes, all four keys, changing rhythm, off-beats, and not just the boss's own phrase back.
function flair(r) {
  const Q = G.duel, N = [...r.solo].sort((a, b) => a.s - b.s), n = N.length; if (!n) return 0;
  const want = Math.max(4, r.call.length * 1.25), gaps = new Set(N.slice(1).map((x, i) => x.s - N[i].s)), turns = N.slice(2).filter((x, i) => (x.lane - N[i + 1].lane) * (N[i + 1].lane - N[i].lane) < 0).length;
  const prev = r.i ? Q.rounds[r.i - 1].solo : [], same = o => N.filter(x => o.some(y => y.s === x.s && y.lane === x.lane)).length / n, off = N.reduce((a, x) => a + x.off, 0) / n;
  const neat = Math.max(.35, Math.min(1, 1.25 - off / .06)), much = n > want * 2 ? .3 : 1;
  return Math.min(1, n / 3) * neat * much * (.32 * Math.min(1, n / want) + .18 * (new Set(N.map(x => x.lane)).size - 1) / 3 + .16 * Math.min(1, gaps.size / 3) + .12 * Math.min(1, N.filter(x => x.s % 4).length / n / .4) + .1 * Math.min(1, turns / 2) + .12 * (1 - Math.max(same(r.call), same(prev))));
}
const duelSay = (text, good, long = true) => G.boss.say = { text, good, at: G.now, long };
function duelHit(p, note, J) {                                     // called for every answered note
  const n = note.r.call.length; hurtBoss(J.acc / n * (1 + .06 * (mult(p) - 1)) * (has(p, 'double') ? 1.5 : 1) * p.dmg);
}
function bossStrikes(p, k) {
  const b = G.boss; if (k <= 0) return; if (p.ward > 0) { p.ward--; p.cancels++; duelSay(HEROES[p.hero].name + ' cancels the attack!', true); return; }
  b.act = G.now; p.crowd = Math.max(0, p.crowd - b.hit * 1.6 * (turnAt(G.now).r?.i ? 1 : .55) * p.D.hurt * p.guard * k); counts(p); if (p.crowd <= 0 && !G.demo) finish(true);
}
function duelUpdate(t) {
  const Q = G.duel, b = G.boss, p = G.P[0]; if (b.finT !== null) return; const T = turnAt(t), H = Q.help, ahead = songTime(performance.now()) + (ctx.currentTime - heard(performance.now())) + .16;
  // Anything the boss (or the demo) plays is booked a moment early on the audio clock.
  const book = (n, buf, pan, gain) => { if (!n.sent && n.t < ahead) { n.sent = true; if (n.t > t - .1) sound(buf, G.T0 + n.t, pan, gain); } };
  for (const n of Q.check) { book(n, voices.you[n.lane], 0); if (!n.lit && t >= n.t) { n.lit = true; p.flash[n.lane] = n.t; } }
  for (const r of Q.rounds) {
    if (r.t0 > ahead) break; if (r.t0 + 4 * Q.turn < t - .5) continue;
    r.call.forEach((n, i) => { book(n, voices.boss[n.lane], .3); if (!n.lit && t >= n.t) { n.lit = true; b.pick = n.t; if (i < H.light) p.flash[n.lane] = n.t; } });
    if (G.demo) {
      for (const n of p.notes) if (n.r === r) book(n, voices.you[n.lane], -.25);
      if (!r.plan) r.plan = Q.rounds[(r.i + 1) % Q.rounds.length].call.map(n => ({ ...n, sent: false, lane: 3 - n.lane, t: r.t0 + 2 * Q.turn + n.at }));
      for (const n of r.plan) { if (n.t < ahead && !n.sent) { n.sent = true; sound(voices.you[n.lane], G.T0 + n.t, -.25); } if (!n.lit && t >= n.t) { n.lit = true; p.flash[n.lane] = n.t; stroke(p, n.lane); r.solo.push({ s: n.s, lane: n.lane, at: n.at, off: 0 }); r.flair = flair(r); } }
    }
    if (!r.judged && t > r.t0 + 2 * Q.turn - 2.2 * Q.st) {          // the answer is in
      const N = p.notes.filter(n => n.r === r); if (N.some(n => n.j < 0)) { if (t < r.t0 + 2 * Q.turn) continue; }
      r.judged = true; const miss = N.filter(n => n.j === 4 || n.j < 0).length; r.missed = miss;
      if (!miss) { Q.perfect++; duelSay('Perfect answer!', true, false); hurtBoss(.22 * p.dmg); } else { duelSay(miss + (miss > 1 ? ' notes' : ' note') + ' wrong', false, false); bossStrikes(p, Math.min(1, .25 + miss / N.length)); if (mode !== 'play') return; }
      if (b.finT !== null) return;
    }
    if (!r.echo && t > r.t0 + 3 * Q.turn - 2.6 * Q.st) {            // your solo is closed: decide which notes the boss drops
      const N = [...r.solo].sort((x, y) => x.s - y.s); Q.flairs.push(r.flair = flair(r));
      const chance = Math.min(.92, r.flair * { easy: 1.05, medium: .95, hard: .88, vhard: .82, expert: .78 }[p.diff] / Math.sqrt(BOSS[b.key].hp));
      r.echo = N.map(n => ({ ...n, t: r.t0 + 3 * Q.turn + n.at, bad: Q.r() < chance }));
    }
    if (r.echo) {
      const N = r.echo;
      for (const n of N) { book(n, n.bad ? voices.dud : voices.boss[n.lane], .3, n.bad ? 1 : .85);
        if (!n.lit && t >= n.t) { n.lit = true; b.pick = n.t; if (n.bad) { Q.fumbles++; r.drops = (r.drops || 0) + 1; p.score += 60 * mult(p); hurtBoss(1.05 * r.flair / Math.max(4, N.length) * p.dmg * (has(p, 'double') ? 1.5 : 1)); if (b.finT !== null) return; } else p.flash[n.lane] = n.t; } }
      if (!r.done && t > r.t0 + 4 * Q.turn - 3 * Q.st) {
        r.done = true; const bad = r.drops || 0;
        if (!N.length) { duelSay('You played nothing. Free hit!', false, false); bossStrikes(p, .6); if (mode !== 'play') return; }
        else if (!bad) duelSay(b.name + ' matched every note', false, false); else duelSay(`${b.name} dropped ${bad} of ${N.length}`, true, false);
      }
    }
  }
  if (T.k === 'over' && !Q.over) {                                // nobody fell: whoever has more left wins
    Q.over = true; if (G.demo || p.crowd / 100 >= b.hp / b.max) { b.hp = 0; finale(); duelSay('The crowd picks you! Finish the phrase', true); } else { duelSay('The crowd picks ' + b.name, false); Q.lost = t; }
  }
  if (Q.lost !== undefined && t > Q.lost + 2.4) finish(true);
}
// The boss is beaten: the song's own notes come back for the last phrase.
function duelEnding(T) {
  const p = G.P[0], from = G.now + Math.max(1.1, p.ah); p.notes = p.notes.filter(n => n.j >= 0);
  for (const [t, l, hold] of G.s.charts[p.diff]) if (t > from && t < T + .02) p.notes.push({ t, lane: l, hold, j: -1 });
}
function duelRewind(p0) {                                          // after a pause: whatever is still to come sounds again
  const Q = G.duel; for (const n of [...Q.check, ...Q.rounds.flatMap(r => [...r.call, ...(r.echo || []), ...(r.plan || [])]), ...G.P[0].notes]) if (n.t >= p0) n.sent = false;
}

// ---------- drawing
const TURN = { intro: ['Your four notes', '#fff6ea'], call: ['Listen', null], answer: ['Your answer', '#7dff6a'], solo: ['Your solo', '#ffd43a'], echo: ['Can it keep up?', null], over: ['', '#fff'] };
function drawTurn(t, p01) {
  const Q = G.duel, b = G.boss, p = G.P[0]; if (b.finT !== null || t < -.3) return; const T = turnAt(t), [name, c] = TURN[T.k]; if (!name) return;
  const col = c || b.glow, y = Y(.665), W_ = geo.hw * 2 * .665 * .9, x0 = geo.cx - W_ / 2, px = Math.min(h * .044, geo.hw * .17), steps = 16 * Q.D.L, R = Math.max(5, geo.hw * .034), at = s => x0 + W_ * (s + .5) / (steps - 1.5);
  g.save(); g.textAlign = 'center';
  let title = name; if (T.k === 'intro') title = t < Q.bar - .2 ? 'Get ready' : t < 2 * Q.bar ? 'Your four notes' : T.left > 2.2 * G.beat ? 'Try them out' : b.name + ' starts';
  shout(title, geo.cx, y - px * 1.05, px, title === name && c === null ? '#fff6ea' : c || '#fff6ea');
  if (T.k !== 'intro') {
    g.fillStyle = '#0a0610cc'; g.strokeStyle = col; g.lineWidth = 2.5; g.beginPath(); g.roundRect(x0 - R * 1.5, y - R * 2.1, W_ + R * 3, R * 4.2, R * 1.6); g.fill(); g.stroke();
    g.fillStyle = '#ffffff'; for (let s = 0; s < steps; s += 4) { g.globalAlpha = s % 16 ? .22 : .5; g.fillRect(at(s) - 1, y - R * 1.3, 2, R * 2.6); } g.globalAlpha = 1;
    const dot = (s, fill, r_ = 1, ring) => { g.beginPath(); g.arc(at(s), y, R * r_, 0, 7); g.fillStyle = fill; g.fill(); if (ring) { g.strokeStyle = ring; g.lineWidth = 2.5; g.stroke(); } };
    const cross = s => { g.strokeStyle = '#ff5a4d'; g.lineWidth = R * .5; g.lineCap = 'round'; const x = at(s), q = R * .72; g.beginPath(); g.moveTo(x - q, y - q); g.lineTo(x + q, y + q); g.moveTo(x + q, y - q); g.lineTo(x - q, y + q); g.stroke(); };
    const r = T.r, show = Q.help.pips || p.reveal === r;
    if (T.k === 'call') r.call.forEach((n, i) => { if (t >= n.t && show) dot(n.s, i < Q.help.light ? LANE[n.lane] : '#fff6ea', t - n.t < .12 ? 1.5 : 1); });
    if (T.k === 'answer') { const N = p.notes.filter(n => n.r === r); N.forEach((n, i) => { const s = r.call[i].s; if (n.j === 4) cross(s); else if (n.j >= 0) dot(s, LANE[n.lane], t - n.t < .12 ? 1.5 : 1.1, '#ffffff'); else if (show) dot(s, '#fff6ea66', .8); }); }
    if (T.k === 'solo') { r.solo.forEach(n => dot(n.s, LANE[n.lane], 1.1, '#ffffff')); }
    if (T.k === 'echo') r.echo?.forEach(n => { if (!n.lit) dot(n.s, LANE[n.lane] + '66', .8); else if (n.bad) cross(n.s); else dot(n.s, LANE[n.lane], 1.1); });
    const ph = x0 + W_ * Math.min(1, (T.u / Q.st + .5) / (steps - 1.5)); g.fillStyle = col === b.glow ? '#fff6ea' : col; g.fillRect(ph - 1.5, y - R * 2.1, 3, R * 4.2);
    if (T.k === 'solo') {                                         // how hard this will be to copy
      const w2 = W_ * .8, yy = y + R * 3.4, hh = Math.max(7, R * .9); g.fillStyle = '#0a0610cc'; g.fillRect(geo.cx - w2 / 2, yy, w2, hh); g.fillStyle = '#ffd43a'; g.fillRect(geo.cx - w2 / 2, yy, w2 * r.flair, hh);
      g.font = `700 ${Math.max(14, px * .5)}px Barlow,sans-serif`; g.fillStyle = '#fff6ea'; g.fillText(r.solo.length ? 'How hard it is to copy' : 'Play anything. Mix the keys and the rhythm', geo.cx, yy + hh + Math.max(16, px * .62));
    }
  }
  if ((T.k === 'call' || T.k === 'answer') && T.left < 2 * G.beat) {     // get ready for your turn
    const n = Math.ceil(T.left / G.beat), f = 1 - T.left / G.beat % 1; shout((T.k === 'call' ? 'You in ' : 'Solo in ') + n, geo.cx, y + R * 5.4, px * .82, '#ffd43a', calm ? 1 : 1 - f * .5);
  }
  g.restore();
}
const nextAnswer = () => { const T = turnAt(G.now), Q = G.duel; return T.r ? (T.k === 'call' || T.k === 'answer' ? T.r : Q.rounds[T.r.i + 1] || T.r) : Q.rounds[0]; };
function bossPick(t, b) { const d = t - (b.pick ?? -9); if (d < 0 || d > .5) return 2; if (b.last !== b.pick) { b.last = b.pick; b.dir = !b.dir; } const k = Math.min(1, d / .09); return d < .28 ? Math.round(2 + (b.dir ? 2 : -2) * k) : 2; }   // one stroke for each note it plays
const duelText = () => { const T = turnAt(G.now); return T.r ? `Round ${T.r.i + 1} of ${G.duel.rounds.length}` : 'Call and response'; };
const duelStats = () => { const Q = G.duel, f = Q.flairs.length ? Q.flairs.reduce((a, x) => a + x, 0) / Q.flairs.length : 0; return [['Perfect answers', `${Q.perfect} of ${Q.rounds.filter(r => r.judged).length}`], ['Notes the boss dropped', Q.fumbles], ['Solo difficulty', Math.round(f * 100) + '%']]; };

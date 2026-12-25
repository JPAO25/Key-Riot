'use strict';
// Heroes: who you play as, what they wear, what they have earned, and the ability that cancels boss attacks.
const HEROES = {
  nova: { name: 'Nova', role: 'Synth player', c: '#1fb6ff', foe: 'static', skill: 'Force Field', does: 'cancels an attack, clears every bad effect and forgives your next misses' },
  riff: { name: 'Riff', role: 'Lead guitarist', c: '#ff5a3c', foe: 'woof', skill: 'Power Chord', does: 'cancels an attack and blasts a big chunk off the boss. Outside boss fights it scores bonus points' },
  koa: { name: 'Koa', role: 'Reggae frontman', c: '#12c4ae', foe: 'kraken', skill: 'High Tide', does: 'cancels an attack, refills your energy and widens your timing' },
  dazzle: { name: 'Dazzle', role: 'Disco headliner', c: '#ffb81c', foe: 'disco', skill: 'Spotlight', does: 'cancels an attack, then doubles your points and raises your damage' },
  scratch: { name: 'Scratch', role: 'DJ and producer', c: '#ffcf2a', foe: 'tick', skill: 'Rewind', does: 'cancels an attack and the next one too, and brings back the streak you last lost' } };
const SLOTS = { head: 'Head', face: 'Face', inst: 'Instrument', back: 'Back' };
const HARD = ['hard', 'vhard', 'expert'], VERY = ['vhard', 'expert'];
// How many different songs of an album (or of all, with null) are finished at these difficulties and this accuracy.
const count = (i, a, d, acc = 0) => new Set(a.filter(x => (i === null || GENRES[i].songs.includes(x.song)) && (!d || d.includes(x.diff)) && x.acc >= acc).map(x => x.song)).size;
const alb = (i, n) => a => count(i, a) >= n, foes = (a, d) => new Set(a.filter(x => x.boss && d.includes(x.diff)).map(x => x.boss));
const beat = b => a => a.some(x => x.boss === b), on = (...d) => a => a.some(x => d.includes(x.diff));
const ALL = GENRES.reduce((n, x) => n + x.songs.length, 0), STARGOAL = Math.round(maxStars * .08) * 10;      // these goals grow with the song list
const FESTSONGS = TOUR.flatMap(s => [...s.fest.gigs, s.fest.song]);
// How many World Tour face-offs, on every tour or on one of them, have earned at least this many stars.
const bossTour = (n, id) => LEGS.reduce((a, L, l) => a + (id === undefined || L.id === id ? TOUR.filter((_, i) => starsOf(i, ONE, l) >= n).length : 0), 0);
const GEAR = {
  g_cap: { slot: 'head', name: 'Black cap', how: 'Finish any song', ok: a => a.length > 0, perk: { xp: .05 } },
  g_phones: { slot: 'head', name: 'Headphones', how: 'Finish 5 different songs', ok: a => new Set(a.map(x => x.song)).size >= 5, perk: { charge: .06 } },
  g_straw: { slot: 'head', name: 'Panama hat', how: 'Finish a Hawaiian reggae song on Hard or higher', ok: a => a.some(x => GENRES[0].songs.includes(x.song) && !['easy', 'medium'].includes(x.diff)), perk: { guard: .06 } },
  g_horn: { slot: 'head', name: 'Horned helmet', how: 'Beat The Woofer', ok: beat('woof'), perk: { dmg: .06 } },
  g_disco: { slot: 'head', name: 'Mirror helmet', how: 'Beat Mirror King', ok: beat('disco'), perk: { charge: .1 } },
  g_antenna: { slot: 'head', name: 'Broadcast headset', how: 'Beat Lord Static', ok: beat('static'), perk: { charge: .12 } },
  g_crown: { slot: 'head', name: 'Crown', how: 'Earn an S grade', ok: a => a.some(x => x.grade === 'S'), perk: { xp: .15 } },
  f_star: { slot: 'face', name: 'Gold aviators', how: 'Finish a song on Medium', ok: on('medium', 'hard', 'vhard', 'expert'), perk: { xp: .05 } },
  f_visor: { slot: 'face', name: 'Cyber visor', how: 'Finish a song on Hard', ok: on('hard', 'vhard', 'expert'), perk: { charge: .06 } },
  f_pixel: { slot: 'face', name: 'Black frames', how: 'Finish a song with Effects on', ok: a => a.some(x => x.fx), perk: { guard: .06 } },
  i_start: { slot: 'inst', name: 'Electric guitar', how: '', ok: () => true, perk: {} },
  i_uke: { slot: 'inst', name: 'Ukulele', how: 'Finish 4 Hawaiian reggae songs', ok: alb(0, 4), perk: { guard: .1 } },
  i_mic: { slot: 'inst', name: 'Golden mic', how: 'Finish 3 Pop and funk songs', ok: alb(1, 3), perk: { xp: .1 } },
  i_keytar: { slot: 'inst', name: 'Keytar', how: 'Finish 3 Electronic songs', ok: alb(2, 3), perk: { charge: .1 } },
  i_flame: { slot: 'inst', name: 'Flame V', how: 'Finish 3 Rock and metal songs', ok: alb(3, 3), perk: { dmg: .1 } },
  i_boom: { slot: 'inst', name: 'Boombox', how: 'Finish 3 Hip-hop songs', ok: alb(4, 3), perk: { dmg: .05, charge: .05 } },
  b_cape: { slot: 'back', name: 'Velvet cloak', how: 'Finish a 2-player match', ok: () => (save.duels || 0) > 0, perk: { xp: .1 } },
  b_speakers: { slot: 'back', name: 'Speaker pack', how: 'Finish a song on Very Hard', ok: on('vhard', 'expert'), perk: { dmg: .08 } },
  b_wings: { slot: 'back', name: 'Neon wings', how: 'Finish a song on Expert', ok: on('expert'), perk: { charge: .15 } },
  b_kraken: { slot: 'back', name: 'Octopus arms', how: 'Beat DJ Kraken', ok: beat('kraken'), perk: { guard: .1 } },
  b_gears: { slot: 'back', name: 'Clockwork', how: 'Beat Tick Tyrant', ok: beat('tick'), perk: { charge: .08 } },
  // The hard ones. need gives how far along you are.
  g_plume: { slot: 'head', name: 'Carnival plumes', how: 'Beat Madame Midnight on Hard or higher', ok: a => foes(a, HARD).has('midnight'), perk: { xp: .12, charge: .05 } },
  g_sombrero: { slot: 'head', name: 'Gold-stitched sombrero', how: 'Beat Don Calavera on Hard or higher with 85% accuracy', ok: a => a.some(x => x.boss === 'calavera' && HARD.includes(x.diff) && x.acc >= 85), perk: { guard: .12 } },
  g_kabuto: { slot: 'head', name: 'Neon kabuto', how: 'Beat Neon Ronin on Very Hard or higher', ok: a => foes(a, VERY).has('ronin'), perk: { dmg: .12, guard: .05 } },
  g_halo: { slot: 'head', name: 'Star halo', how: 'Earn an S grade on 20 songs, on Hard or higher', need: a => [new Set(a.filter(x => x.grade === 'S' && HARD.includes(x.diff)).map(x => x.song)).size, 20], perk: { xp: .25, charge: .08 } },
  f_bandana: { slot: 'face', name: 'Outlaw bandana', how: 'Beat Dusty Graves on Hard or higher', ok: a => foes(a, HARD).has('dusty'), perk: { dmg: .08 } },
  f_mardi: { slot: 'face', name: 'Mardi Gras mask', how: 'Score 90% on every Jazz and blues song, on Hard or higher', need: a => [count(6, a, HARD, 90), GENRES[6].songs.length], perk: { charge: .12 } },
  f_half: { slot: 'face', name: 'Phantom mask', how: 'Beat The Maestro on Very Hard or higher', ok: a => foes(a, VERY).has('maestro'), perk: { dmg: .10, charge: .08 } },
  i_coffin: { slot: 'inst', name: 'Coffin guitar', how: 'Finish every Country song on Very Hard or higher', need: a => [count(5, a, VERY), GENRES[5].songs.length], perk: { dmg: .14 } },
  i_violin: { slot: 'inst', name: 'Violin guitar', how: 'Score 85% on every Orchestral song, on Very Hard or higher', need: a => [count(9, a, VERY, 85), GENRES[9].songs.length], perk: { charge: .16 } },
  i_katana: { slot: 'inst', name: 'Neon blade', how: 'Finish every Arcade and J-pop song on Expert', need: a => [count(8, a, ['expert']), GENRES[8].songs.length], perk: { dmg: .18 } },
  i_gold: { slot: 'inst', name: 'Solid gold guitar', how: `Finish all ${ALL} songs on Hard or higher`, need: a => [count(null, a, HARD), ALL], perk: { dmg: .12, charge: .12, xp: .12 } },
  b_marigold: { slot: 'back', name: 'Marigold altar', how: 'Score 90% on every Latin song, on Very Hard or higher', need: a => [count(7, a, VERY, 90), GENRES[7].songs.length], perk: { guard: .15 } },
  b_flags: { slot: 'back', name: 'War banners', how: 'Beat all 10 bosses on Hard or higher', need: a => [foes(a, HARD).size, 10], perk: { dmg: .15 } },
  b_phoenix: { slot: 'back', name: 'Phoenix wings', how: `Earn ${STARGOAL} stars on the World Tour`, need: () => [allStars(), STARGOAL], perk: { charge: .15, xp: .15, guard: .05 } },
  // Festival season. Harder still.
  g_tophat: { slot: 'head', name: 'Ringmaster’s top hat', how: 'Earn 3 stars in 10 World Tour face-offs', need: () => [bossTour(3), 10], perk: { dmg: .10, xp: .10 } },
  g_laurel: { slot: 'head', name: 'Golden laurels', how: 'Finish the Festival Tour', need: () => [bossTour(1, FESTIVAL), TOUR.length], perk: { charge: .10, dmg: .08, xp: .08 } },
  g_crystal: { slot: 'head', name: 'Ice crystal crown', how: 'Earn an S grade on 15 songs on Expert', need: a => [new Set(a.filter(x => x.grade === 'S' && x.diff === 'expert').map(x => x.song)).size, 15], perk: { charge: .16, guard: .10 } },
  f_goggles: { slot: 'face', name: 'Airship goggles', how: 'Beat Tick Tyrant on Very Hard or higher with 85% accuracy', ok: a => a.some(x => x.boss === 'tick' && VERY.includes(x.diff) && x.acc >= 85), perk: { charge: .08, guard: .06 } },
  f_oni: { slot: 'face', name: 'Oni mask', how: 'Win a duel against all 10 bosses on Hard or higher', need: a => [foes(a.filter(x => x.call), HARD).size, 10], perk: { dmg: .14 } },
  i_painted: { slot: 'inst', name: 'Marigold guitar', how: 'Score 90% on every Hawaiian reggae song, on Hard or higher', need: a => [count(0, a, HARD, 90), GENRES[0].songs.length], perk: { guard: .12, xp: .08 } },
  i_clock: { slot: 'inst', name: 'Clockwork guitar', how: 'Beat all 10 bosses on Very Hard or higher', need: a => [foes(a, VERY).size, 10], perk: { charge: .14, guard: .06 } },
  i_lava: { slot: 'inst', name: 'Lava guitar', how: 'Score 90% on every Rock and metal song, on Very Hard or higher', need: a => [count(3, a, VERY, 90), GENRES[3].songs.length], perk: { dmg: .22 } },
  b_vinyl: { slot: 'back', name: 'Record collection', how: 'Win a duel on 25 different songs, on Hard or higher', need: a => [new Set(a.filter(x => x.call && HARD.includes(x.diff)).map(x => x.song)).size, 25], perk: { xp: .20, charge: .06 } },
  b_moon: { slot: 'back', name: 'Paper moon', how: 'Finish all 30 festival songs on Very Hard or higher', need: a => [new Set(a.filter(x => VERY.includes(x.diff) && FESTSONGS.includes(x.song)).map(x => x.song)).size, FESTSONGS.length], perk: { guard: .12, dmg: .12 } } };
for (const x of Object.values(GEAR)) if (x.need) x.ok = a => { const [n, of] = x.need(a); return n >= of; };
const PERK = { charge: 'ability charge', dmg: 'boss damage', guard: 'less energy lost', xp: 'XP' };
const BADGES = {
  ear: { name: 'Golden ear', mark: '♪', how: 'Win a duel on Very Hard or Expert', ok: r => r.duel && !r.failed && VERY.includes(r.p.diff) },
  gig: { name: 'First gig', mark: '1', how: 'Finish a song', ok: r => !r.failed }, sharp: { name: 'Sharp', mark: '90', how: 'Reach 90% accuracy', ok: r => !r.failed && r.acc >= 90 },
  clean: { name: 'Clean sheet', mark: '0', how: 'Finish without a miss', ok: r => !r.failed && r.p.n[4] === 0 }, run: { name: 'On fire', mark: '100', how: 'Hit a streak of 100', ok: r => r.p.max >= 100 },
  hard: { name: 'Hard headliner', mark: 'H', how: 'Finish on Hard', ok: r => !r.failed && r.p.diff === 'hard' }, vhard: { name: 'Very Hard headliner', mark: 'VH', how: 'Finish on Very Hard', ok: r => !r.failed && r.p.diff === 'vhard' },
  expert: { name: 'Expert headliner', mark: 'EX', how: 'Finish on Expert', ok: r => !r.failed && r.p.diff === 'expert' }, duel: { name: 'Duel winner', mark: 'VS', how: 'Win a 2-player match', ok: r => r.won },
  cancel: { name: 'Not today', mark: '!', how: 'Cancel a boss attack with an ability', ok: r => r.p.cancels > 0 },
  foe: { name: 'Rival beaten', mark: '★', how: 'Beat this hero’s rival boss', ok: r => r.boss && !r.failed && HEROES[r.p.hero].foe === r.boss },
  tour: { name: 'World Tour', mark: '10', how: 'Beat The Maestro on the World Tour', ok: r => r.boss === 'maestro' && !r.failed && !!run },
  arena: { name: 'Arena headliner', mark: 'II', how: 'Finish the Arena Tour', ok: r => r.boss === 'maestro' && !r.failed && !!run && LEGS[run.leg].id === ARENA }, festival: { name: 'Festival headliner', mark: '♫', how: 'Finish the Festival Tour', ok: r => r.boss === 'maestro' && !r.failed && !!run && LEGS[run.leg].id === FESTIVAL },
  stadium: { name: 'Stadium legend', mark: 'III', how: 'Finish the Stadium Tour', ok: r => r.boss === 'maestro' && !r.failed && !!run && LEGS[run.leg].id === STADIUM },
  ...Object.fromEntries(Object.keys(BOSS).map(b => ['b_' + b, { name: b, img: b + '_a', how: 'boss', boss: b, ok: r => r.boss === b && !r.failed }])) };
const XP_DIFF = { easy: 1, medium: 1.3, hard: 1.6, vhard: 2, expert: 2.5 };

// ---------- saved state
if ((save.v || 0) < 4) {                                         // the reggae songs were rebuilt: old scores still count for gear, not as bests
  save.past = {}; for (const k in save.best) if (/^(salt|trade|lava)-/.test(k)) { save.past[k] = save.best[k]; delete save.best[k]; }
  save.v = 4;
}
if (!known(HEROES, save.hero)) save.hero = 'nova'; if (!known(HEROES, save.hero2)) save.hero2 = 'riff';
save.owned = [...new Set(['i_start', ...(Array.isArray(save.owned) ? save.owned : [])])].filter(k => known(GEAR, k)); save.past = save.past || {};
{ const was = bag(save.heroes); save.heroes = {};                   // keep only heroes, gear and badges that exist, each in its own slot
  for (const k in HEROES) { const q = bag(was[k]), wear = Object.entries(bag(q.gear)).filter(([s, id]) => known(GEAR, id) && GEAR[id].slot === s);
    save.heroes[k] = { xp: num(q.xp, 0, 1e9, 0), gear: { inst: 'i_start', ...Object.fromEntries(wear) }, badges: Object.fromEntries(Object.keys(bag(q.badges)).filter(b => known(BADGES, b)).map(b => [b, 1])) }; } }
const wins = () => Object.entries({ ...save.past, ...save.best }).map(([k, v]) => { const [song, diff, a, b] = k.split('-'); return { song, diff, boss: BOSS[a] ? a : null, fx: a === 'fx' || b === 'fx', call: b === 'call', ...v }; });
function newGear() { const a = wins(), got = Object.keys(GEAR).filter(k => !save.owned.includes(k) && GEAR[k].ok(a)); save.owned.push(...got); return got; }
const level = xp => { let n = 1; while (n < 10 && xp >= 60 * n * (n + 1)) n++; return n; };
const power = n => n >= 10 ? 1.5 : n >= 5 ? 1.25 : 1;
const perks = k => { const o = { charge: 0, dmg: 0, guard: 0, xp: 0 }; for (const g_ of Object.values(save.heroes[k].gear)) if (GEAR[g_]) for (const q in GEAR[g_].perk) o[q] += GEAR[g_].perk[q]; return o; };
const perkText = q => Object.entries(q).map(([k, v]) => k === 'guard' ? `${Math.round(v * 100)}% ${PERK[k]}` : `+${Math.round(v * 100)}% ${PERK[k]}`).join(', ');

// ---------- pictures: each hero has every item rendered on their own body, so layers line up exactly
const layer = {}, comp = {};
const load = k => layer[k] || (layer[k] = new Promise(ok => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = `img/h_${k}.webp`; }));
const stackOf = k => { const q = save.heroes[k].gear; return [q.back, q.head || 'bare', q.face, q.inst].filter(Boolean).map(x => k + '_' + x); };
async function dressHero(k) {
  const ids = stackOf(k), id = ids.join(); if (comp[k] && comp[k].id === id) return comp[k].c;
  const inst_ = save.heroes[k].gear.inst || 'i_start', rects = (NEWER.includes(inst_) ? PLAY2 : PLAY)[k], [ims, hands] = await Promise.all([Promise.all(ids.map(load)), load(k + '_play_' + inst_)]);
  const make = () => { const c = document.createElement('canvas'); c.width = c.height = 700; return c; }, c = make(), back = save.heroes[k].gear.back ? ims[0] : null, front = make(), f = front.getContext('2d'), q = c.getContext('2d');
  ims.forEach(i => i && q.drawImage(i, 0, 0)); ims.slice(back ? 1 : 0).forEach(i => i && f.drawImage(i, 0, 0));
  if (hands) for (const [x0, y0, x1, y1] of rects) f.clearRect(x0, y0, x1 - x0, y1 - y0);       // the arms are drawn fresh for every pose
  if (stackOf(k).join() === id) comp[k] = { id, c, back, front, hands, rects, live: make(), pose: '' }; return c;
}
// One picture of the hero in a given pose: strum 0-4 for the picking arm, fret 0-3 for the hand on the neck.
function posed(k, strum, fret) {
  const q = comp[k]; if (!q.hands) return q.c; const id = strum + ':' + fret; if (q.pose === id) return q.live; q.pose = id;
  const v = q.live.getContext('2d'), [R, L] = q.rects, rw = R[2] - R[0], rh = R[3] - R[1], lw = L[2] - L[0], lh = L[3] - L[1];
  v.clearRect(0, 0, 700, 700); if (q.back) v.drawImage(q.back, 0, 0); v.drawImage(q.front, 0, 0);
  v.drawImage(q.hands, strum * rw, 0, rw, rh, R[0], R[1], rw, rh); v.drawImage(q.hands, fret * lw, rh, lw, lh, L[0], L[1], lw, lh); return q.live;
}
const PLAY = { nova: [[248, 284, 372, 391], [414, 290, 505, 377]], riff: [[245, 231, 376, 369], [422, 243, 522, 323]], koa: [[241, 240, 384, 375], [418, 255, 519, 332]], dazzle: [[248, 259, 370, 369], [418, 263, 515, 350]], scratch: [[224, 215, 396, 376], [419, 229, 537, 331]] };                                            // where the moving arms sit in each hero's picture
const NEWER = ['i_coffin', 'i_katana', 'i_violin', 'i_gold', 'i_painted', 'i_clock', 'i_lava'];            // these have their own crop, below
const PLAY2 = { nova: [[248, 284, 367, 391], [414, 289, 505, 377]], riff: [[245, 230, 376, 361], [441, 246, 522, 323]], koa: [[241, 240, 376, 368], [418, 255, 519, 332]], dazzle: [[248, 259, 370, 369], [417, 263, 515, 351]], scratch: [[224, 215, 396, 376], [419, 229, 537, 331]] };
// Every note is one stroke, down then up. A miss is a short, cut-off stroke.
function stroke(p, lane, miss) { p.dir = -(p.dir || 1); p.str = { at: G.now, dir: p.dir, from: p.arm === undefined ? 2 : p.arm, miss }; if (!miss) p.fret = lane; }
function armPose(p, t) {
  const s = p.str; let a = 2;
  if (s && t >= s.at) {
    const d = t - s.at, ease = x => 1 - (1 - Math.min(1, x)) ** 2;
    if (s.miss) a = d < .05 ? 2 + s.dir * ease(d / .05) : d < .16 ? 2 + s.dir * (1 - ease((d - .05) / .11)) : 2;
    else { const end = s.dir > 0 ? 4 : 0; a = d < .085 ? s.from + (end - s.from) * ease(d / .085) : d < .32 ? end : end + (2 - end) * ease((d - .32) / .35); }
  }
  p.arm = a; return Math.max(0, Math.min(4, Math.round(a)));
}
const HEAD = { nova: [354, 196], riff: [356, 135], koa: [356, 148], dazzle: [353, 159], scratch: [355, 123] };                                            // where each face sits in its picture
function face(cv_, k) { dressHero(k).then(c => { const q = cv_.getContext('2d'); q.clearRect(0, 0, cv_.width, cv_.height); const [x, y] = HEAD[k], R = 92; q.drawImage(c, x - R, y - R * 1.02, R * 2, R * 2, 0, 0, cv_.width, cv_.height); }); }

// ---------- in the game
function equip(p, k, bossKey, count) {
  const H = save.heroes[k], n = level(H.xp), q = perks(k);
  Object.assign(p, { hero: k, lvl: n, charge: 0, cancels: 0, ward: 0, lost: 0, cast: -9, gain: 100 / (count * .24) * (1 + .05 * (n - 1) + q.charge) * (HEROES[k].foe === bossKey ? 1.5 : 1), dmg: 1 + q.dmg, guard: Math.max(.4, 1 - .03 * (n - 1) - q.guard) }); dressHero(k);
}
function cancelAttack(a, p, word) { a.done = a.skip = true; p.cancels++; G.boss.hurt = G.now; G.boss.say = { text: word, good: true, at: G.now, long: true }; }
function useAbility(i) {
  const p = G && G.P[i]; if (mode !== 'play' || !p || p.charge < 100 || G.now < 0) return;
  const H = HEROES[p.hero], w_ = power(p.lvl), b = G.boss && G.boss.finT === null ? G.boss : null; p.charge = 0; p.cast = G.now;
  for (const k of BAD) p.eff[k] = 0;
  if (b) { const a = b.W.find(x => !x.done); if (a && a.told) cancelAttack(a, p, `${H.skill}! Attack cancelled`); else { p.ward++; if (G.duel) p.reveal = nextAnswer(); b.say = { text: G.duel ? `${H.skill}! Your answer is shown on the highway` : `${H.skill}! The next attack will be cancelled`, good: true, at: G.now, long: true }; } }
  else p.ward = 1;
  if (p.hero === 'nova') { give(p, 'shield'); p.shield = Math.round(3 * w_); }
  if (p.hero === 'riff') { if (b) hurtBoss(b.max * .12 * w_); else p.score += 1500 * w_; }
  if (p.hero === 'koa') { p.crowd = Math.min(100, p.crowd + 35 * w_); give(p, 'steady'); }
  if (p.hero === 'dazzle') { give(p, 'double'); p.eff.double = G.now + 8 * w_; }
  if (p.hero === 'scratch') { p.ward++; p.streak = Math.max(p.streak, p.lost); p.max = Math.max(p.max, p.streak); if (G.vs) give(G.P[1 - i], BAD[Math.floor(Math.random() * BAD.length)], 'Scratch'); }
  p.note = b ? null : { text: H.skill + '!', good: true, at: G.now }; zap(); counts(p); abilityHud(p);
}
function zap() {
  const t = ctx.currentTime; [523, 659, 784, 1047].forEach((f, i) => { const o = ctx.createOscillator(), q = ctx.createGain(); o.type = 'triangle'; o.frequency.value = f; const a = t + i * .045; q.gain.setValueAtTime(.0001, a); q.gain.exponentialRampToValueAtTime(.12, a + .005); q.gain.exponentialRampToValueAtTime(.0001, a + .3); o.connect(q).connect(out); o.start(a); o.stop(a + .32); });
}
function abilityHud(p) {
  for (const b of document.querySelectorAll(`[data-ab="${p.i}"]`)) { const full = p.charge >= 100; b.classList.toggle('full', full); b.firstElementChild.style.width = p.charge + '%'; b.lastElementChild.textContent = `${HEROES[p.hero].skill}${full ? (touch ? ': tap' : G.vs && p.i ? ': Enter' : ': Space') : ''}`; }
}
function heroSpot(p) {                                           // where a hero stands: picture size, centre x and feet y
  layout(p); const vs = G.vs, gap = geo.cx - geo.ext * 1.12;
  if (G.boss) { const f = duelSpot(); return { size: f.size, x: f.lx, y: f.feet }; }
  const slim = !vs && gap < 110, size = vs ? Math.min(h * .5, w * .27) : slim ? Math.min(w * .5, h * .46) : Math.min(h * .7, gap * 2.1);
  return { size, x: vs ? w / 2 + (p.i ? 1 : -1) * size * .17 : slim ? size * .24 : gap * .46, y: (vs ? h * .7 : slim ? h * .72 : G.venue ? h * .945 : h * .985) };
}
function drawHero(p, t) {
  const q = comp[p.hero]; if (!q) return; const { size, x, y } = heroSpot(p), lit = t - p.cast < .7;
  g.save(); g.translate(x, y - size * .44);                        // the hero stands still: only the arms move
  if (p.charge >= 100 || lit) { const R = size * .5, a = g.createRadialGradient(0, 0, 0, 0, 0, R); a.addColorStop(0, HEROES[p.hero].c); a.addColorStop(1, HEROES[p.hero].c + '00'); g.globalAlpha = lit ? .95 : calm ? .5 : .4 + .2 * Math.sin(t * 6); g.fillStyle = a; g.fillRect(-R, -R, 2 * R, 2 * R); g.globalAlpha = 1; }
  if (p.i) g.scale(-1, 1); g.drawImage(posed(p.hero, armPose(p, t), p.fret === undefined ? 1 : p.fret), -size / 2, -size / 2, size, size); g.restore();
}
// Pay out XP, badges and gear after a song. Returns the HTML for the results screen.
function reward(list) {
  if (G.demo) return '';
  const gear = newGear();
  const out_ = list.map(r => {
    const k = r.p.hero, H = save.heroes[k], was = level(H.xp), xp = r.failed ? 20 : Math.round(r.acc * XP_DIFF[r.p.diff] * (r.boss ? 1.5 : 1) * (1 + perks(k).xp)); H.xp += xp;
    const now = level(H.xp), got = Object.keys(BADGES).filter(b => !H.badges[b] && BADGES[b].ok(r)); got.forEach(b => H.badges[b] = 1);
    return `<div class="pay"><canvas width="160" height="160" data-face="${k}"></canvas><div><b>${HEROES[k].name}: +${xp} XP</b><span>${now > was ? `Level up! Now level ${now}${now === 5 || now === 10 ? `, and ${HEROES[k].skill} is stronger` : ''}` : `Level ${now}`}</span>${got.length ? `<span>New badge${got.length > 1 ? 's' : ''}: ${got.map(b => badgeName(b)).join(', ')}</span>` : ''}</div></div>`;
  }).join('');
  store();
  return out_ + (gear.length ? `<div class="pay new">${gear.map(k => `<figure><img src="${ICON['t_' + k]}" alt=""><figcaption>${GEAR[k].name}</figcaption></figure>`).join('')}<div><b>New gear unlocked</b><button id="wear">Try it on</button></div></div>` : '');
}
function showReward(html) { $('reward').innerHTML = html; $('reward').hidden = !html; document.querySelectorAll('[data-face]').forEach(c => face(c, c.dataset.face)); if ($('wear')) $('wear').onclick = () => { stopSrc(); mode = 'menu'; const t = run && run.i; endRun(); openHeroes(); if (t !== null) { fromTour = true; stop = t; } }; }

// ---------- character screen
let who = 1, tab = 'head';
const mine = () => who === 2 ? save.hero2 : save.hero;
const badgeName = b => BADGES[b].boss ? BOSS[BADGES[b].boss].name + ' beaten' : BADGES[b].name;
function openHeroes() { paint(); show('heroes'); if (save.mode !== 'vs') who = 1; paintHeroes(); $('hdone').focus({ preventScroll: true }); $('heroes').scrollTop = 0; }
function paintHeroes() {
  const W_ = wins(), k = mine(), H = HEROES[k], S_ = save.heroes[k], n = level(S_.xp), lo = 60 * n * (n - 1), hi = 60 * n * (n + 1), q = perks(k), sum = Object.fromEntries(Object.entries(q).filter(x => x[1]));
  $('whoseg').hidden = save.mode !== 'vs'; segs('whoseg', { 1: 'Player 1', 2: 'Player 2' }, String(who));
  $('hpick').innerHTML = Object.entries(HEROES).map(([id, x]) => `<button data-h="${id}" aria-pressed="${id === k}" style="--c:${x.c}"><canvas width="200" height="200" data-face="${id}"></canvas>${x.name}</button>`).join('');
  $('hname').textContent = H.name; $('hrole').textContent = `${H.role}, level ${n}`; $('hxp').firstElementChild.style.width = n >= 10 ? '100%' : (S_.xp - lo) / (hi - lo) * 100 + '%'; $('hxpt').textContent = n >= 10 ? `${S_.xp} XP, top level` : `${S_.xp - lo} of ${hi - lo} XP to level ${n + 1}`;
  $('hskill').innerHTML = `<b>${H.skill}</b> ${H.does}. Charges half as fast again against ${BOSS[H.foe].name}.${n < 10 ? ` Gets stronger at level ${n < 5 ? 5 : 10}.` : ''}`; $('hperk').textContent = Object.keys(sum).length ? 'Gear: ' + perkText(sum) : 'Gear adds small bonuses.';
  $('hstage').style.setProperty('--c', H.c); dressHero(k).then(c => { const v = $('hcv').getContext('2d'); v.clearRect(0, 0, 520, 690); v.drawImage(c, -90, -8); });
  segs('htabs', { ...SLOTS, badges: `Badges ${Object.keys(S_.badges).length}/${Object.keys(BADGES).length}` }, tab);
  $('hgrid').className = tab === 'badges' ? 'bd' : '';
  $('hgrid').innerHTML = tab === 'badges'
    ? Object.entries(BADGES).map(([id, b]) => `<div class="${S_.badges[id] ? 'got' : ''}"><span class="coin">${b.boss ? `<img src="img/${b.img}.webp" alt="">` : `<i>${b.mark}</i>`}</span><b>${badgeName(id)}</b><small>${S_.badges[id] ? 'Earned' : b.boss ? 'Beat this boss with ' + H.name : b.how}</small></div>`).join('')
    : (tab === 'inst' ? '' : `<button data-g="" aria-pressed="${!S_.gear[tab]}"><span class="none"></span><b>None</b></button>`) + Object.entries(GEAR).filter(x => x[1].slot === tab).map(([id, x]) => { const own = save.owned.includes(id); return `<button data-g="${id}" aria-pressed="${S_.gear[tab] === id}" class="${own ? '' : 'lock'}" ${own ? '' : 'aria-disabled="true"'}><img src="${ICON['t_' + id]}" alt=""><b>${x.name}</b><small>${own ? perkText(x.perk) || 'Your first instrument' : x.how + (x.need ? ` (${x.need(W_).join(' of ')})` : '')}</small></button>`; }).join('');
  document.querySelectorAll('#heroes [data-face]').forEach(c => face(c, c.dataset.face));
}
function heroCards() {
  const one = (k, i) => `<button data-who="${i}"><canvas width="140" height="140" data-face="${k}"></canvas><span><b>${HEROES[k].name}</b><small>${save.mode === 'vs' ? 'Player ' + i + ', l' : 'L'}evel ${level(save.heroes[k].xp)}</small></span>${save.mode === 'vs' ? '' : '<em>Change hero and gear</em>'}</button>`;
  $('hcards').innerHTML = one(save.hero, 1) + (save.mode === 'vs' ? one(save.hero2, 2) : ''); document.querySelectorAll('#hcards [data-face]').forEach(c => face(c, c.dataset.face));
}
const heroesDone = () => { if (fromTour) { fromTour = false; openTour(stop); } else toMenu(); };
function bindHeroes() {
  $('hcards').onclick = e => { const b = e.target.closest('button'); if (b) { who = +b.dataset.who; openHeroes(); } };
  $('whoseg').onclick = e => { const b = e.target.closest('button'); if (b) { who = +b.dataset.v; paintHeroes(); } };
  $('hpick').onclick = e => { const b = e.target.closest('button'); if (!b) return; save[who === 2 ? 'hero2' : 'hero'] = b.dataset.h; store(); paintHeroes(); $('hpick').querySelector('[aria-pressed=true]').focus(); };
  $('htabs').onclick = e => { const b = e.target.closest('button'); if (b) { tab = b.dataset.v; paintHeroes(); $('htabs').querySelector('[aria-pressed=true]').focus(); } };
  $('hgrid').onclick = e => { const b = e.target.closest('button'); if (!b || b.classList.contains('lock')) return; const q = save.heroes[mine()].gear; if (b.dataset.g) q[tab] = b.dataset.g; else delete q[tab]; store(); paintHeroes(); $('hgrid').querySelector('[aria-pressed=true]').focus(); };
  $('hdone').onclick = heroesDone; document.querySelectorAll('[data-ab]').forEach(b => b.onclick = () => { useAbility(+b.dataset.ab); b.blur(); });
  newGear(); store(); for (const k in HEROES) dressHero(k);
}

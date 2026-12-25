'use strict';
// Key Riot. Everything is timed from the audio clock, never from animation frames.
const $ = id => document.getElementById(id);
const LANE = ['#ff2f6d', '#1fb6ff', '#58e04a', '#ffa21f'];           // left, down, up, right
const ARROWS = { ArrowLeft: 0, ArrowDown: 1, ArrowUp: 2, ArrowRight: 3 };
const PADS = {                                                     // D means a different lane in each layout, so it is a choice
  wasd: { name: 'WASD', keys: { KeyA: 0, KeyS: 1, KeyW: 2, KeyD: 3 }, caps: ['A', 'S', 'W', 'D'] },
  dfjk: { name: 'DFJK', keys: { KeyD: 0, KeyF: 1, KeyJ: 2, KeyK: 3 }, caps: ['D', 'F', 'J', 'K'] } };
const ARW = ['←', '↓', '↑', '→'];
const JUDGE = [
  { id: 'perfect', name: 'Perfect', win: .040, pts: 100, acc: 1, crowd: 2, col: '#ffd43a' },
  { id: 'great', name: 'Great', win: .080, pts: 75, acc: .8, crowd: 1.4, col: '#58e04a' },
  { id: 'good', name: 'Good', win: .120, pts: 50, acc: .5, crowd: .6, col: '#1fb6ff' },
  { id: 'off', name: 'Off cue', win: .165, pts: 20, acc: .2, crowd: -.8, col: '#c58bff' },
  { id: 'miss', name: 'Missed', win: 0, pts: 0, acc: 0, crowd: -4, col: '#ff5a4d' }];
const DIFF = {
  easy: { name: 'Easy', ahead: 2.3, win: 1.15, hurt: .6 },
  medium: { name: 'Medium', ahead: 1.9, win: 1, hurt: .9 },
  hard: { name: 'Hard', ahead: 1.5, win: .88, hurt: 1 },
  vhard: { name: 'Very Hard', ahead: 1.4, win: .84, hurt: 1.05 },
  expert: { name: 'Expert', ahead: 1.2, win: .72, hurt: 1.2, plain: true } };
const GENRES = [                                                  // each genre is an album: name, songs, cover, accent
  { name: 'Hawaiian reggae', songs: ['salt', 'trade', 'lava', 'sunset', 'mango', 'lagoon', 'hibiscus', 'bigwave', 'paddle', 'outrigger', 'lanai', 'volcano'], art: 'island', c: '#ffb04a' },
  { name: 'Pop and funk', songs: ['light', 'strut', 'glitter', 'lagos', 'skate', 'confetti', 'velcro', 'jukebox', 'mirrorball', 'cassette', 'soda'], art: 'pop', c: '#ff7ab0' },
  { name: 'Electronic', songs: ['neon', 'night', 'solar', 'concrete', 'wobble', 'liquid', 'protocol', 'analog', 'sunken', 'overclock', 'glasshouse'], art: 'electro', c: '#35e0ff' },
  { name: 'Rock and metal', songs: ['volt', 'iron', 'thunder', 'gravel', 'cathedral', 'basement', 'lowdesert', 'crowns', 'lastexit', 'rustbelt', 'embers'], art: 'rock', c: '#ff7a3c' },
  { name: 'Hip-hop', songs: ['rain', 'marble', 'corner', 'drill', 'cruise', 'vinyl', 'satellite', 'blockparty', 'nightbus', 'brassknuckle', 'freight'], art: 'hip', c: '#b295ff' },
  { name: 'Country', songs: ['diesel', 'porch', 'memphis', 'motel', 'hoedown', 'spurs', 'hollow', 'riverbend', 'tumbleweed', 'starlit'], art: 'country', c: '#ffc26a' },
  { name: 'Jazz and blues', songs: ['second', 'lantern', 'velvet', 'pepper', 'coolblue', 'boogie', 'swamp', 'alleycat', 'sundayshout', 'mellow'], art: 'jazz', c: '#c79bff' },
  { name: 'Latin', songs: ['fuego', 'cumbia', 'salsa', 'rio', 'tango', 'mambo', 'bahia', 'bachata', 'merengue', 'andes'], art: 'latin', c: '#ff7a5a' },
  { name: 'Arcade and J-pop', songs: ['shrine', 'sakura', 'shibuya', 'kaiju', 'bossrush', 'lanterndash', 'candy', 'dungeon', 'idol', 'mecha'], art: 'arcade', c: '#ff6ab4' },
  { name: 'Orchestral', songs: ['palace', 'marionette', 'crescendo', 'fugue', 'citadel', 'swan', 'clockmaker', 'galleon', 'toybox', 'northern'], art: 'orch', c: '#ffd68a' }];
let album = null;                                                 // the open setlist, or null for the wall of covers
const LOOK = {
  outrigger: { card: '#ffd24a', beam: '#ff9910', wall: '#1fa8d8', spot: '#57e2ee' },
  lanai: { card: '#c79bff', beam: '#936dff', wall: '#ff8a6a', spot: '#ff8b87' },
  volcano: { card: '#ff7a4a', beam: '#ff2510', wall: '#2fc88a', spot: '#5ddc91' },
  mirrorball: { card: '#ff8ad8', beam: '#ff5ae6', wall: '#7a6aff', spot: '#8790ff' },
  cassette: { card: '#8adfff', beam: '#5af0ff', wall: '#ff8a6a', spot: '#ff8b87' },
  soda: { card: '#ff6a7a', beam: '#ff356f', wall: '#4ad8d0', spot: '#73eed1' },
  sunken: { card: '#5ae0c8', beam: '#2be09f', wall: '#2a6aff', spot: '#61adff' },
  overclock: { card: '#ffe04a', beam: '#ffab10', wall: '#ff3a6a', spot: '#ff6aa9' },
  glasshouse: { card: '#b8ffd0', beam: '#8fffa0', wall: '#8a5aff', spot: '#8c7dff' },
  lastexit: { card: '#ffb05a', beam: '#ff6e23', wall: '#3a7aff', spot: '#6ab5ff' },
  rustbelt: { card: '#ff5a3a', beam: '#ff0004', wall: '#a0b8d0', spot: '#aad2e5' },
  embers: { card: '#ff9a6a', beam: '#ff5235', wall: '#c0305a', spot: '#d35b94' },
  nightbus: { card: '#7ab0ff', beam: '#47b3ff', wall: '#ffb04a', spot: '#ffa974' },
  brassknuckle: { card: '#ffc83a', beam: '#ff8a00', wall: '#d8402a', spot: '#ee5e66' },
  freight: { card: '#c06aff', beam: '#8535ff', wall: '#ff3a4a', spot: '#ff6a91' },
  riverbend: { card: '#a8e07a', beam: '#abe050', wall: '#ffb04a', spot: '#ffa974' },
  tumbleweed: { card: '#ff9a4a', beam: '#ff4f10', wall: '#c04a2a', spot: '#d35b57' },
  starlit: { card: '#8aa8ff', beam: '#5aa2ff', wall: '#ff9ac0', spot: '#ffa4d7' },
  alleycat: { card: '#ffd05a', beam: '#ff9923', wall: '#6a4aff', spot: '#7474ff' },
  sundayshout: { card: '#ff9a5a', beam: '#ff5023', wall: '#4ab0ff', spot: '#74dbff' },
  mellow: { card: '#a88aff', beam: '#665aff', wall: '#ff8aa0', spot: '#ff9abf' },
  bachata: { card: '#5ab8ff', beam: '#23c8ff', wall: '#ff6a9a', spot: '#ff87c3' },
  merengue: { card: '#ff5a6a', beam: '#ff2360', wall: '#ffd23a', spot: '#ffc26a' },
  andes: { card: '#ffb87a', beam: '#ff7c47', wall: '#4ad0c0', spot: '#71e5c2' },
  dungeon: { card: '#7aff9a', beam: '#47ff53', wall: '#a04aff', spot: '#9d74ff' },
  idol: { card: '#ff8ac8', beam: '#ff5acf', wall: '#5ad0ff', spot: '#7df1ff' },
  mecha: { card: '#ff6a3a', beam: '#ff1000', wall: '#4a7aff', spot: '#74b2ff' },
  galleon: { card: '#7ad8d8', beam: '#52d8c0', wall: '#d89a3a', spot: '#eea269' },
  toybox: { card: '#ff9ab8', beam: '#ff6cb2', wall: '#7ac0ff', spot: '#91dfff' },
  northern: { card: '#a0e8ff', beam: '#73f6ff', wall: '#6affb0', spot: '#87ffaa' },
  hibiscus: { card: '#ff9ab0', beam: '#ff6f8f', wall: '#5fd0a0', spot: '#ffd27a' },
  bigwave: { card: '#5ac8ff', beam: '#2f9bff', wall: '#ffd23f', spot: '#35e0c0' },
  paddle: { card: '#ffb880', beam: '#ff8a5a', wall: '#4fd8c4', spot: '#ffd9a0' },
  confetti: { card: '#ff9ae0', beam: '#ff62c8', wall: '#ffe04a', spot: '#5fd0ff' },
  velcro: { card: '#ff6aa8', beam: '#ff3a8a', wall: '#40e0d0', spot: '#ffb52e' },
  jukebox: { card: '#ffa06a', beam: '#ff6a4a', wall: '#ffd77a', spot: '#5fb0ff' },
  liquid: { card: '#7ae0ff', beam: '#2fa8ff', wall: '#a0fff0', spot: '#7a6aff' },
  protocol: { card: '#ffc07a', beam: '#ff8a3c', wall: '#6a7bff', spot: '#ff4fa0' },
  analog: { card: '#ff7ae0', beam: '#d040ff', wall: '#35d6ff', spot: '#ff8a5a' },
  basement: { card: '#ff5a7a', beam: '#ff2f4a', wall: '#ffe03a', spot: '#40e0a0' },
  lowdesert: { card: '#ffa04a', beam: '#e8702a', wall: '#ffc46a', spot: '#c03a2a' },
  crowns: { card: '#ffe07a', beam: '#ffc83a', wall: '#7ab0ff', spot: '#ff7a6a' },
  vinyl: { card: '#d8b07a', beam: '#c88a4a', wall: '#6fa8c0', spot: '#ffe0a0' },
  satellite: { card: '#a08aff', beam: '#6a4aff', wall: '#40ffc8', spot: '#ff4fa0' },
  blockparty: { card: '#ffd23f', beam: '#ff9a2a', wall: '#35b0ff', spot: '#ff4a6a' },
  hoedown: { card: '#ffb050', beam: '#ff7a2a', wall: '#ffe07a', spot: '#c8503a' },
  spurs: { card: '#c8e0ff', beam: '#8ab8ff', wall: '#ffc46a', spot: '#ff8fa0' },
  hollow: { card: '#9ad08a', beam: '#5fa860', wall: '#ffd9a0', spot: '#6fb0c0' },
  coolblue: { card: '#6ab0ff', beam: '#2f6fff', wall: '#8ae0ff', spot: '#ffc860' },
  boogie: { card: '#ff7a6a', beam: '#ff3a3a', wall: '#ffd23f', spot: '#6a7bff' },
  swamp: { card: '#a8d06a', beam: '#6a9a3a', wall: '#ffb050', spot: '#40c0a0' },
  tango: { card: '#ff5a6a', beam: '#d81f3a', wall: '#ffd0a0', spot: '#8a2aff' },
  mambo: { card: '#ffc04a', beam: '#ff8a1a', wall: '#ff3a7a', spot: '#20d0c0' },
  bahia: { card: '#ffe04a', beam: '#40d060', wall: '#ff5aa0', spot: '#2fb0ff' },
  bossrush: { card: '#ff6a5a', beam: '#ff2a3a', wall: '#40e0ff', spot: '#ffe03a' },
  lanterndash: { card: '#ffa05a', beam: '#ff5a3a', wall: '#ffd77a', spot: '#ff62b8' },
  candy: { card: '#ffa8f0', beam: '#ff7ad8', wall: '#8af0ff', spot: '#fff08a' },
  citadel: { card: '#ffb07a', beam: '#ff5a2a', wall: '#c8d8ff', spot: '#ffd27a' },
  swan: { card: '#d8e8ff', beam: '#a8c8ff', wall: '#f0f8ff', spot: '#c8a0ff' },
  clockmaker: { card: '#e0c890', beam: '#c8a05a', wall: '#8ad0e0', spot: '#ffe8b0' },
  mango: { card: '#8fe07a', beam: '#ffb347', wall: '#5fd35a', spot: '#ff7f6a' },
  lagoon: { card: '#6ad8e8', beam: '#2f9bd8', wall: '#35d0c0', spot: '#a45cff' },
  lagos: { card: '#ffb84a', beam: '#ff9a3c', wall: '#58c060', spot: '#ff5a4a' },
  skate: { card: '#7af0e0', beam: '#ff62b8', wall: '#35e0ff', spot: '#ffd23f' },
  concrete: { card: '#c8d0d8', beam: '#8fa8c0', wall: '#ff3a4a', spot: '#40e0c0' },
  wobble: { card: '#a8ff5a', beam: '#7ae03a', wall: '#b03cff', spot: '#35d6ff' },
  gravel: { card: '#ffb07a', beam: '#ff7a3c', wall: '#c8502a', spot: '#ffd9a0' },
  cathedral: { card: '#d0a8ff', beam: '#7a4bff', wall: '#ff3040', spot: '#e8e8ff' },
  drill: { card: '#9ad0ff', beam: '#4a8aff', wall: '#c0d8ff', spot: '#ff4a5a' },
  cruise: { card: '#ffd07a', beam: '#ff9a5a', wall: '#b060ff', spot: '#ffb52e' },
  diesel: { card: '#ffb45a', beam: '#ff9a3c', wall: '#ff5a2a', spot: '#ffe0a0' },
  porch: { card: '#ffe0a0', beam: '#ffc46a', wall: '#ffb052', spot: '#ff8f6a' },
  memphis: { card: '#ffcf5a', beam: '#ffb52e', wall: '#ff7a3c', spot: '#fff0c0' },
  motel: { card: '#ff9a8a', beam: '#ff5a5a', wall: '#4fc8ff', spot: '#ffb050' },
  second: { card: '#d8a0ff', beam: '#b060ff', wall: '#ffc040', spot: '#40e080' },
  lantern: { card: '#7ab0ff', beam: '#3f7bff', wall: '#ffb050', spot: '#6a5cff' },
  velvet: { card: '#e08aff', beam: '#a04cff', wall: '#ff4f8a', spot: '#ffc860' },
  pepper: { card: '#ff8a6a', beam: '#ff4a3a', wall: '#ffc040', spot: '#b060ff' },
  fuego: { card: '#ff7a4a', beam: '#ff4a2a', wall: '#ffb020', spot: '#ff4a8a' },
  cumbia: { card: '#ffb52e', beam: '#ff8a0a', wall: '#20d0c0', spot: '#ff4a8a' },
  salsa: { card: '#ff6a7a', beam: '#ff2f5a', wall: '#ffc21a', spot: '#2ac0b0' },
  rio: { card: '#8ae0a0', beam: '#3ac070', wall: '#ffd23f', spot: '#35b0ff' },
  shrine: { card: '#ff7ab8', beam: '#ff2a8a', wall: '#20c0ff', spot: '#8a3aff' },
  sakura: { card: '#ffb0d8', beam: '#ff62b0', wall: '#fff0f8', spot: '#20c0ff' },
  shibuya: { card: '#8ab8ff', beam: '#4a7bff', wall: '#ff62b8', spot: '#ffd23f' },
  kaiju: { card: '#a0ff7a', beam: '#40e060', wall: '#ffe03a', spot: '#ff3a5a' },
  palace: { card: '#a8d8ff', beam: '#6fb7ff', wall: '#e8f4ff', spot: '#c8b0ff' },
  marionette: { card: '#ff9ab0', beam: '#d8406a', wall: '#ffd27a', spot: '#8a5aff' },
  crescendo: { card: '#ffd27a', beam: '#ff4a3a', wall: '#fff0d0', spot: '#a8c0ff' },
  fugue: { card: '#b8b0ff', beam: '#7a6aff', wall: '#ffd9a0', spot: '#5fd0ff' },
  sunset: { card: '#ff8f6a', beam: '#ff6a4a', wall: '#ffd23f', spot: '#a45cff' },
  glitter: { card: '#ff8fd0', beam: '#ff4fb0', wall: '#e8e0ff', spot: '#ffd23f' },
  solar: { card: '#7ad0ff', beam: '#3f7bff', wall: '#ffb347', spot: '#ff5f9a' },
  thunder: { card: '#ffd23f', beam: '#ffd23f', wall: '#ff4a2b', spot: '#7fb0ff' },
  corner: { card: '#ffb45a', beam: '#ff9a3c', wall: '#5fd0c0', spot: '#ffe0a0' },
  salt: { card: '#4fd8c4', beam: '#ffb347', wall: '#35d0c0', spot: '#ff7f6a' },
  trade: { card: '#8fdc5a', beam: '#5fd35a', wall: '#ffd23f', spot: '#ff5a4a' },
  lava: { card: '#ff8a4a', beam: '#ff5a1f', wall: '#ffc13a', spot: '#38c060' },
  neon: { card: '#ff62b8', beam: '#ff3fae', wall: '#35d6ff', spot: '#9a5bff' },
  volt: { card: '#ff7a2f', beam: '#ff5a1f', wall: '#ff2b2b', spot: '#ffd27a' },
  rain: { card: '#5fd0c0', beam: '#3fb8c8', wall: '#ffb052', spot: '#ff8fa8' },
  light: { card: '#ffc93f', beam: '#ffb52e', wall: '#ff6fa0', spot: '#fff0c0' },
  strut: { card: '#ff8f5a', beam: '#ff7a3c', wall: '#ffd23f', spot: '#c04fff' },
  night: { card: '#6fb7ff', beam: '#2f7bff', wall: '#6ff0ff', spot: '#4a5cff' },
  marble: { card: '#c39bff', beam: '#8a4bff', wall: '#ffd77a', spot: '#ff4fd0' },
  iron: { card: '#ff6a5a', beam: '#ff3020', wall: '#ff8a30', spot: '#e8e8ff' } };
const BOSS = {                                                    // stage: the World Tour stop where each one plays
  woof: { name: 'The Woofer', glow: '#ff2a10', hp: .8, hit: 13, atk: ['wobble', 'rush'], stage: 'london', say: 'Shakes the highway' },
  kraken: { name: 'DJ Kraken', glow: '#10d8b0', hp: .88, hit: 15, atk: ['ink', 'wobble'], stage: 'honolulu', say: 'Squirts ink over your notes' },
  dusty: { name: 'Dusty Graves', glow: '#7ae0ff', hp: .9, hit: 15, atk: ['dust', 'fog'], stage: 'nashville', say: 'Kicks up a dust storm' },
  tick: { name: 'Tick Tyrant', glow: '#ffa030', hp: .95, hit: 16, atk: ['rush', 'fog'], stage: 'newyork', say: 'Rushes and hides notes' },
  midnight: { name: 'Madame Midnight', glow: '#a04cff', hp: 1, hit: 17, atk: ['lights', 'ink'], stage: 'neworleans', say: 'Puts out the lights' },
  calavera: { name: 'Don Calavera', glow: '#ff7a1a', hp: 1.05, hit: 18, atk: ['petals', 'wobble', 'grey'], stage: 'mexico', say: 'Buries the notes in petals' },
  disco: { name: 'Mirror King', glow: '#b03cff', hp: 1.1, hit: 19, atk: ['grey', 'fog', 'tiny'], stage: 'paris', say: 'Steals the colours' },
  static: { name: 'Lord Static', glow: '#30ff70', hp: 1.2, hit: 21, atk: ['flicker', 'rush', 'grey'], stage: 'berlin', say: 'Makes your notes fade in and out' },
  ronin: { name: 'Neon Ronin', glow: '#ff1a6a', hp: 1.25, hit: 22, atk: ['glitch', 'rush', 'tiny'], stage: 'tokyo', say: 'Slices the highway apart' },
  maestro: { name: 'The Maestro', glow: '#ff4a2a', hp: 1.35, hit: 24, atk: ['tempo', 'lights', 'grey', 'fog'], stage: 'vienna', say: 'Bends the speed of your notes' } };
const EFF = {
  double: { name: 'Double points', good: true, sec: 8 }, steady: { name: 'Wide timing', good: true, sec: 8 },
  shield: { name: 'Shield: next 3 misses forgiven', good: true, sec: 14 }, cheer: { name: 'Crowd boost', good: true, sec: 1.5 },
  fog: { name: 'Fog', sec: 6 }, rush: { name: 'Speed rush', sec: 6 }, wobble: { name: 'Wobble', sec: 6 },
  grey: { name: 'Colour blackout', sec: 6 }, tiny: { name: 'Tiny notes', sec: 6 }, ink: { name: 'Ink', sec: 6 }, flicker: { name: 'Bad signal', sec: 6 }, half: { name: 'Half points', sec: 8 },
  dust: { name: 'Dust storm', sec: 6 }, lights: { name: 'Lights out', sec: 6 }, petals: { name: 'Petals', sec: 6 }, glitch: { name: 'Sliced highway', sec: 6 }, tempo: { name: 'Bent speed', sec: 6 } };
const GOOD = ['double', 'steady', 'shield', 'cheer'], BAD = ['fog', 'rush', 'wobble', 'grey', 'tiny', 'half', 'ink', 'flicker', 'dust', 'lights', 'petals', 'glitch', 'tempo'];
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;

const touch = matchMedia('(pointer:coarse)').matches;              // a phone or tablet, so talk about taps, not keys

// ---------- saved settings
let save = { mode: 'solo', diff2: 'easy', boss: 'woof', fx: false, pad: 'wasd', board: 'highway', song: 'neon', diff: 'easy', speed: 1, turbo: false, offset: 0, fail: false, best: {} };
// Saved data is only trusted for its shape: anything of the wrong type, out of range or unknown is dropped, because parts of it end up in the page.
const known = (o, k) => typeof k === 'string' && Object.hasOwn(o, k), bag = o => o && typeof o === 'object' && !Array.isArray(o) ? o : {};
const num = (v, lo, hi, d) => typeof v === 'number' && Number.isFinite(v) ? Math.max(lo, Math.min(hi, v)) : d;
const scores = o => Object.fromEntries(Object.entries(bag(o)).filter(([k, v]) => /^[a-z0-9]+(-[a-z0-9]+){1,3}$/.test(k) && /^[SABCDF]$/.test(bag(v).grade))
  .map(([k, v]) => [k, { score: num(v.score, 0, 1e9, 0), acc: num(v.acc, 0, 100, 0), grade: v.grade }]));
const stars = o => Object.fromEntries(Object.entries(bag(o)).filter(([k]) => /^[a-z0-9-]+$/.test(k)).map(([k, v]) => [k, Math.round(num(v, 0, 3, 0))]));
function tidy(raw, d) {
  const q = bag(raw), oneOf = (k, o) => known(o, q[k]) ? q[k] : d[k], yes = k => typeof q[k] === 'boolean' ? q[k] : d[k], t = bag(q.tour);
  return { mode: oneOf('mode', { solo: 1, boss: 1, duel: 1, vs: 1 }), diff: oneOf('diff', DIFF), diff2: oneOf('diff2', DIFF), boss: oneOf('boss', BOSS), pad: oneOf('pad', PADS), board: typeof q.board === 'string' ? q.board : d.board,
    song: typeof q.song === 'string' ? q.song : d.song, fx: yes('fx'), turbo: yes('turbo'), fail: yes('fail'), speed: num(q.speed, .6, 3, d.speed), offset: Math.round(num(q.offset, -300, 300, d.offset)), v: num(q.v, 0, 99, 0), duels: num(q.duels, 0, 1e6, 0),
    best: scores(q.best), past: scores(q.past), hero: q.hero, hero2: q.hero2, owned: q.owned, heroes: bag(q.heroes), tour: { won: stars(t.won), ...(t.st ? { st: stars(t.st) } : {}) } };
}
try { save = tidy(JSON.parse(localStorage.getItem('keyriot') || '{}'), save); } catch (e) {}
if (!(save.v >= 3)) {                                              // the old Expert charts are now Very Hard, so their scores move with them
  save.best = Object.fromEntries(Object.entries(save.best).map(([k, v]) => [k.replace('-expert', '-vhard'), v])); save.v = 3;
}
const speed = () => save.turbo ? 3 : save.speed;
const store = () => { try { localStorage.setItem('keyriot', JSON.stringify(save)); } catch (e) {} };
const FULL = { calavera: [397, 705, 171, 679], crew1: [335, 624, 115, 598], crew2: [277, 579, 107, 554], disco: [405, 717, 176, 691], dusty: [383, 679, 161, 654], kraken: [523, 696, 254, 670], maestro: [380, 686, 165, 660], midnight: [386, 643, 182, 618], ronin: [412, 728, 187, 704], static: [392, 727, 169, 701], tick: [560, 678, 263, 653], woof: [405, 695, 167, 669] };

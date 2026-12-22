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
  { name: 'Hawaiian reggae', songs: ['salt', 'trade', 'lava', 'sunset'], art: 'island', c: '#ffb04a' },
  { name: 'Pop and funk', songs: ['light', 'strut', 'glitter'], art: 'pop', c: '#ff7ab0' },
  { name: 'Electronic', songs: ['neon', 'night', 'solar'], art: 'electro', c: '#35e0ff' },
  { name: 'Rock and metal', songs: ['volt', 'iron', 'thunder'], art: 'rock', c: '#ff7a3c' },
  { name: 'Hip-hop', songs: ['rain', 'marble', 'corner'], art: 'hip', c: '#b295ff' }];
let album = null;                                                 // the open setlist, or null for the wall of covers
const LOOK = {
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
const BOSS = {
  woof: { name: 'The Woofer', glow: '#ff2a10', hp: .8, hit: 13, atk: ['wobble', 'rush'], say: 'Shakes the highway' },
  kraken: { name: 'DJ Kraken', glow: '#10d8b0', hp: .88, hit: 15, atk: ['ink', 'wobble'], say: 'Squirts ink over your notes' },
  tick: { name: 'Tick Tyrant', glow: '#ffa030', hp: .95, hit: 16, atk: ['rush', 'fog'], say: 'Rushes and hides notes' },
  disco: { name: 'Mirror King', glow: '#b03cff', hp: 1.1, hit: 19, atk: ['grey', 'fog', 'tiny'], say: 'Steals the colours' },
  static: { name: 'Lord Static', glow: '#30ff70', hp: 1.2, hit: 21, atk: ['flicker', 'rush', 'grey'], say: 'Makes your notes fade in and out' } };
const EFF = {
  double: { name: 'Double points', good: true, sec: 8 }, steady: { name: 'Wide timing', good: true, sec: 8 },
  shield: { name: 'Shield: next 3 misses forgiven', good: true, sec: 14 }, cheer: { name: 'Crowd boost', good: true, sec: 1.5 },
  fog: { name: 'Fog', sec: 6 }, rush: { name: 'Speed rush', sec: 6 }, wobble: { name: 'Wobble', sec: 6 },
  grey: { name: 'Colour blackout', sec: 6 }, tiny: { name: 'Tiny notes', sec: 6 }, ink: { name: 'Ink', sec: 6 }, flicker: { name: 'Bad signal', sec: 6 }, half: { name: 'Half points', sec: 8 } };
const GOOD = ['double', 'steady', 'shield', 'cheer'], BAD = ['fog', 'rush', 'wobble', 'grey', 'tiny', 'half', 'ink', 'flicker'];
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;

// ---------- saved settings
let save = { mode: 'solo', diff2: 'easy', boss: 'woof', fx: false, pad: 'wasd', song: 'neon', diff: 'easy', speed: 1, turbo: false, offset: 0, fail: false, best: {} };
try { save = { ...save, ...JSON.parse(localStorage.getItem('keyriot') || '{}') }; } catch (e) {}
if (!(save.v >= 3)) {                                              // the old Expert charts are now Very Hard, so their scores move with them
  save.best = Object.fromEntries(Object.entries(save.best).map(([k, v]) => [k.replace('-expert', '-vhard'), v])); save.v = 3;
}
const speed = () => save.turbo ? 3 : save.speed;
const store = () => { try { localStorage.setItem('keyriot', JSON.stringify(save)); } catch (e) {} };


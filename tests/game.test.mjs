// Run with: node --test tests/
// Checks that the documents, the data and the pictures agree with the code, and that damaged or hostile saved data cannot reach the page.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
const ROOT = path.join(import.meta.dirname, '..'), read = f => fs.readFileSync(path.join(ROOT, f), 'utf8'), has = f => fs.existsSync(path.join(ROOT, f));
const songs = JSON.parse(read('songs.json')), html = read('index.html'), scripts = [...html.matchAll(/<script src="([^"]+)"/g)].map(m => m[1]);
// Load the tables, heroes, tour and boards with a stand-in page, and hand back whatever is asked for.
function game(saved, want) {
  const el = new Proxy(function () {}, { get: (t, k) => k === Symbol.toPrimitive ? () => '' : el, set: () => true, apply: () => el });
  const box = { document: el, window: el, matchMedia: () => ({ matches: false }), localStorage: { getItem: () => saved ?? null, setItem() {} }, console, songs };
  const code = scripts.filter(f => f !== 'game.js').map(read).join('\n');
  return vm.runInNewContext(`${code}\n;(${want})()`, box);
}
const facts = game(null, `() => ({ albums: GENRES.length, listed: GENRES.flatMap(g => g.songs), covers: GENRES.map(g => g.art), bosses: Object.keys(BOSS), stages: TOUR.map(t => t.id), legs: LEGS.length, stars: maxStars, gear: Object.keys(GEAR), hard: Object.keys(GEAR).length - Object.keys(GEAR).indexOf('g_plume'),
  badges: Object.keys(BADGES).length, heroes: Object.keys(HEROES), boards: Object.values(BOARD).map(b => b.name), diffs: Object.values(DIFF).map(d => d.name), full: Object.keys(FULL) })`);
const WORD = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve'];

test('the README gives the real numbers and names', () => {
  const md = read('README.md');
  for (const s of [`${songs.length} original songs on ${WORD[facts.albums]} genre albums`, `${facts.stars} stars`, `${facts.gear.length} pieces of unlockable gear`, `${facts.hard} of them hard`, `${facts.badges} badges each`,
    `${WORD[facts.legs]} tours`, `${WORD[facts.stages.length]} cities`, `${WORD[facts.bosses.length]} bosses`, `${WORD[facts.heroes.length]} heroes`, `${WORD[facts.boards.length]} boards`]) assert.ok(md.toLowerCase().includes(s.toLowerCase()), `README should say "${s}"`);
  for (const b of facts.boards) assert.ok(md.includes(b), `README should name the ${b} board`);
});
test('the README lists every file and folder in the project', () => {
  const md = read('README.md'), table = md.slice(md.indexOf('## Files'));
  for (const f of fs.readdirSync(ROOT, { withFileTypes: true })) { if (f.name.startsWith('.') || f.name === 'README.md') continue; const n = f.name + (f.isDirectory() ? '/' : ''); assert.ok(table.includes('`' + n + '`'), `README's file table is missing ${n}`); }
});
test('tools/README.md names every script', () => {
  const md = read('tools/README.md'); for (const f of fs.readdirSync(path.join(ROOT, 'tools'))) if (/\.(py|sh)$/.test(f)) assert.ok(md.includes(f), `tools/README.md is missing ${f}`);
});
test('links and file names in the documents exist', () => {
  for (const f of ['README.md', 'tools/README.md']) {
    const md = read(f).replace(/```.*?```/gs, ''), dir = path.dirname(f);
    for (const [, u] of md.matchAll(/\]\(([^)\s#]+)/g)) if (!/^https?:/.test(u)) assert.ok(has(path.join(dir, u)), `${f} links to ${u}`);
    for (const [, p] of md.matchAll(/`((?:\.\.\/|tools\/|tests\/|img\/|audio\/)?[\w.-]+\.(?:js|mjs|json|py|sh|md|html|woff2|txt|webp))`/g)) assert.ok(has(path.join(dir, p)) || has(p), `${f} mentions ${p}`);
  }
});
test('every song has its sound, duel, sample and one album', () => {
  const duels = JSON.parse(read('duels.json')), teasers = JSON.parse(read('teasers.json')), look = game(null, '() => Object.keys(LOOK)');
  assert.deepEqual([...facts.listed].sort(), songs.map(s => s.key).sort(), 'albums and songs.json should hold the same songs');
  for (const s of songs) {
    assert.ok(duels[s.key] && teasers[s.key] && look.includes(s.key), `${s.key} is missing from duels.json, teasers.json or LOOK`); assert.ok(s.gain > .5 && s.gain < 1.3, `${s.key} needs a gain from tools/loudness.py`);
    for (const p of ['back', 'lead']) assert.ok(has(`audio/${s.key}-${p}.mp3`), `audio/${s.key}-${p}.mp3`);
  }
  assert.equal(fs.readdirSync(path.join(ROOT, 'audio')).length, songs.length * 2, 'no stray files in audio/');
});
test('every picture the game asks for exists, and no other', () => {
  const want = new Set([...'base beam wall spot'.split(' ').map(k => k + '.jpg'), ...'crowd trap v_crowd h_coin logo keys'.split(' ').map(k => k + '.webp'), ...facts.covers.map(c => `cover_${c}.webp`), ...facts.bosses.flatMap(b => [`${b}_a.webp`, `${b}_b.webp`]), ...facts.full.map(k => `f_${k}.webp`),
    ...facts.stages.flatMap(s => ['base', 'wall', 'beam', 'spot'].map(l => `v_${s}_${l}.jpg`)), ...facts.heroes.flatMap(h => [`h_${h}_bare.webp`, ...facts.gear.map(g => `h_${h}_${g}.webp`), ...facts.gear.filter(g => g.startsWith('i_')).map(g => `h_${h}_play_${g}.webp`)])]), got = new Set(fs.readdirSync(path.join(ROOT, 'img')));
  assert.deepEqual([...want].filter(f => !got.has(f)), [], 'missing from img/'); assert.deepEqual([...got].filter(f => !want.has(f)), [], 'in img/ but never used');
});
test('nothing is loaded from other sites, and the page says so', () => {
  assert.match(html, /http-equiv="Content-Security-Policy" content="default-src 'self';/); assert.doesNotMatch(html, /(src|href)="(https?:)?\/\//); assert.doesNotMatch(html, /url\((https?:)?\/\//); assert.doesNotMatch(html, /\son\w+="/, 'inline handlers would be blocked');
  for (const f of scripts) assert.doesNotMatch(read(f), /\beval\(|new Function\(|document\.write\(/, f);
});
test('hostile or broken saved data is dropped', () => {
  const X = '<img src=x onerror=alert(1)>', bad = { mode: X, diff: 'constructor', diff2: '__proto__', boss: 'toString', pad: X, board: 7, song: { a: 1 }, fx: 'yes', speed: 'fast', offset: 1e9, hero: 'constructor', hero2: X, owned: [X, 'i_start', 'toString', 4], duels: X,
    best: { 'neon-easy': { score: X, acc: X, grade: X }, 'neon-hard': { score: 5, acc: 90, grade: 'A', x: X }, [X]: { score: 1, acc: 1, grade: 'S' } }, heroes: { nova: { xp: X, gear: { inst: X, head: 'i_start' }, badges: { [X]: 1 } }, [X]: {} }, tour: { won: { [X]: 3, neon: X, volt: 99 } } };
  for (const s of [JSON.stringify(bad), 'null', '[]', '"x"', '{"heroes":[],"tour":4,"best":null,"owned":{}}', '{oops', '{"__proto__":{"mode":"x"}}']) {
    const out = game(s, '() => { save.board = known(BOARD, save.board) ? save.board : "highway"; return JSON.stringify(save); }'), q = JSON.parse(out);
    assert.doesNotMatch(out, /[<>]/); assert.equal(q.mode, 'solo'); assert.equal(q.hero, 'nova'); assert.equal(typeof q.speed, 'number'); assert.ok(q.offset <= 300); assert.equal(q.heroes.nova.gear.inst, 'i_start'); assert.equal(q.heroes.nova.gear.head, undefined);
  }
  const q = JSON.parse(game(JSON.stringify(bad), '() => JSON.stringify(save)')); assert.deepEqual(q.best, { 'neon-hard': { score: 5, acc: 90, grade: 'A' } }); assert.equal(q.tour.won.volt, 3);
});
test('good saved data survives untouched', () => {
  const good = { mode: 'boss', diff: 'hard', diff2: 'easy', boss: 'kraken', pad: 'dfjk', board: 'fan', song: 'volt', fx: true, turbo: false, fail: true, speed: 2.4, offset: -35, v: 4, duels: 3, best: { 'volt-hard-kraken-fx': { score: 81234, acc: 97.3, grade: 'S' } }, past: {}, hero: 'riff', hero2: 'koa', owned: ['i_start', 'g_cap'],
    heroes: { riff: { xp: 900, gear: { inst: 'i_start', head: 'g_cap' }, badges: {} } }, tour: { won: { volt: 2, 'boss0-honolulu': 1 } } };
  const q = JSON.parse(game(JSON.stringify(good), '() => JSON.stringify(save)')); for (const k in good) if (k !== 'heroes') assert.deepEqual(q[k], good[k], k); assert.deepEqual(q.heroes.riff, good.heroes.riff);
});

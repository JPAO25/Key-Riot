'use strict';
// World Tour: ten cities, ten stolen sounds. Each stop is three gigs and a boss, on its own stage.
const LAND = '3f8e7c9f87fe0007000dffffffc0|3ffffff1c7f0001ff3fdffffffff|1fffffd9c380803bffffffffffff|7fffff03008000f3ffffffffff9c|040fff83e0000431fffffffff060|0007fff7f0000a4fffffffffe060|0007fffff80002fffffffffff800|0003ffff4c0007fffffffffff800|0001ffffa00003ff5dffffffe800|0001ffff00000f770cffffff8000|0001fffc00000e45fefffff90000|0000fffc000001c03ffffff91000|00007ff800000fe03ffffffc0000|00007f4800000ffffdfffffc0000|00003e0c00003ffffe7ffff80000|00000e0000003fffdfc7fff40000|0000062200007fffef83e7800000|000003c000007fffef8387800000|0000007000007ffff40183c00000|0000001180003ffffa0100c00000|0000000ff0003ffffe0080020000|00000003fc0008fffc0005080000|00000007fe00003ff80001380000|00000007ff00003ff00001344000|0000000fffe0003fe00000843c00|00000007ffe0001fe00000601c00|00000003ffe0001ff00000000000|00000003ffc0001ff20000006800|00000001ffc0003fe6000001ec00|00000000ffc0001fc4000007fc00|00000000ff80001fc400001ffe00|00000000fe00000f8000000fff00|00000000fe00000f8000000fff00|00000000fc0000070000000e3f00|00000001f0000000000000001e00|00000001f0000000000000000001|00000001c0000000000000000602|00000001c0000000000000000004|0000000380000000000000000000|0000000300000000000000000000';      // dry land as rows of dots, 3.1 degrees apart, from 168 west and 70 north
const TOUR = [                                                    // ll: longitude and latitude. at: where the pin sits on the map, in percent
  { id: 'honolulu', city: 'Honolulu', ll: [-157.9, 21.3], at: [9, 64], album: 0, boss: 'kraken', gigs: ['salt', 'trade', 'mango'], song: 'sunset', hp: .74, hit: 11, venue: 'Beach stage at sunset',
    intro: 'The tide went out and took the music with it. DJ Kraken is keeping the island sound at the bottom of the bay.', taunt: 'You want the beat back? Come in, the water is deep.', win: 'The reef rings again. In the wreck of his decks you find a tour poster with ten cities on it. This was never one thief.' },
  { id: 'nashville', city: 'Nashville', ll: [-86.8, 36.2], at: [9, 13], album: 5, boss: 'dusty', gigs: ['porch', 'diesel', 'memphis'], song: 'motel', hp: .78, hit: 12, venue: 'Honky-tonk barn',
    intro: 'Every jukebox in town plays dust. Dusty Graves buried the songs out back and is still holding the shovel.', taunt: 'I dug a hole for you too, friend.', win: 'The barn doors blow open and the fiddles come home. Dusty tips his hat and says the river took the rest south.' },
  { id: 'neworleans', city: 'New Orleans', ll: [-90.1, 30], at: [36, 63], album: 6, boss: 'midnight', gigs: ['lantern', 'second', 'velvet'], song: 'pepper', hp: .84, hit: 13, venue: 'French Quarter street stage',
    intro: 'It has been midnight here for a week. Madame Midnight likes it quiet, and nobody has seen a parade since.', taunt: 'Hush now. The dark is my favourite song.', win: 'The sun comes up on a second line ten blocks long. Behind her mask was a letter, sealed in red wax with an M.' },
  { id: 'mexico', city: 'Mexico City', ll: [-99.1, 19.4], at: [23, 82], album: 7, boss: 'calavera', gigs: ['cumbia', 'rio', 'salsa'], song: 'fuego', hp: .88, hit: 14, venue: 'Plaza of marigolds',
    intro: 'Don Calavera throws a party that never ends and never lets a song leave. The dancers are very tired.', taunt: 'Stay. Everyone stays.', win: 'The Don laughs, bows, and lets the plaza sleep at last. He owed a favour, he says, to a man with a baton.' },
  { id: 'newyork', city: 'New York', ll: [-74, 40.7], at: [25, 13], album: 4, boss: 'tick', gigs: ['corner', 'rain', 'cruise'], song: 'drill', hp: .94, hit: 15, venue: 'Rooftop under the clock tower',
    intro: 'Tick Tyrant wound the city so tight that nobody has time to listen. The beat runs exactly on schedule and means nothing.', taunt: 'You are late. You have always been late.', win: 'The big clock stops, and for once nobody minds. Half the world has its sound back. The next ticket is for London.' },
  { id: 'london', city: 'London', ll: [-.1, 51.5], at: [41, 13], album: 3, boss: 'woof', gigs: ['volt', 'gravel', 'thunder'], song: 'iron', hp: .98, hit: 16, venue: 'Old power station',
    intro: 'The Woofer has plugged himself into the grid. Every guitar in the city hums one note, and it is his.', taunt: 'LOUDER.', win: 'The furnaces go cold and the amps go hot. Under the wreck is a score sheet for ten players. You have met six.' },
  { id: 'paris', city: 'Paris', ll: [2.35, 48.9], at: [52, 64], album: 1, boss: 'disco', gigs: ['light', 'skate', 'glitter'], song: 'strut', hp: 1.03, hit: 17, venue: 'Hall of mirrors',
    intro: 'The Mirror King took the colour out of the city so that he would be the only thing shining in it.', taunt: 'Look closely. All of these are me.', win: 'Ten thousand mirrors break and every one of them lets go of a chorus. He says only the Maestro could play them all.' },
  { id: 'berlin', city: 'Berlin', ll: [13.4, 52.5], at: [57, 13], album: 2, boss: 'static', gigs: ['neon', 'solar', 'concrete'], song: 'wobble', hp: 1.08, hit: 18, venue: 'Warehouse of televisions',
    intro: 'Lord Static owns every screen and every signal. Turn on a radio and it looks back at you.', taunt: 'No signal. No signal. No signal.', win: 'The screens cut to colour bars, then to dancing. One last picture shows a full opera house, waiting. First, a detour east.' },
  { id: 'tokyo', city: 'Tokyo', ll: [139.7, 35.7], at: [90, 17], album: 8, boss: 'ronin', gigs: ['shrine', 'shibuya', 'kaiju'], song: 'sakura', hp: 1.14, hit: 19, venue: 'Neon shrine street',
    intro: 'Neon Ronin has guarded the shrine since the arcades went silent. No masters, no mercy, a very sharp guitar.', taunt: 'One cut. One chord.', win: 'The Ronin lowers the blade and hands it to you, hilt first. Vienna, says the Ronin. He is already tuning up.' },
  { id: 'vienna', city: 'Vienna', ll: [16.4, 48.2], at: [68, 64], album: 9, boss: 'maestro', gigs: ['palace', 'marionette', 'fugue'], song: 'crescendo', hp: 1.22, hit: 21, venue: 'Grand opera house',
    intro: 'Nine thieves, one conductor. The Maestro wants all the music in the world to play one piece, his, forever.', taunt: 'Sit. The orchestra has been waiting for its soloist.', win: 'The last note is yours. The baton snaps, the doors open, and ten cities start playing at once, all of it different.' }];
const PREMISE = 'Ten bosses have stolen the sound of ten cities. Take your band on the road and win it back, one face-off at a time.';
const STARS = [60, 80, 92];                                       // accuracy for one, two and three stars
save.tour = { st: {}, ...save.tour };
let run = null, stop = 0;                                         // the gig being played, and the city open on the map
const tkey = (i, n) => TOUR[i].id + n;                            // n is 0 to 2 for gigs and 3 for the boss
const starsOf = (i, n) => save.tour.st[tkey(i, n)] || 0;
const beaten = i => starsOf(i, 3) > 0, openStop = i => i === 0 || beaten(i - 1);
const cleared = i => [0, 1, 2].filter(n => starsOf(i, n)).length, bossOpen = i => beaten(i) || cleared(i) >= 2;
const stopStars = i => [0, 1, 2, 3].reduce((a, n) => a + starsOf(i, n), 0), allStars = () => TOUR.reduce((a, _, i) => a + stopStars(i), 0);
const frontier = () => { const i = TOUR.findIndex((_, k) => !beaten(k)); return i < 0 ? TOUR.length - 1 : i; };
const starRow = n => `<span class="stars" role="img" aria-label="${n} of 3 stars">${[0, 1, 2].map(k => `<i class="${k < n ? 'on' : ''}">★</i>`).join('')}</span>`;
const songName = k => { const s = songs.find(q => q.key === k); return s ? s.title : k; };

// ---------- the map
function drawMap() {
  const c = $('mapc'), W = 1000, H = 660; if (c.width !== W * 2) { c.width = W * 2; c.height = H * 2; } const q = c.getContext('2d'); q.setTransform(2, 0, 0, 2, 0, 0); q.clearRect(0, 0, W, H);
  const px = lo => (lo + 168) / 340 * W * .97 + 12, py = la => (70 - la) / 124 * H + 60;
  q.fillStyle = '#5b4a6b'; LAND.split('|').forEach((r, j) => { [...r].forEach((x, k) => { const v = parseInt(x, 16); for (let b = 0; b < 4; b++) if (v & 8 >> b) { q.beginPath(); q.arc(px(-168 + (k * 4 + b) * 3.1), py(70 - j * 3.1), 2.6, 0, 7); q.fill(); } }); });
  const P = TOUR.map(s => [px(s.ll[0]), py(s.ll[1])]), F = frontier();
  for (let i = 0; i < TOUR.length - 1; i++) {                     // the route: solid behind you, dashed ahead
    const [a, b] = [P[i], P[i + 1]], far = Math.hypot(b[0] - a[0], b[1] - a[1]); q.strokeStyle = i < F ? '#ffd43a' : '#a08cb0'; q.lineWidth = i < F ? 3 : 1.6; q.setLineDash(i < F ? [] : [5, 6]);
    q.beginPath(); q.moveTo(...a); q.quadraticCurveTo((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - far * .22, ...b); q.stroke();
  }
  q.setLineDash([]);
  TOUR.forEach((s, i) => { const [x, y] = P[i], tx = s.at[0] / 100 * W, ty = s.at[1] / 100 * H; q.strokeStyle = i === stop ? '#fff6ea' : '#fff6ea66'; q.lineWidth = i === stop ? 2 : 1.2; q.beginPath(); q.moveTo(x, y); q.lineTo(tx, ty); q.stroke(); q.fillStyle = openStop(i) ? '#ffd43a' : '#a08cb0'; q.beginPath(); q.arc(x, y, 5, 0, 7); q.fill(); });
}
function openTour(i) {
  endRun(); audio(); stop = i === undefined ? frontier() : i; paintTour(); show('tour'); $('tour').scrollTop = 0; $('tour').querySelector('.gigs button:not(:disabled):not(.done)')?.focus({ preventScroll: true });
}
function paintTour() {
  const s = TOUR[stop], A = GENRES[s.album], B = BOSS[s.boss], open = openStop(stop), n = allStars(), F = frontier(), done = beaten(TOUR.length - 1);
  $('tstars').innerHTML = `<b>${n}</b> of 120 stars`; $('tprem').textContent = done ? 'The world has its sound back. Go again on a harder setting to collect every star.' : PREMISE;
  $('pins').innerHTML = TOUR.map((q, i) => `<button data-i="${i}" style="left:${q.at[0]}%;top:${q.at[1]}%;--c:${BOSS[q.boss].glow}" class="${beaten(i) ? 'won' : openStop(i) ? 'open' : 'shut'}${i === F && !done ? ' now' : ''}" aria-pressed="${i === stop}" aria-label="Stop ${i + 1}, ${q.city}${openStop(i) ? '' : ', locked'}"><img src="img/${q.boss}_a.webp" alt=""><b>${q.city}</b><small>${beaten(i) || openStop(i) ? stopStars(i) + '/12 ★' : 'Locked'}</small></button>`).join('');
  $('tview').style.backgroundImage = `linear-gradient(#17101e00 35%,#17101e),url(img/v_${s.id}_base.jpg)`;
  $('tcity').textContent = s.city; $('tsub').textContent = `Stop ${stop + 1} of 10. ${A.name}. ${s.venue}.`; $('tstory').textContent = beaten(stop) ? s.win : open ? s.intro : `Beat ${BOSS[TOUR[stop - 1].boss].name} in ${TOUR[stop - 1].city} to open this stop.`;
  const row = (k, j, lock, sub) => `<button data-n="${j}" class="${j === 3 ? 'bossgig' : ''} ${starsOf(stop, j) ? 'done' : ''}" ${lock ? 'disabled' : ''}>${j === 3 ? `<img src="img/${s.boss}_a.webp" alt="">` : `<i>${j + 1}</i>`}<span><b>${j === 3 ? 'Face-off: ' + B.name : songName(k)}</b><small>${sub}</small></span>${starRow(starsOf(stop, j))}</button>`;
  $('tgigs').innerHTML = s.gigs.map((k, j) => row(k, j, !open, 'Gig ' + (j + 1))).join('') + row(s.song, 3, !open || !bossOpen(stop), bossOpen(stop) ? `${songName(s.song)}. ${B.say}.` : `Clear ${2 - cleared(stop)} more gig${cleared(stop) === 1 ? '' : 's'} first`);
  segs('tdiffs', names(DIFF), save.diff); $('thero').innerHTML = `<canvas width="120" height="120" data-face="${save.hero}"></canvas><span>Playing as <b>${HEROES[save.hero].name}</b></span>`; face($('thero').firstElementChild, save.hero); drawMap();
}
// ---------- playing a stop: the tour borrows the mode, song and boss settings, then gives them back
function playGig(i, n) {
  const s = TOUR[i]; if (!run) run = { was: { mode: save.mode, song: save.song, boss: save.boss, fx: save.fx } };
  Object.assign(run, { i, n, venue: s.id }); save.mode = n === 3 ? 'boss' : 'solo'; save.song = n === 3 ? s.song : s.gigs[n]; save.boss = s.boss; save.fx = false; begin(false);
}
function endRun() { if (run) { Object.assign(save, run.was); run = null; store(); } }
// Turn a finished gig into stars and story. Returns what the results screen shows.
function tourResult(p, failed, a) {
  const { i, n } = run, s = TOUR[i], old = starsOf(i, n), was = bossOpen(i), won = beaten(i); let got = failed ? 0 : STARS.filter(x => a >= x).length; if (n === 3 && !failed) got = Math.max(1, got);
  if (got > old) save.tour.st[tkey(i, n)] = got; store();
  const first = n === 3 && got && !won, end = first && i === TOUR.length - 1;
  let say = n === 3 ? (got ? s.win : `${BOSS[s.boss].name} keeps the sound of ${s.city} for now. ${failed ? 'Block the glowing attacks and save your ability for the big ones.' : ''}`) : got ? (got === 3 ? `${s.city} will be talking about that one for years.` : got === 2 ? `The crowd in ${s.city} wants an encore.` : `You got through it. ${s.city} is warming up to you.`) : `Reach 60% accuracy to win over ${s.city}.`;
  if (n < 3 && !was && bossOpen(i)) say += ` ${BOSS[s.boss].name} has heard you. "${s.taunt}"`;
  let next = null;
  if (n === 3 && got && i < TOUR.length - 1) next = ['Next stop: ' + TOUR[i + 1].city, () => openTour(i + 1)];
  else if (n < 3 && got) { const m = [0, 1, 2].find(k => !starsOf(i, k)); if (bossOpen(i) && !beaten(i)) next = ['Face ' + BOSS[s.boss].name, () => playGig(i, 3)]; else if (m !== undefined) next = ['Next gig: ' + songName(s.gigs[m]), () => playGig(i, m)]; }
  return { got, head: end ? 'World Tour complete' : n === 3 ? (got ? `${s.city} is free` : `${s.city} stays silent`) : `${s.city}, gig ${n + 1}`, say, next, end };
}
function bindTour() {
  $('totour').onclick = () => openTour(); $('tback').onclick = toMenu; $('tgear').onclick = () => { openHeroes(); fromTour = true; };
  $('pins').onclick = e => { const b = e.target.closest('button'); if (b) { stop = +b.dataset.i; paintTour(); $('pins').querySelector('[aria-pressed=true]').focus(); } };
  $('tgigs').onclick = e => { const b = e.target.closest('button'); if (b && !b.disabled) playGig(stop, +b.dataset.n); };
  $('tdiffs').onclick = e => { const b = e.target.closest('button'); if (b) { save.diff = b.dataset.v; store(); paintTour(); $('tdiffs').querySelector('[aria-pressed=true]').focus(); } };
}
let fromTour = false;

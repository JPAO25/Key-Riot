'use strict';
// World Tour: ten cities, ten stolen sounds, played four times over in front of bigger and bigger crowds.
// The Club Tour is the three gigs and boss song written into each stop below. The Arena Tour is every other song on that city's
// album, so adding songs to GENRES makes the tour longer by itself. The Festival Tour is the songs under fest. On the Stadium Tour the
// boss picks any song from the album.
const LAND = '3f8e7c9f87fe0007000dffffffc0|3ffffff1c7f0001ff3fdffffffff|1fffffd9c380803bffffffffffff|7fffff03008000f3ffffffffff9c|040fff83e0000431fffffffff060|0007fff7f0000a4fffffffffe060|0007fffff80002fffffffffff800|0003ffff4c0007fffffffffff800|0001ffffa00003ff5dffffffe800|0001ffff00000f770cffffff8000|0001fffc00000e45fefffff90000|0000fffc000001c03ffffff91000|00007ff800000fe03ffffffc0000|00007f4800000ffffdfffffc0000|00003e0c00003ffffe7ffff80000|00000e0000003fffdfc7fff40000|0000062200007fffef83e7800000|000003c000007fffef8387800000|0000007000007ffff40183c00000|0000001180003ffffa0100c00000|0000000ff0003ffffe0080020000|00000003fc0008fffc0005080000|00000007fe00003ff80001380000|00000007ff00003ff00001344000|0000000fffe0003fe00000843c00|00000007ffe0001fe00000601c00|00000003ffe0001ff00000000000|00000003ffc0001ff20000006800|00000001ffc0003fe6000001ec00|00000000ffc0001fc4000007fc00|00000000ff80001fc400001ffe00|00000000fe00000f8000000fff00|00000000fe00000f8000000fff00|00000000fc0000070000000e3f00|00000001f0000000000000001e00|00000001f0000000000000000001|00000001c0000000000000000602|00000001c0000000000000000004|0000000380000000000000000000|0000000300000000000000000000';      // dry land as rows of dots, 3.1 degrees apart, from 168 west and 70 north
const TOUR = [                                                    // ll: longitude and latitude. at: where the pin sits on the map, in percent
  { id: 'honolulu', city: 'Honolulu', ll: [-157.9, 21.3], at: [9, 64], album: 0, boss: 'kraken', gigs: ['salt', 'trade', 'mango'], song: 'sunset', encore: 'bigwave', fest: { name: 'Lantern Tide Festival', gigs: ['outrigger', 'volcano'], song: 'lanai', taunt: 'You brought a whole beach. I brought the ocean.' }, hp: .74, hit: 11, venue: 'Beach stage at sunset',
    intro: 'The tide went out and took the music with it. DJ Kraken is keeping the island sound at the bottom of the bay.', taunt: 'You want the beat back? Come in, the water is deep.', again: 'Back for the deep end? The tide is bigger tonight.', win: 'The reef rings again. In the wreck of his decks you find a tour poster with ten cities on it. This was never one thief.' },
  { id: 'nashville', city: 'Nashville', ll: [-86.8, 36.2], at: [9, 13], album: 5, boss: 'dusty', gigs: ['porch', 'diesel', 'memphis'], song: 'motel', encore: 'hoedown', fest: { name: 'Riverside Jamboree', gigs: ['riverbend', 'starlit'], song: 'tumbleweed', taunt: 'High noon, big stage. Do not be late to your own funeral.' }, hp: .78, hit: 12, venue: 'Honky-tonk barn',
    intro: 'Every jukebox in town plays dust. Dusty Graves buried the songs out back and is still holding the shovel.', taunt: 'I dug a hole for you too, friend.', again: 'I climbed back out, friend. Dug it deeper this time.', win: 'The barn doors blow open and the fiddles come home. Dusty tips his hat and says the river took the rest south.' },
  { id: 'neworleans', city: 'New Orleans', ll: [-90.1, 30], at: [36, 63], album: 6, boss: 'midnight', gigs: ['lantern', 'second', 'velvet'], song: 'pepper', encore: 'swamp', fest: { name: 'Crescent Night Parade', gigs: ['sundayshout', 'mellow'], song: 'alleycat', taunt: 'A parade at midnight. Finally, something I would dance to.' }, hp: .84, hit: 13, venue: 'French Quarter street stage',
    intro: 'It has been midnight here for a week. Madame Midnight likes it quiet, and nobody has seen a parade since.', taunt: 'Hush now. The dark is my favourite song.', again: 'You brought the sun. I brought a bigger night.', win: 'The sun comes up on a second line ten blocks long. Behind her mask was a letter, sealed in red wax with an M.' },
  { id: 'mexico', city: 'Mexico City', ll: [-99.1, 19.4], at: [23, 82], album: 7, boss: 'calavera', gigs: ['cumbia', 'rio', 'salsa'], song: 'fuego', encore: 'bahia', fest: { name: 'Marigold Fair', gigs: ['andes', 'bachata'], song: 'merengue', taunt: 'Every ghost I know bought a ticket.' }, hp: .88, hit: 14, venue: 'Plaza of marigolds',
    intro: 'Don Calavera throws a party that never ends and never lets a song leave. The dancers are very tired.', taunt: 'Stay. Everyone stays.', again: 'You missed the second party. Nobody misses the second party.', win: 'The Don laughs, bows, and lets the plaza sleep at last. He owed a favour, he says, to a man with a baton.' },
  { id: 'newyork', city: 'New York', ll: [-74, 40.7], at: [25, 13], album: 4, boss: 'tick', gigs: ['corner', 'rain', 'cruise'], song: 'drill', encore: 'satellite', fest: { name: 'Five Boroughs Block Fest', gigs: ['nightbus', 'freight'], song: 'brassknuckle', taunt: 'You have one set. I am counting every second of it.' }, hp: .94, hit: 15, venue: 'Rooftop under the clock tower',
    intro: 'Tick Tyrant wound the city so tight that nobody has time to listen. The beat runs exactly on schedule and means nothing.', taunt: 'You are late. You have always been late.', again: 'I have rebuilt the clock. You have less time.', win: 'The big clock stops, and for once nobody minds. Half the world has its sound back. The next ticket is for London.' },
  { id: 'london', city: 'London', ll: [-.1, 51.5], at: [41, 13], album: 3, boss: 'woof', gigs: ['volt', 'gravel', 'thunder'], song: 'iron', encore: 'cathedral', fest: { name: 'Thunder in the Park', gigs: ['lastexit', 'embers'], song: 'rustbelt', taunt: 'BIGGER. FIELD. LOUDER.' }, hp: .98, hit: 16, venue: 'Old power station',
    intro: 'The Woofer has plugged himself into the grid. Every guitar in the city hums one note, and it is his.', taunt: 'LOUDER.', again: 'LOUDER. AGAIN.', win: 'The furnaces go cold and the amps go hot. Under the wreck is a score sheet for ten players. You have met six.' },
  { id: 'paris', city: 'Paris', ll: [2.35, 48.9], at: [52, 64], album: 1, boss: 'disco', gigs: ['light', 'skate', 'glitter'], song: 'strut', encore: 'velcro', fest: { name: 'Festival of Light', gigs: ['cassette', 'soda'], song: 'mirrorball', taunt: 'A thousand lamps, and every one of them is pointed at me.' }, hp: 1.03, hit: 17, venue: 'Hall of mirrors',
    intro: 'The Mirror King took the colour out of the city so that he would be the only thing shining in it.', taunt: 'Look closely. All of these are me.', again: 'I bought new mirrors. You look tired in every one.', win: 'Ten thousand mirrors break and every one of them lets go of a chorus. He says only the Maestro could play them all.' },
  { id: 'berlin', city: 'Berlin', ll: [13.4, 52.5], at: [57, 13], album: 2, boss: 'static', gigs: ['neon', 'solar', 'concrete'], song: 'wobble', encore: 'protocol', fest: { name: 'Signal Open Air', gigs: ['sunken', 'glasshouse'], song: 'overclock', taunt: 'Broadcasting live. To everyone. Forever.' }, hp: 1.08, hit: 18, venue: 'Warehouse of televisions',
    intro: 'Lord Static owns every screen and every signal. Turn on a radio and it looks back at you.', taunt: 'No signal. No signal. No signal.', again: 'Signal restored. All channels. All me.', win: 'The screens cut to colour bars, then to dancing. One last picture shows a full opera house, waiting. First, a detour east.' },
  { id: 'tokyo', city: 'Tokyo', ll: [139.7, 35.7], at: [90, 17], album: 8, boss: 'ronin', gigs: ['shrine', 'shibuya', 'kaiju'], song: 'sakura', encore: 'bossrush', fest: { name: 'Neon Summer Matsuri', gigs: ['dungeon', 'idol'], song: 'mecha', taunt: 'No rooftops left. We finish it under fireworks.' }, hp: 1.14, hit: 19, venue: 'Neon shrine street',
    intro: 'Neon Ronin has guarded the shrine since the arcades went silent. No masters, no mercy, a very sharp guitar.', taunt: 'One cut. One chord.', again: 'You returned my blade. Now meet its edge.', win: 'The Ronin lowers the blade and hands it to you, hilt first. Vienna, says the Ronin. He is already tuning up.' },
  { id: 'vienna', city: 'Vienna', ll: [16.4, 48.2], at: [68, 64], album: 9, boss: 'maestro', gigs: ['palace', 'marionette', 'fugue'], song: 'crescendo', encore: 'citadel', fest: { name: 'The Grand Summer Gala', gigs: ['toybox', 'northern'], song: 'galleon', taunt: 'Open air. How vulgar. I shall conduct the weather.' }, hp: 1.22, hit: 21, venue: 'Grand opera house',
    intro: 'Nine thieves, one conductor. The Maestro wants all the music in the world to play one piece, his, forever.', taunt: 'Sit. The orchestra has been waiting for its soloist.', again: 'An encore. How generous of you to come and lose it.', win: 'The last note is yours. The baton snaps, the doors open, and ten cities start playing at once, all of it different.' }];
const PREMISE = 'Ten bosses have stolen the sound of ten cities. Take your band on the road and win it back, one face-off at a time.';
// id: what stars are filed under, so it never changes. hp, hit: how much tougher and harder-hitting bosses are. gap: seconds between their attacks. extra: attacks borrowed from other bosses.
const LEGS = [
  { id: 0, name: 'Club Tour', min: 'easy', hp: 1, hit: 1, gap: 15, extra: 0, stars: [60, 80, 92], rule: 'Three gigs and a boss in every city. Clear two gigs to face the boss.' },
  { id: 1, name: 'Arena Tour', min: 'medium', hp: 1.12, hit: 1.15, gap: 12, extra: 1, stars: [65, 84, 94], rule: 'New songs, bigger crowds, tougher bosses with a new attack. Medium or higher. Clear every gig to face the boss.' },
  { id: 3, name: 'Festival Tour', min: 'medium', hp: 1.18, hit: 1.22, gap: 11, extra: 2, stars: [68, 86, 95], rule: 'Open-air shows with thirty new songs. Bosses know two new tricks. Medium or higher. Clear both gigs to face the boss.' },
  { id: 2, name: 'Stadium Tour', min: 'hard', hp: 1.25, hit: 1.3, gap: 10, extra: 3, stars: [70, 87, 96], rule: 'Ten face-offs in a row on Hard or higher. The boss picks the song, attacks more often and knows three new tricks.' }];
const TRICKS = ['rush', 'flicker', 'tiny', 'glitch', 'tempo', 'lights'], ONE = -1;   // ONE stands for the boss where a gig number would go
const CLUB = 0, ARENA = 1, STADIUM = 2, FESTIVAL = 3;               // the ids above
let run = null, stop = 0, leg = 0;                                // the gig being played, and the city and tour open on the map
const DK = Object.keys(DIFF), tdiff = (l = leg) => DK[Math.max(DK.indexOf(save.diff), DK.indexOf(LEGS[l].min))];
const plan = LEGS.map(L => TOUR.map((s, i) => {                   // what is played at each stop of each tour
  const all = GENRES[s.album].songs, F = s.fest, rest = all.filter(k => k !== s.song && !s.gigs.includes(k) && k !== F.song && !F.gigs.includes(k)), last = rest.includes(s.encore) ? s.encore : rest[rest.length - 1];
  const set = { [CLUB]: [s.gigs, s.song, s.taunt], [ARENA]: [rest.filter(k => k !== last), last, s.again], [FESTIVAL]: [F.gigs, F.song, F.taunt], [STADIUM]: [[], null, 'Whole city is watching. My song this time.'] }[L.id];
  const B = BOSS[s.boss], atk = [...B.atk, ...[...TRICKS.slice(i % 6), ...TRICKS.slice(0, i % 6)].filter(k => !B.atk.includes(k)).slice(0, L.extra)];
  return { gigs: set[0], song: set[1], pool: all, hp: s.hp * L.hp, hit: s.hit * L.hit, atk, gap: L.gap, taunt: set[2] };
}));
const stopAt = (i, l = leg) => plan[l][i];
const tkey = (i, n, l = leg) => n === ONE ? `boss${LEGS[l].id}-${TOUR[i].id}` : stopAt(i, l).gigs[n];
{ // stars used to be filed by city and gig number; now by song, so new songs can join a stop
  const old = save.tour && save.tour.st, t = save.tour = { won: {}, ...save.tour }; delete t.st;
  if (old) TOUR.forEach((s, i) => { for (let n = 0; n < 4; n++) if (old[s.id + n]) t.won[tkey(i, n === 3 ? ONE : n, 0)] = old[s.id + n]; });
}
const starsOf = (i, n, l = leg) => save.tour.won[tkey(i, n, l)] || 0;
const gigNos = (i, l = leg) => stopAt(i, l).gigs.map((_, n) => n), bossNeeds = (i, l = leg) => l === 0 ? Math.min(2, stopAt(i, l).gigs.length) : stopAt(i, l).gigs.length;
const beaten = (i, l = leg) => starsOf(i, ONE, l) > 0, openLeg = l => l === 0 || beaten(TOUR.length - 1, l - 1) || each(l, stopStars) > 0, openStop = (i, l = leg) => openLeg(l) && (i === 0 || beaten(i - 1, l));
const cleared = (i, l = leg) => gigNos(i, l).filter(n => starsOf(i, n, l)).length, bossOpen = (i, l = leg) => beaten(i, l) || cleared(i, l) >= bossNeeds(i, l);
const stopStars = (i, l = leg) => [...gigNos(i, l), ONE].reduce((a, n) => a + starsOf(i, n, l), 0), stopMax = (i, l = leg) => 3 * (stopAt(i, l).gigs.length + 1);
const each = (l, f) => TOUR.reduce((a, _, i) => a + f(i, l), 0), allStars = () => LEGS.reduce((a, _, l) => a + each(l, stopStars), 0), maxStars = LEGS.reduce((a, _, l) => a + each(l, stopMax), 0);
const frontier = (l = leg) => { const i = TOUR.findIndex((_, k) => !beaten(k, l)); return i < 0 ? TOUR.length - 1 : i; };
const legNow = () => { const l = LEGS.findIndex((_, k) => !beaten(TOUR.length - 1, k)); return l < 0 ? LEGS.length - 1 : l; };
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
function openTour(i, l) {
  endRun(); audio(); leg = l === undefined ? legNow() : l; stop = i === undefined ? frontier() : i; paintTour(); show('tour'); $('tour').scrollTop = 0; $('tour').querySelector('.gigs button:not(:disabled):not(.done)')?.focus({ preventScroll: true });
}
function paintTour() {
  const s = TOUR[stop], Q = stopAt(stop), L = LEGS[leg], A = GENRES[s.album], B = BOSS[s.boss], open = openStop(stop), F = frontier(), done = beaten(TOUR.length - 1);
  $('tstars').innerHTML = `<b>${allStars()}</b> of ${maxStars} stars`; $('tprem').textContent = beaten(TOUR.length - 1, LEGS.length - 1) ? 'Four tours, ten cities, one band. There is nobody left to beat but your own scores.' : PREMISE;
  $('tlegs').innerHTML = LEGS.map((q, l) => `<button data-l="${l}" aria-pressed="${l === leg}" class="${openLeg(l) ? '' : 'shut'}"><b>${q.name.replace(' Tour', '')}</b><small>${openLeg(l) ? `${each(l, stopStars)}/${each(l, stopMax)} ★` : `Finish the ${LEGS[l - 1].name}`}</small></button>`).join('');
  $('trule').textContent = L.rule + ` Stars at ${L.stars.join('%, ')}% accuracy.`;
  $('pins').innerHTML = TOUR.map((q, i) => `<button data-i="${i}" style="left:${q.at[0]}%;top:${q.at[1]}%;--c:${BOSS[q.boss].glow}" class="${beaten(i) ? 'won' : openStop(i) ? 'open' : 'shut'}${i === F && !done && openLeg(leg) ? ' now' : ''}" aria-pressed="${i === stop}" aria-label="Stop ${i + 1}, ${q.city}${openStop(i) ? '' : ', locked'}"><img src="img/${q.boss}_a.webp" alt=""><b>${q.city}</b><small>${beaten(i) || openStop(i) ? stopStars(i) + '/' + stopMax(i) + ' ★' : 'Locked'}</small></button>`).join('');
  $('tview').style.backgroundImage = `linear-gradient(#17101e00 35%,#17101e),url(img/v_${s.id}_base.jpg)`;
  const before = !openLeg(leg) ? `Finish the ${LEGS[leg - 1].name} to open this one.` : `Beat ${stop ? BOSS[TOUR[stop - 1].boss].name + ' in ' + TOUR[stop - 1].city : ''} to open this stop.`;
  $('tcity').textContent = s.city; $('tsub').textContent = `Stop ${stop + 1} of ${TOUR.length}. ${A.name}. ${L.id === FESTIVAL ? s.fest.name : s.venue}.`; $('tstory').textContent = !open ? before : beaten(stop) ? winText(s, L.id) : introText(s, L.id);
  const row = (n, title, sub, lock) => `<button data-n="${n}" class="${n === ONE ? 'bossgig' : ''} ${starsOf(stop, n) ? 'done' : ''}" ${lock ? 'disabled' : ''}>${n === ONE ? `<img src="img/${s.boss}_a.webp" alt="">` : `<i>${n + 1}</i>`}<span><b>${title}</b><small>${sub}</small></span>${starRow(starsOf(stop, n))}</button>`;
  const left = bossNeeds(stop) - cleared(stop), tricks = Q.atk.slice(B.atk.length).map(k => EFF[k].name.toLowerCase());
  $('tgigs').innerHTML = Q.gigs.map((k, n) => row(n, songName(k), 'Gig ' + (n + 1), !open)).join('') + row(ONE, 'Face-off: ' + B.name, bossOpen(stop) ? `${Q.song ? songName(Q.song) : 'Mystery song'}. ${B.say}${tricks.length ? ', plus ' + tricks.join(', ').replace(/, ([^,]*)$/, ' and $1') : ''}.` : `Clear ${left} more gig${left === 1 ? '' : 's'} first`, !open || !bossOpen(stop));
  segs('tdiffs', names(DIFF), tdiff()); [...$('tdiffs').children].forEach(b => { b.disabled = DK.indexOf(b.dataset.v) < DK.indexOf(L.min); });
  $('thero').innerHTML = `<canvas width="120" height="120" data-face="${save.hero}"></canvas><span>Playing as <b>${HEROES[save.hero].name}</b></span>`; face($('thero').firstElementChild, save.hero); drawMap();
}
const introText = (s, id) => id === CLUB ? s.intro : id === FESTIVAL ? `The ${s.fest.name.replace(/^The /, '')} has given you the headline slot, and ${BOSS[s.boss].name} has turned up to take it. "${s.fest.taunt}"` : id === ARENA ? `${BOSS[s.boss].name} wants a rematch, and ${s.city} has sold out a bigger room for it. "${s.again}"` : `Every seat in ${s.city} is taken. ${BOSS[s.boss].name} picks the song, and you find out which when it starts.`;
const winText = (s, id) => id === CLUB ? s.win : id === FESTIVAL ? `The last chord rolls out over the field and ${s.city} sings it back. ${BOSS[s.boss].name} is in the front row, clapping on the wrong beat.` : id === ARENA ? `${BOSS[s.boss].name} shakes your hand this time. The posters in ${s.city} are being reprinted with your name on top.` : `${s.city} will not stop singing. ${BOSS[s.boss].name} has asked for your autograph.`;
// ---------- playing a stop: the tour borrows the mode, song, boss and difficulty settings, then gives them back
function playGig(i, n, l = leg) {
  const s = TOUR[i], Q = stopAt(i, l), d = tdiff(l); if (!run) run = { was: { mode: save.mode, song: save.song, boss: save.boss, fx: save.fx, diff: save.diff } };
  Object.assign(run, { i, n, leg: l, venue: s.id, foe: Q }); save.mode = n === ONE ? 'boss' : 'solo'; save.boss = s.boss; save.fx = false; save.diff = d;
  const pool = Q.pool.filter(k => k !== run.last); save.song = n === ONE ? Q.song || (run.last = pool[Math.floor(Math.random() * pool.length)]) : Q.gigs[n]; begin(false);
}
function endRun() { if (run) { Object.assign(save, run.was); run = null; store(); } }
// Turn a finished gig into stars and story. Returns what the results screen shows.
function tourResult(p, failed, a) {
  const { i, n, leg: l } = run, s = TOUR[i], L = LEGS[l], boss = n === ONE, last = i === TOUR.length - 1, B = BOSS[s.boss].name, old = starsOf(i, n, l), was = bossOpen(i, l), won = beaten(i, l); let got = failed ? 0 : L.stars.filter(x => a >= x).length; if (boss && !failed) got = Math.max(1, got);
  if (got > old) save.tour.won[tkey(i, n, l)] = got; store();
  const first = boss && got && !won, end = first && last;
  let say = boss ? (got ? winText(s, L.id) : `${B} keeps the sound of ${s.city} for now. ${failed ? 'Block the glowing attacks and save your ability for the big ones.' : ''}`) : got ? (got === 3 ? `${s.city} will be talking about that one for years.` : got === 2 ? `The crowd in ${s.city} wants an encore.` : `You got through it. ${s.city} is warming up to you.`) : `Reach ${L.stars[0]}% accuracy to win over ${s.city}.`;
  if (!boss && !was && bossOpen(i, l)) say += ` ${B} has heard you. "${stopAt(i, l).taunt}"`;
  if (end && LEGS[l + 1]) say += ` The ${LEGS[l + 1].name} is open.`;
  let next = null;
  if (boss && got && !last) next = ['Next stop: ' + TOUR[i + 1].city, () => openTour(i + 1, l)];
  else if (end && LEGS[l + 1]) next = [`Start the ${LEGS[l + 1].name}`, () => openTour(0, l + 1)];
  else if (!boss && got) { const m = gigNos(i, l).find(k => !starsOf(i, k, l)); if (bossOpen(i, l) && !beaten(i, l)) next = ['Face ' + B, () => playGig(i, ONE, l)]; else if (m !== undefined) next = ['Next gig: ' + songName(stopAt(i, l).gigs[m]), () => playGig(i, m, l)]; }
  return { got, head: end ? L.name + ' complete' : boss ? (got ? (l ? `${B} beaten again` : `${s.city} is free`) : `${s.city} stays silent`) : `${s.city}, gig ${n + 1}`, say, next, end };
}
function bindTour() {
  $('totour').onclick = () => openTour(); $('tback').onclick = toMenu; $('tgear').onclick = () => { openHeroes(); fromTour = true; };
  $('tlegs').onclick = e => { const b = e.target.closest('button'); if (b) { leg = +b.dataset.l; stop = openLeg(leg) ? frontier() : 0; paintTour(); $('tlegs').querySelector('[aria-pressed=true]').focus(); } };
  $('pins').onclick = e => { const b = e.target.closest('button'); if (b) { stop = +b.dataset.i; paintTour(); $('pins').querySelector('[aria-pressed=true]').focus(); } };
  $('tgigs').onclick = e => { const b = e.target.closest('button'); if (b && !b.disabled) playGig(stop, +b.dataset.n); };
  $('tdiffs').onclick = e => { const b = e.target.closest('button'); if (b && !b.disabled) { save.diff = b.dataset.v; store(); paintTour(); $('tdiffs').querySelector('[aria-pressed=true]').focus(); } };
}
let fromTour = false;

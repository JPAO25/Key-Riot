'use strict';
// The face-off: your band on the left, the boss and crew on the right, the highway between them.
const VEN = {}, SHEET = {}, crewArt = {};
const pic = src => new Promise(ok => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = src; });
const venue = k => VEN[k] || (VEN[k] = Promise.all(['base', 'beam', 'wall', 'spot'].map(x => pic(`img/v_${k}_${x}.jpg`))).then(([base, beam, wall, spot]) => (VEN[k].now = { base, beam, wall, spot })));
const sheet = k => SHEET[k] || (SHEET[k] = pic(`img/f_${k}.webp`).then(i => (SHEET[k].now = i)));
const DUEL_LEAD = 3.2;                                             // seconds of entrance before the count-in
// A dimmed copy of a player for the back row, washed in a colour.
function shade(src, sx, sy, sw, sh, k, col) {
  const c = document.createElement('canvas'); c.width = Math.round(sw * k); c.height = Math.round(sh * k); const q = c.getContext('2d'); q.drawImage(src, sx, sy, sw, sh, 0, 0, c.width, c.height);
  q.globalCompositeOperation = 'source-atop'; q.globalAlpha = .28; q.fillStyle = col; q.fillRect(0, 0, c.width, c.height); q.globalAlpha = .42; q.fillStyle = '#0a0614'; q.fillRect(0, 0, c.width, c.height); return c;
}
async function loadDuel(bossKey, hero) {
  const mates = Object.keys(HEROES).filter(k => k !== hero), pickd = [mates[0], mates[2]];
  await Promise.all([venue(BOSS[bossKey].stage), sheet(bossKey), sheet('crew1'), sheet('crew2'), ...pickd.map(dressHero)]);
  const id = pickd.map(k => comp[k].id).join() + bossKey; if (crewArt.id === id) return;
  crewArt.id = id; crewArt.mates = pickd.map(k => [0, 2, 4].map(s => shade(posed(k, s, 1), 90, 0, 520, 700, .72, HEROES[hero].c)));
  crewArt.crew = ['crew1', 'crew2'].map(k => { const [cw, ch] = FULL[k], im = SHEET[k].now; return im && [0, 2, 4].map(s => shade(im, s * cw, 0, cw, ch, .72, BOSS[bossKey].glow)); });
}
// Hero pictures show 2.166 m in 700 pixels; the boss sheets show 336 pixels to the metre.
function duelSpot() {
  const gap = geo.cx - geo.ext * 1.1, slim = gap < 170;
  if (slim) { const size = Math.min(h * .36, w * .62); return { slim, size, lx: w * .2, rx: w * .8, feet: h * .455 }; }
  const size = Math.min(h * .74, gap * 1.75); return { slim, size, lx: gap * .56, rx: w - gap * .56, feet: h * .93 };
}
function drawFull(k, frame, x, feet, size, a = 1, white = 0) {     // a boss, mirrored so the two necks point at each other
  const im = SHEET[k] && SHEET[k].now; if (!im) return; const [cw, ch, ax, ay] = FULL[k], m = size / 2.166 / 336;
  g.save(); g.globalAlpha = a; g.translate(x, feet); g.scale(-1, 1); g.drawImage(im, frame * cw, 0, cw, ch, -ax * m, -ay * m, cw * m, ch * m);
  if (white > .02) { g.globalAlpha = a * white; g.globalCompositeOperation = 'lighter'; g.drawImage(im, frame * cw, 0, cw, ch, -ax * m, -ay * m, cw * m, ch * m); } g.restore();
}
function cone(x, top, feet, r, col, a) {
  const q = g.createLinearGradient(0, top, 0, feet); q.addColorStop(0, col + '00'); q.addColorStop(.35, col + '40'); q.addColorStop(1, col + '14'); g.globalAlpha = a; g.fillStyle = q; g.beginPath(); g.moveTo(x - r * .16, top); g.lineTo(x + r * .16, top); g.lineTo(x + r, feet); g.lineTo(x - r, feet); g.fill();
  const e = g.createRadialGradient(0, 0, 0, 0, 0, r); e.addColorStop(0, col + 'aa'); e.addColorStop(1, col + '00'); g.save(); g.translate(x, feet); g.scale(1, .16); g.fillStyle = e; g.fillRect(-r, -r, 2 * r, 2 * r); g.restore(); g.globalAlpha = 1;
}
const wave = b => { const f = b - Math.floor(b), up = Math.floor(b) % 2; return Math.round((up ? 1 - Math.min(1, f * 2.4) : Math.min(1, f * 2.4)) * 4); };
function drawDuel(t, beat) {
  const b = G.boss, p = G.P[0], H = HEROES[p.hero]; layout(p); const f = duelSpot(), s = f.size, back = f.feet - (f.slim ? h * .012 : h * .05), pow = calm ? .6 : .55 + .45 * Math.exp(-(beat - Math.floor(beat)) * 3);
  const mad = b.W.some(a => !a.done && t > a.from - .4 && t < a.t + .2), hitAt = t - b.act, atk = hitAt >= 0 && hitAt < .95, reel = b.finT !== null && b.deadAt === null, dead = b.deadAt === null ? 0 : Math.max(0, Math.min(1, (t - b.deadAt) / 1.5));
  if (!f.slim) {
    const st = [0, 1, 2, 1][Math.floor(beat * 2) & 3], ms_ = s * .80; g.globalAlpha = 1;
    (crewArt.mates || []).forEach((m, i) => { const im = m[(st + i) % 3], x = f.lx + (i ? .30 : -.27) * s, W_ = ms_ * 520 / 700; g.drawImage(im, x - W_ / 2, back - ms_ * .94, W_, ms_); });
    (crewArt.crew || []).forEach((m, i) => { if (!m) return; const k = ['crew1', 'crew2'][i], [cw, ch, ax, ay] = FULL[k], u = ms_ / 2.166 / 336, x = f.rx + (i ? -.30 : .27) * s; g.save(); g.globalAlpha = 1 - dead; g.translate(x, back); g.scale(-1, 1); g.drawImage(m[(st + i + 1) % 3], -ax * u, -ay * u, cw * u, ch * u); g.restore(); });
  }
  const rage = b.mad && b.finT === null ? 1 : 0, tone = rage ? '#ff3a1a' : b.glow;
  cone(f.lx, -h * .02, f.feet, s * .36, H.c, pow); cone(f.rx, -h * .02, f.feet, s * .36, tone, (mad || rage ? 1.25 * pow : pow) * (1 - dead));
  const gl = g.createRadialGradient(f.rx, f.feet - s * .45, 0, f.rx, f.feet - s * .45, s * .5); gl.addColorStop(0, tone + (mad || rage ? '88' : '40')); gl.addColorStop(1, tone + '00'); g.globalAlpha = 1 - dead; g.fillStyle = gl; g.fillRect(f.rx - s * .5, f.feet - s, s, s); g.globalAlpha = 1;
  const come = calm ? 1 : Math.min(1, Math.max(0, (t + 4 * G.beat + DUEL_LEAD) / .7)), slide = (1 - (1 - (1 - come) ** 3)) * w * .4;
  drawHeroAt(p, t, -slide); if (rage) embers(t, f, Math.min(1, t - b.fury));
  const hit = calm ? 0 : Math.max(0, 1 - (t - b.hurt) * 7), lunge = atk && !calm ? Math.sin(Math.min(1, hitAt / .6) * Math.PI) * s * .05 : 0;
  g.save(); if (dead || reel) { g.translate(f.rx, f.feet); g.rotate(dead * dead * 1.35 + (reel && !calm ? Math.sin(t * 5) * .05 : 0)); g.translate(-f.rx, -f.feet); }
  drawFull(b.key, atk ? 5 : dead || t < -4 * G.beat - .2 ? 2 : G.duel && b.finT === null ? bossPick(t, b) : wave(beat * 2 * (mad || rage ? 2 : 1)), f.rx + slide + Math.sin(t * 60) * hit * s * .008, f.feet - lunge, s, 1 - dead * dead, hit * .22); g.restore();
  bolts(t, f, b, H);
}
// Sparks rising behind a furious boss, on its own side only.
function embers(t, f, a) {
  g.save(); g.globalCompositeOperation = 'lighter'; g.fillStyle = '#ff8a2a';
  for (let i = 0; i < 26; i++) { const u = calm ? i * .377 % 1 : (t * (.22 + .16 * (i * .618 % 1)) + i * .377) % 1, x = f.rx + ((i * .7548 % 1) - .5) * f.size * .8 + Math.sin(t * 1.7 + i) * f.size * .015, r = f.size * (.004 + .005 * (i * .43 % 1)); g.globalAlpha = Math.max(0, a) * Math.sin(u * Math.PI) * .8; g.beginPath(); g.arc(x, f.feet - u * f.size * 1.02, r, 0, 7); g.fill(); }
  g.restore();
}
function drawHeroAt(p, t, dx) { g.save(); g.translate(dx, 0); drawHero(p, t); g.restore(); }
// Attacks never cross the note highway. Each one rises above its own side, then drops on the other fighter from overhead.
function bolts(t, f, b, H) {
  const s = f.size, waist = f.feet - s * .46, head = f.feet - s * .9, sky = f.slim ? head - s * .22 : Math.max(h * .12, f.feet - s * 1.16);
  const streak = (x, y0, y1, r, col, a) => {                       // a soft vertical trail with its bright end at y1
    if (a <= .01) return; const q = g.createLinearGradient(0, y0, 0, y1); q.addColorStop(0, col + '00'); q.addColorStop(1, col); g.globalAlpha = a * .7; g.fillStyle = q; g.fillRect(x - r * .22, Math.min(y0, y1), r * .44, Math.abs(y1 - y0));
    const e = g.createRadialGradient(x, y1, 0, x, y1, r); e.addColorStop(0, '#ffffff'); e.addColorStop(.3, col); e.addColorStop(1, col + '00'); g.globalAlpha = a; g.fillStyle = e; g.fillRect(x - r, y1 - r, 2 * r, 2 * r);
  };
  const send = (k, from, to, col, r, a) => {                       // first half up, second half down
    if (k < 0 || k > 1) return;
    if (k < .45) { const u = k / .45, y = waist + (sky - waist) * u; streak(from, Math.min(waist, y + s * .24), y, r, col, a * (1 - u * u)); }
    else { const u = (k - .45) / .55, y = sky + (waist - sky) * u * u; streak(to, Math.max(sky, y - s * .30), y, r, col, a * Math.min(1, u * 4, (1 - u) * 5)); }
  };
  b.bolts = b.bolts.filter(q => t - q.at < .5 && t >= q.at); g.save(); g.globalCompositeOperation = 'lighter';
  for (const q of b.bolts) send((t - q.at) / .5, f.lx + s * .1, f.rx, H.c, s * (q.big ? .12 : .035), q.big ? .9 : .45);
  send((t - b.act) / .6, f.rx, f.lx, b.glow, s * .13, .9); g.restore();
}
// The entrance: names and a big VS before the count-in.
function versusCard(t) {
  const b = G.boss, p = G.P[0], H = HEROES[p.hero], from = -4 * G.beat - DUEL_LEAD, a = Math.min(1, Math.max(0, (t - from) / .3), Math.max(0, (-4 * G.beat - t) / .35)); if (a <= 0) return;
  g.save(); const f = duelSpot(), y = f.slim ? h * .66 : h * .5, px = Math.min(h * .2, w * .16), bang = calm ? 1 : 1 + 1.6 * Math.exp(-(t - from) * 7);
  const strip = (x0, x1, col, al) => { const q = g.createLinearGradient(x0, 0, x1, 0); q.addColorStop(0, col + '00'); q.addColorStop(1, col + 'd0'); g.globalAlpha = a * al; g.fillStyle = q; g.beginPath(); g.moveTo(x0, y - px * .32); g.lineTo(x1, y - px * .32); g.lineTo(x1, y + px * .32); g.lineTo(x0, y + px * .32); g.fill(); };
  strip(w * .18, w / 2, H.c, .8); strip(w * .82, w / 2, b.glow, .8); g.textBaseline = 'middle';
  const nm = Math.min(px * .3, w * .034); g.textAlign = 'right'; shout(H.name, w / 2 - px * .82, y, nm, '#fff6ea', a); g.textAlign = 'left'; shout(b.name, w / 2 + px * .82, y, nm, '#fff6ea', a);
  g.textAlign = 'center'; g.translate(w / 2, y); g.scale(bang, bang); shout('VS', 0, 0, px * .62, '#ffd43a', a); g.setTransform(cv.width / w, 0, 0, cv.height / h, 0, 0);
  g.textBaseline = 'alphabetic'; if (run) shout(`${TOUR[run.i].city}. "${stopAt(run.i, run.leg).taunt}"`, w / 2, y + px * .68, Math.min(24, w * .024), '#ffe9b8', a); g.restore(); g.textAlign = 'center';
}
function duelHud() {                                             // fighter-style bars along the top
  const b = G.boss, p = G.P[0]; $('dn0').textContent = HEROES[p.hero].name; $('dn1').textContent = b.name; $('duel').style.setProperty('--a', HEROES[p.hero].c); $('duel').style.setProperty('--b', b.glow); $('dp1').src = `img/${b.key}_a.webp`; face($('dp0'), p.hero);
}

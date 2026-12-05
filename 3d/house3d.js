// BLOCKMINE 3D: the house at the surface, on points only. A pantry the family eats from every day, a stove that burns coal
// the miner carried up, a roof mended with iron he carried up. Nothing here touches the mine: no bell, percentage, speed
// or payout is read or changed, and nothing here ever adds a point. Every number is in RULES.house (rules3d.js).
// What happens when the pantry stays empty is NOT decided: the family only shows as hungry.
(function (root) {
  // a calendar day as the player's own clock names it, and the whole days between two of them
  const dayKey = (d) => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  const dayNumber = (key) => { const [y, m, d] = String(key).split('-').map(Number); return Date.UTC(y, m - 1, d) / 86400000; };

  function House(R, saved, today) {
    const H = R.house;
    const h = Object.assign({ day: today, pantry: 0, coal: 0, iron: 0, fed: true, warm: true, roofDays: 0 }, saved || {});

    // a store the house uses up day by day: how many of `days` it covers, and what is left
    const use = (stock, perDay, days) => { const covered = Math.min(days, Math.floor(stock / perDay)); return { covered, left: stock - covered * perDay }; };

    // the days since the saved date, whether or not the game was opened on them. A clock set back costs and gives nothing.
    h.advance = (now) => {
      const days = Number.isFinite(dayNumber(h.day)) ? dayNumber(now) - dayNumber(h.day) : 0;
      if (!Number.isFinite(dayNumber(h.day))) h.day = now;
      if (!(days > 0)) return null;
      const food = use(h.pantry, H.portionsPerDay, days), fire = use(h.coal, H.coalPerDay, days);
      h.pantry = food.left; h.coal = fire.left;
      h.fed = food.covered === days; h.warm = fire.covered === days;
      h.roofDays += days; h.day = now;
      return { days, hungry: days - food.covered, cold: days - fire.covered };
    };
    // food or coal brought in on a day that went without is used at once
    h.settle = () => {
      if (!h.fed && h.pantry >= H.portionsPerDay) { h.pantry -= H.portionsPerDay; h.fed = true; }
      if (!h.warm && h.coal >= H.coalPerDay) { h.coal -= H.coalPerDay; h.warm = true; }
    };
    // food is bought from the Order; the money is split as for a lamp (Purse.buyFood)
    h.buyFood = (purse, eco, portions) => { if (!purse.buyFood(eco, portions)) return false; h.pantry += portions; h.settle(); return true; };
    // what was carried past the hatch: coal for the stove, iron for the roof (other minerals do not concern the house)
    h.store = (minerals) => { h.coal += minerals.coal || 0; h.iron += minerals.iron || 0; h.settle(); };
    h.leaking = () => h.roofDays >= H.roofSoundDays;
    h.canMend = () => h.leaking() && h.iron >= H.ironPerRepair;
    h.mend = () => { if (!h.canMend()) return false; h.iron -= H.ironPerRepair; h.roofDays = 0; return true; };
    h.toJSON = () => ({ day: h.day, pantry: h.pantry, coal: h.coal, iron: h.iron, fed: h.fed, warm: h.warm, roofDays: h.roofDays });
    return h;
  }

  // ---------- the picture: one dim room, drawn in code. Backs and shadows only; no face is shown ----------
  function draw(x, W, H, s, t) {
    const warm = s.warm, glow = warm ? 0.86 + 0.08 * Math.sin(t * 7.3) + 0.06 * Math.sin(t * 17.1) : 0;
    const rect = (a, b, w, h, c) => { x.fillStyle = c; x.fillRect(a, b, w, h); };
    const poly = (pts, c) => { x.fillStyle = c; x.beginPath(); pts.forEach((p, i) => (i ? x.lineTo(p[0], p[1]) : x.moveTo(p[0], p[1]))); x.closePath(); x.fill(); };
    const light = (a, b, r, rgb, k) => { const g = x.createRadialGradient(a, b, 0, a, b, r); g.addColorStop(0, 'rgba(' + rgb + ',' + k + ')'); g.addColorStop(1, 'rgba(' + rgb + ',0)'); x.fillStyle = g; x.fillRect(a - r, b - r, 2 * r, 2 * r); };
    const floor = 250;
    // wall planks and floor
    rect(0, 0, W, H, warm ? '#17100b' : '#0e0f12');
    for (let i = 0; i < W; i += 34) { rect(i, 40, 32, floor - 40, (i / 34) % 3 === 0 ? 'rgba(255,225,190,.028)' : 'rgba(255,225,190,.014)'); rect(i + 32, 40, 2, floor - 40, 'rgba(0,0,0,.55)'); }
    rect(0, floor, W, H - floor, warm ? '#120c08' : '#0a0b0d');
    for (let j = floor + 12; j < H; j += 15) rect(0, j, W, 1.5, 'rgba(0,0,0,.6)');
    // the window: night and rain
    rect(52, 78, 92, 96, '#090a0d'); rect(56, 82, 84, 88, '#161c28');
    x.strokeStyle = 'rgba(150,165,190,.3)'; x.lineWidth = 1; x.beginPath();
    for (let i = 0; i < 26; i++) { const a = 58 + (i * 37) % 80, b = 84 + ((i * 53 + t * 120) % 74); x.moveTo(a, b); x.lineTo(a - 3, b + 10); }
    x.stroke(); rect(96, 82, 4, 88, '#090a0d'); rect(56, 123, 84, 4, '#090a0d'); rect(46, 174, 104, 6, '#241a11');
    // the stove, with its pipe up through the roof
    rect(508, 38, 20, 122, '#0b0908'); rect(466, 154, 104, 88, '#14100e'); rect(460, 148, 116, 9, '#1d1714'); rect(474, 242, 9, 10, '#0b0908'); rect(553, 242, 9, 10, '#0b0908');
    rect(488, 176, 60, 44, '#070504');
    if (warm) {
      light(518, 200, 330, '255,150,60', 0.3 * glow);
      for (let i = 0; i < 5; i++) { const a = 494 + i * 11, f = 14 + 10 * Math.abs(Math.sin(t * 5 + i * 1.9)); poly([[a - 3, 218], [a + 5, 218 - f], [a + 13, 218]], 'rgba(230,' + (110 + i * 12) + ',30,' + 0.8 * glow + ')'); }
      light(518, 212, 46, '255,190,90', 0.6 * glow);
    } else { rect(492, 213, 52, 5, '#2a2a2e'); light(130, 130, 340, '110,135,180', 0.2); }
    for (let i = 0; i < 4; i++) rect(495 + i * 15, 176, 3, 44, '#14100e');
    // the table
    rect(196, 202, 214, 9, warm ? '#2d1f13' : '#1c1a19'); rect(206, 211, 8, 40, '#150f0a'); rect(392, 211, 8, 40, '#150f0a');
    const bowl = (a) => {
      x.fillStyle = warm ? '#4a3524' : '#33312f'; x.beginPath(); x.ellipse(a, 197, 15, 6, 0, 0, Math.PI); x.fill(); rect(a - 15, 195, 30, 2.5, '#6b5037');
      if (!s.fed) return;
      rect(a - 12, 193, 24, 3, '#9a7340'); x.strokeStyle = 'rgba(230,220,200,.2)'; x.lineWidth = 2;
      for (let k = -1; k <= 1; k += 2) { x.beginPath(); for (let j = 0; j <= 20; j += 4) { const q = a + k * 4 + 3 * Math.sin(j / 5 + t * 2 + k); j ? x.lineTo(q, 190 - j) : x.moveTo(q, 190); } x.stroke(); }
    };
    if (s.fed) { x.fillStyle = '#5a3d22'; x.beginPath(); x.ellipse(303, 196, 20, 8, 0, Math.PI, 0); x.fill(); }
    bowl(240); bowl(352);
    if (s.fed) light(303, 176, 90, '255,190,110', 0.16);   // a candle's worth of light over a laid table
    // the family: shapes against the light, heads bowed or turned away. Hungry or cold, they sit lower and closer
    const low = (s.fed ? 0 : 8) + (warm ? 0 : 6), rim = warm ? 'rgba(255,160,70,' + 0.5 * glow + ')' : 'rgba(135,160,200,.6)';
    const person = (a, k, shawl) => {
      const top = floor - 118 * k + low;
      x.save(); x.shadowColor = rim; x.shadowBlur = 0; x.shadowOffsetX = 3; x.shadowOffsetY = -1;
      x.fillStyle = '#070505';
      x.beginPath(); x.moveTo(a - 30 * k, floor); x.quadraticCurveTo(a - 33 * k, top + 42 * k, a - 9 * k, top + 31 * k); x.lineTo(a + 11 * k, top + 31 * k); x.quadraticCurveTo(a + 32 * k, top + 44 * k, a + 27 * k, floor); x.fill();
      x.beginPath(); x.ellipse(a + 2, top + 18 * k + low * 0.4, 15 * k, 17 * k, s.fed ? 0.12 : 0.35, 0, 7); x.fill();
      if (shawl || !warm) { x.beginPath(); x.moveTo(a - 24 * k, top + 74 * k); x.quadraticCurveTo(a - 22 * k, top - 4 * k, a + 2, top - 3 * k + low * 0.4); x.quadraticCurveTo(a + 27 * k, top, a + 25 * k, top + 74 * k); x.fill(); }
      x.restore();
      if (!warm) light(a + 22 * k + 6 * Math.sin(t + a), top + 24 * k - 4 * ((t * 0.7 + a) % 1.6), 10, '190,200,220', 0.22 * Math.max(0, 1 - ((t * 0.7 + a) % 1.6)));
    };
    person(warm ? 184 : 214, 1, true); person(warm ? 424 : 392, 0.86, false); person(warm ? 300 : 280, 0.58, false);
    // the roof beams; leaking, a hole with the night in it, and water into a bucket
    rect(0, 0, W, 40, '#0c0806'); poly([[0, 40], [W, 40], [W, 50], [0, 50]], '#22170e');
    for (let i = 20; i < W; i += 118) poly([[i, 0], [i + 26, 0], [i + 58, 40], [i + 32, 40]], '#1a110a');
    x.save(); x.translate(-170, 0);   // over the left of the room, clear of the family
    if (s.leaking) {
      poly([[258, 0], [330, 0], [316, 14], [327, 27], [296, 31], [286, 41], [273, 24], [281, 15]], '#1a2434');
      light(296, 18, 70, '120,150,200', 0.16);
      for (let i = 0; i < 3; i++) { const f = (t * 0.9 + i / 3) % 1; rect(295 + (i - 1) * 3, 40 + 205 * f * f, 3, 7 + 11 * f, 'rgba(170,195,230,' + (0.75 - 0.3 * f) + ')'); }
      poly([[278, 243], [314, 243], [309, 270], [283, 270]], '#262a30'); x.fillStyle = '#3d4a5f'; x.beginPath(); x.ellipse(296, 243, 18, 4, 0, 0, 7); x.fill();
      x.strokeStyle = 'rgba(160,185,220,.3)'; x.lineWidth = 1; x.beginPath(); x.ellipse(330, 274, 14 + 10 * (t % 1), 3, 0, 0, 7); x.stroke();
    } else { rect(268, 6, 56, 27, '#241c17'); for (const [a, b] of [[273, 11], [318, 11], [273, 28], [318, 28]]) rect(a - 1.5, b - 1.5, 3, 3, '#6a5540'); }
    x.restore();
    const v = x.createRadialGradient(W * 0.6, H * 0.6, H * 0.35, W * 0.5, H * 0.55, W * 0.62); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.75)'); rect(0, 0, W, H, v);
  }

  root.House3 = { House, dayKey, draw };
  if (typeof module !== 'undefined') module.exports = root.House3;
})(typeof window !== 'undefined' ? window : globalThis);

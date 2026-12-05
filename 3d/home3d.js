// BLOCKMINE 3D: the house, shown as a place. A painted side-on room the miner walks into, full screen. The family's
// state is seen in the room (sacks on the shelf, the stove's glow, water in the pot, where the family sits), and the
// player acts on things in it: the shelf buys food from the Order, the stove takes the coal he carried up, the leak is
// mended with iron. All the rules are House3's (house3d.js); this file only shows them.
import * as THREE from 'three';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';

const W = 2560, H = 1440;                  // the painting, in its own pixels: u across, v down
const FLOOR = 1160;                        // where his feet are, as v
const MINER_H = 560;                       // his height in painting pixels
const DOOR_X = 250, MIN_X = 330, MAX_X = 2330, WALK = 760;   // px and px a second
// the painted pieces, laid over the room at [u, v, width, height] (3d/house/*.webp, cut from the same painting)
const PIECES = {
  sacks_few: [507, 369, 181, 273], sacks_full: [486, 353, 208, 307],
  scuttle_empty: [1222, 850, 212, 199], scuttle_full: [1218, 851, 214, 198],
  pot: [903, 956, 203, 174], wet: [645, 937, 719, 255],
  family_table: [1716, 630, 369, 409], family_stove: [1078, 742, 505, 317],
  child_bed: [658, 729, 543, 195], child_play: [1637, 940, 261, 281],
};
// what can be clicked, as painting rectangles [u0, v0, u1, v1], and where he stands to use it
const SPOTS = {
  shelf: { r: [440, 320, 740, 700], at: 620 },
  stove: { r: [1180, 500, 1470, 1080], at: 1150 },
  leak: { r: [860, 120, 1150, 1160], at: 1000 },
  door: { r: [0, 60, 390, 1190], at: DOOR_X },
};
const STOVE = [1310, 800], WINDOW = [750, 390, 940, 620], DRIP_FROM = 210, POT_TOP = 990, DRIP_X = 1005;
const WARM = new THREE.Color(1.0, 0.9, 0.76), COLD = new THREE.Color(0.58, 0.68, 0.86);

function glowTex(rgb) {
  const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d');
  const g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, `rgba(${rgb},1)`); g.addColorStop(0.35, `rgba(${rgb},.45)`); g.addColorStop(1, `rgba(${rgb},0)`);
  x.fillStyle = g; x.fillRect(0, 0, 128, 128); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

export class Home {
  // g: the game (renderer, models, the house and the purse); hooks: buy(n), save(), points()
  constructor(g, hooks) {
    this.g = g; this.hooks = hooks; this.active = false; this.t = 0;
    this.scene = new THREE.Scene(); this.scene.background = new THREE.Color(0x000000);
    this.camera = new THREE.OrthographicCamera(0, W, H, 0, 1, 5000); this.camera.position.set(0, 0, 2000);
    const tl = new THREE.TextureLoader(), tex = (n) => { const t = tl.load('house/' + n + '.webp?v=3'); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
    // a painted piece is a flat picture at its place in the painting; z only orders them
    this.paint = [];
    const plane = (map, u, v, w, h, z, opts = {}) => {
      const m = new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false, toneMapped: false, ...opts });
      const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); p.position.set(u + w / 2, H - (v + h / 2), z); p.renderOrder = z; this.scene.add(p);
      return p;
    };
    this.room = plane(tex('room'), 0, 0, W, H, 0, { transparent: false }); this.paint.push(this.room);
    this.pieces = {};
    const order = ['wet', 'pot', 'scuttle_empty', 'scuttle_full', 'sacks_few', 'sacks_full', 'child_bed', 'family_stove', 'family_table', 'child_play'];
    order.forEach((n, i) => { const [u, v, w, h] = PIECES[n]; const p = plane(tex(n), u, v, w, h, 1 + i); p.visible = false; this.pieces[n] = p; this.paint.push(p); });
    // the stove's fire and the light it throws; the window's cold light
    this.fire = plane(glowTex('255,150,60'), STOVE[0] - 900, STOVE[1] - 650, 1800, 1300, 20, { blending: THREE.AdditiveBlending });
    this.flame = plane(glowTex('255,200,110'), STOVE[0] - 70, STOVE[1] - 45, 140, 90, 21, { blending: THREE.AdditiveBlending });
    this.windowLight = plane(glowTex('130,160,215'), 845 - 600, 505 - 450, 1200, 900, 19, { blending: THREE.AdditiveBlending });
    // rain running down the window glass
    const rc = document.createElement('canvas'); rc.width = 96; rc.height = 256; const rx = rc.getContext('2d');
    rx.strokeStyle = 'rgba(190,210,235,.55)'; rx.lineWidth = 1.2;
    for (let i = 0; i < 40; i++) { const a = Math.random() * 96, b = Math.random() * 256, l = 8 + Math.random() * 26; rx.beginPath(); rx.moveTo(a, b); rx.lineTo(a - 1.5, b + l); rx.stroke(); }
    this.rainTex = new THREE.CanvasTexture(rc); this.rainTex.wrapS = this.rainTex.wrapT = THREE.RepeatWrapping;
    this.rain = plane(this.rainTex, WINDOW[0] + 8, WINDOW[1] + 8, WINDOW[2] - WINDOW[0] - 16, WINDOW[3] - WINDOW[1] - 16, 18, { blending: THREE.AdditiveBlending, opacity: 0.6 });
    // drops from the beam into the pot
    const dropTex = glowTex('190,215,245');
    this.drops = [0, 1, 2].map((i) => { const d = plane(dropTex, DRIP_X - 9, DRIP_FROM, 18, 34, 30, { blending: THREE.AdditiveBlending }); d.userData.f = i / 3; return d; });
    this.splash = plane(glowTex('170,200,240'), DRIP_X - 50, POT_TOP - 12, 100, 24, 31, { blending: THREE.AdditiveBlending });
    // light on him: the stove's warmth or the window's cold
    this.hemi = new THREE.HemisphereLight(0x9aa6c0, 0x2a2018, 1.2); this.scene.add(this.hemi);
    this.stoveLight = new THREE.PointLight(0xff9a4a, 0, 0, 0); this.stoveLight.position.set(STOVE[0], H - STOVE[1], 600); this.scene.add(this.stoveLight);
    this.coldLight = new THREE.DirectionalLight(0x9fb4d8, 0.8); this.coldLight.position.set(-400, 300, 900); this.scene.add(this.coldLight);
    this.buildMiner();
    this.buildDom();
    // the room's own sounds: recordings (see README.md), looped
    this.rainSnd = this.loop('house/rain.mp3?v=1'); this.fireSnd = this.loop('house/fire.mp3?v=1');
  }

  loop(src) { const a = new Audio(src); a.loop = true; a.volume = 0; a.preload = 'auto'; return a; }

  buildMiner() {
    const mdl = this.g.A.models.miner;
    this.root = new THREE.Group(); this.scene.add(this.root);
    const turn = new THREE.Group(); turn.rotation.y = Math.PI / 2; this.root.add(turn);   // the models face +Z; forward here is +X
    const body = SkeletonUtils.clone(mdl.scene); turn.add(body);
    body.traverse((m) => { if (m.isMesh) m.frustumCulled = false; });
    body.updateMatrixWorld(true); const box = new THREE.Box3().setFromObject(body), k = MINER_H / (box.max.y - box.min.y);
    body.scale.setScalar(k); body.position.y = -box.min.y * k;
    this.mixer = new THREE.AnimationMixer(body); this.acts = {};
    for (const clip of mdl.animations) { const a = this.mixer.clipAction(clip); a.play(); a.setEffectiveWeight(0); this.acts[clip.name] = a; }
    this.anim = null; this.setAnim('idle');
    this.x = DOOR_X; this.goal = null; this.facing = 1;
  }
  setAnim(name) {
    if (this.anim === name || !this.acts[name]) return;
    const next = this.acts[name], prev = this.anim && this.acts[this.anim];
    next.reset(); next.setEffectiveWeight(1); next.play(); if (prev) prev.crossFadeTo(next, 0.25, false); this.anim = name;
  }

  buildDom() {
    const el = (tag, cls, parent, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html) e.innerHTML = html; parent.appendChild(e); return e; };
    const d = this.dom = el('div', '', document.body); d.id = 'home';
    this.fade = el('div', '', document.body); this.fade.id = 'homeFade';
    this.back = el('button', 'hback', d, '←'); this.back.setAttribute('aria-label', 'Leave the house');
    this.lbl = { shelf: el('div', 'hl', d), stove: el('div', 'hl', d), leak: el('div', 'hl', d) };
    this.buy = el('div', 'hbuy', d);
    this.note = el('div', 'hnote', d);
    const stop = (e) => e.stopPropagation();
    [this.back, this.buy].forEach((b) => b.addEventListener('pointerdown', stop));
    this.back.onclick = () => this.walkTo(SPOTS.door.at, () => this.close());
    d.addEventListener('pointerdown', (e) => this.tap(e));
  }

  // ---------- the view: the painting covers the screen; a narrow screen follows him across it ----------
  fit() {
    const sw = innerWidth, sh = innerHeight, a = sw / sh;
    if (a >= W / H) { this.vw = W; this.vh = W / a; this.v0 = Math.max(0, Math.min(H - this.vh, (H - this.vh) * 0.78)); this.u0 = 0; }
    else { this.vh = H; this.vw = H * a; this.v0 = 0; this.u0 = Math.max(0, Math.min(W - this.vw, this.x - this.vw / 2)); }
    const c = this.camera; c.left = this.u0; c.right = this.u0 + this.vw; c.top = H - this.v0; c.bottom = H - this.v0 - this.vh; c.updateProjectionMatrix();
    this.k = sw / this.vw;   // screen pixels per painting pixel
  }
  toScreen(u, v) { return [(u - this.u0) * this.k, (v - this.v0) * this.k]; }
  place(e, u, v, side = 'left') { const [x, y] = this.toScreen(u, v); e.style.left = x + 'px'; e.style.top = y + 'px'; e.dataset.side = side; }

  // ---------- going in and out ----------
  open(away) {
    if (this.active) return;
    this.away = away; this.fade.classList.add('on');
    setTimeout(() => {
      this.active = true; document.body.classList.add('inHome'); this.dom.style.display = 'block';
      this.x = DOOR_X; this.facing = 1; this.goal = null; this.buy.style.display = 'none';
      this.refresh(); this.walkTo(760);
      const a = this.away, days = (n) => n + ' day' + (n === 1 ? '' : 's');
      this.say(a && a.days > 1 ? days(a.days) + ' went by' + (a.hungry ? ' · ' + days(a.hungry) + ' without food' : '') + (a.cold ? ' · ' + days(a.cold) + ' without fire' : '') : '', 4);
      this.sound(true);
      this.fade.classList.remove('on');
    }, 450);
  }
  close() {
    this.fade.classList.add('on'); this.sound(false);
    setTimeout(() => {
      this.active = false; document.body.classList.remove('inHome'); this.dom.style.display = 'none'; this.buy.style.display = 'none';
      this.hooks.closed(); this.fade.classList.remove('on');
    }, 450);
  }

  // ---------- what the room shows: the house's state ----------
  refresh() {
    const h = this.g.house, R = window.RULES.house, P = this.pieces, fed = h.fed, warm = h.warm, leak = h.leaking();
    const food = h.pantry, coal = h.coal;
    P.sacks_few.visible = food > 0 && food < R.foodAtOnce[R.foodAtOnce.length - 1]; P.sacks_full.visible = food >= R.foodAtOnce[R.foodAtOnce.length - 1];
    P.scuttle_full.visible = coal > 0; P.scuttle_empty.visible = coal <= 0;
    P.pot.visible = P.wet.visible = leak;
    P.family_table.visible = warm; P.family_stove.visible = !warm;
    P.child_play.visible = warm && fed; P.child_bed.visible = !(warm && fed);
    this.state = { fed, warm, leak };
    const pts = this.hooks.points(), price = R.foodPrice, fmt = (n) => Math.round(n).toLocaleString('en');
    this.lbl.shelf.innerHTML = `<b>${food}</b> portion${food === 1 ? '' : 's'} · eats ${R.portionsPerDay} a day<br><span>food from the Order · ${fmt(price)} a portion</span>`;
    this.lbl.stove.innerHTML = `<b>${coal}</b> coal · burns ${R.coalPerDay} a day`;
    this.lbl.leak.innerHTML = leak ? `<b>leak</b> · ${h.iron} of ${R.ironPerRepair} iron to mend` : '';
    this.lbl.leak.style.display = leak ? '' : 'none';
    this.buy.innerHTML = R.foodAtOnce.map((n, i) => `<button data-i="${i}" ${pts < n * price ? 'disabled' : ''}>${n} portion${n === 1 ? '' : 's'} · ${fmt(n * price)}</button>`).join('') + `<small>you have ${fmt(pts)} points</small>`;
    this.buy.querySelectorAll('button').forEach((b) => { b.onclick = () => { const n = R.foodAtOnce[+b.dataset.i]; if (this.hooks.buy(n)) { this.say('Food on the shelf: ' + n + ' portion' + (n === 1 ? '' : 's') + '.', 2.5); } this.refresh(); this.buy.style.display = 'none'; }; });
  }
  say(text, s) { this.note.textContent = text; this.note.style.opacity = text ? 1 : 0; this.noteT = s; }

  // ---------- acting on things ----------
  tap(e) {
    if (this.fade.classList.contains('on')) return;
    const u = this.u0 + e.clientX / this.k, v = this.v0 + e.clientY / this.k;
    const inR = (r) => u >= r[0] && u <= r[2] && v >= r[1] && v <= r[3];
    this.buy.style.display = 'none';
    if (inR(SPOTS.door.r)) return this.walkTo(SPOTS.door.at, () => this.close());
    if (inR(SPOTS.shelf.r)) return this.walkTo(SPOTS.shelf.at, () => { this.buy.style.display = 'flex'; });
    if (inR(SPOTS.stove.r)) return this.walkTo(SPOTS.stove.at, () => this.useStove());
    if (this.state.leak && inR(SPOTS.leak.r)) return this.walkTo(SPOTS.leak.at, () => this.useLeak());
    if (v > 700) this.walkTo(u);
  }
  useStove() {
    const h = this.g.house, was = h.warm; h.settle(); this.hooks.save();
    if (!was && h.warm) this.say('The stove is lit.', 2.5);
    else if (h.warm) this.say(h.coal + ' coal left by the stove.', 2.5);
    else this.say('No coal. Coal comes from the mine: carry it past the hatch.', 3.5);
    this.refresh(); this.sound(true);
  }
  useLeak() {
    const h = this.g.house, R = window.RULES.house;
    if (h.mend()) { this.hooks.save(); this.say('The roof is mended.', 2.5); }
    else this.say('Mending takes ' + R.ironPerRepair + ' iron; there is ' + h.iron + '. Iron comes from the mine.', 3.5);
    this.refresh(); this.sound(true);
  }
  walkTo(u, then) { this.goal = Math.max(Math.min(u, MAX_X), u === DOOR_X ? DOOR_X : MIN_X); this.then = then || null; }

  // ---------- sound: the rain on the roof, the stove's fire ----------
  sound(on) {
    this.soundOn = on;
    if (on && !window.Sound.muted()) { this.rainSnd.play().catch(() => {}); this.fireSnd.play().catch(() => {}); }
  }
  soundStep(real) {
    const muted = window.Sound.muted(), on = this.soundOn && !muted, s = this.state || {};
    const ease = (a, want) => { a.volume = Math.max(0, Math.min(1, a.volume + (want - a.volume) * Math.min(1, real * 2.5))); if (a.volume < 0.005 && !on && !a.paused) a.pause(); };
    if (on && this.rainSnd.paused) this.sound(true);
    ease(this.rainSnd, on ? (s.leak ? 0.8 : 0.32) : 0);
    ease(this.fireSnd, on && s.warm ? 0.55 : 0);
  }

  // ---------- every frame while inside ----------
  step(real) {
    this.t += real; const t = this.t, s = this.state;
    if (this.goal !== null) {
      const d = this.goal - this.x, stepX = Math.sign(d) * Math.min(Math.abs(d), WALK * real);
      this.x += stepX; if (Math.abs(d) > 1) this.facing = Math.sign(d);
      this.setAnim('walk');
      if (Math.abs(this.goal - this.x) < 1) { this.goal = null; this.setAnim('idle'); const f = this.then; this.then = null; if (f) f(); }
    } else this.setAnim('idle');
    this.mixer.update(real);
    this.root.position.set(this.x, H - FLOOR, 400); this.root.rotation.y = this.facing < 0 ? Math.PI : 0;
    this.fit();
    // warm or cold: the whole room is lit amber, or turns blue-grey
    const tint = s.warm ? WARM : COLD;
    for (const p of this.paint) p.material.color.lerp(tint, Math.min(1, real * 3));
    const flick = 0.85 + 0.09 * Math.sin(t * 7.3) + 0.06 * Math.sin(t * 17.1);
    this.fire.material.opacity = s.warm ? 0.32 * flick : 0; this.flame.material.opacity = s.warm ? 0.9 * flick : 0;
    this.windowLight.material.opacity = s.warm ? 0.05 : 0.16;
    this.stoveLight.intensity = s.warm ? 1.6 * flick : 0; this.hemi.intensity = s.warm ? 1.1 : 0.75; this.coldLight.intensity = s.warm ? 0.35 : 0.9;
    this.rainTex.offset.y = (t * (s.leak ? 1.1 : 0.7)) % 1;
    // drips from the beam into the pot
    for (const d of this.drops) {
      d.visible = s.leak; const f = (t * 0.8 + d.userData.f) % 1;
      d.position.y = H - (DRIP_FROM + (POT_TOP - DRIP_FROM) * f * f); d.material.opacity = 0.8;
    }
    const sp = (t * 0.8) % (1 / 3) * 3; this.splash.visible = s.leak; this.splash.material.opacity = Math.max(0, 0.7 - sp * 2);
    this.soundStep(real);
    // the few numbers, beside the things they belong to
    this.place(this.lbl.shelf, 455, 300); this.place(this.lbl.stove, 1470, 960); this.place(this.lbl.leak, 1150, 330);
    this.place(this.buy, 740, 560);
    const [bx] = this.toScreen(Math.max(this.u0, 0), 0); this.back.style.left = Math.max(10, bx + 10) + 'px';
    if (this.noteT > 0) { this.noteT -= real; if (this.noteT <= 0) this.note.style.opacity = 0; }
  }
}

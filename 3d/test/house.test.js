// The house: its money goes through the lamp-sale split, the mine still never pays out more than came in, the house never
// earns a point, and the missed days are worked out from the saved date.   node --test 3d/test/house.test.js
'use strict';
const test = require('node:test'), assert = require('node:assert');
globalThis.window = globalThis;
require('../../js/rng.js'); require('../../cutaway/settings.js');
const R = require('../rules3d.js'), { Economy, Purse } = require('../economy3d.js'), { House, dayKey } = require('../house3d.js');

const rng = (seed) => () => (seed = (seed * 48271) % 2147483647) / 2147483647;

test('food money is split exactly as a lamp sale', () => {
  const lamp = Economy(R), food = Economy(R);
  const a = Purse(R, { points: 5000, hasKit: true }), b = Purse(R, { points: 5000 });
  assert.ok(a.buyLamp(lamp));
  // the same number of points, once as a lamp and once as food
  lamp.sale(R.house.foodPrice * 3 - R.lampPrice); assert.ok(b.buyFood(food, 3));
  for (const k of ['pot', 'vault', 'counter', 'studio', 'paidIn', 'paidOut']) assert.ok(Math.abs(lamp[k] - food[k]) < 1e-9, k);
  assert.strictEqual(b.points, 5000 - 3 * R.house.foodPrice);
});

test('with food on sale the mine never pays out more than came in', () => {
  for (let seed = 1; seed <= 20; seed++) {
    const r = rng(seed * 7919), eco = Economy(R), miners = Array.from({ length: 5 }, () => Purse(R, { points: 20000 }));
    const spent = () => miners.reduce((s, p) => s + (20000 - p.points), 0);
    let earned = 0;
    for (let i = 0; i < 3000; i++) {
      const p = miners[Math.floor(r() * miners.length)], what = r();
      if (what < 0.25) p.buyFood(eco, 1 + Math.floor(r() * 7));
      else if (what < 0.35) p.buyKit(eco);
      else if (what < 0.45) p.buyLamp(eco);
      else if (what < 0.8) { const k = eco.carriedOut(Math.floor(r() * eco.budget() * 3), r() < 0.05 ? eco.vaultPieceValue() : 0); p.points += k; earned += k; }
      else eco.caught(Math.floor(r() * eco.budget()));
      const c = eco.check();
      assert.ok(c.ok, 'paid out ' + c.paidOut + ' of ' + (c.paidIn + c.seeded));
      assert.ok(eco.pot >= -1e-6 && eco.vault >= -1e-6);
      assert.ok(Math.abs(eco.pot + eco.vault + eco.studio + eco.counter + eco.paidOut - eco.paidIn - eco.seeded) < 1e-6, 'every point is somewhere');
    }
    assert.strictEqual(earned, eco.paidOut);
    assert.ok(spent() + earned >= eco.paidIn - 1e-6);
  }
});

test('the house never adds a point, and food cannot be bought without them', () => {
  const eco = Economy(R), p = Purse(R, { points: 1000 }), h = House(R, null, '2026-01-01');
  let last = p.points;
  const step = (fn) => { fn(); assert.ok(p.points <= last); last = p.points; };
  step(() => assert.ok(h.buyFood(p, eco, 3)));
  step(() => assert.strictEqual(h.buyFood(p, eco, 1), false));
  step(() => h.store({ coal: 50, iron: 50, silver: 9 }));
  step(() => h.advance('2026-02-01'));
  step(() => h.mend());
  assert.strictEqual(p.points, 100);
});

test('days missed are eaten from the saved date; the pantry empties and the family only goes hungry', () => {
  const eco = Economy(R), p = Purse(R, { points: 100000 }), h = House(R, null, '2026-03-30');
  h.buyFood(p, eco, 3); h.store({ coal: 2 });
  assert.deepStrictEqual(h.advance('2026-04-01'), { days: 2, hungry: 0, cold: 0 });   // across a month's end
  assert.deepStrictEqual([h.pantry, h.coal, h.fed, h.warm], [1, 0, true, true]);
  assert.deepStrictEqual(h.advance('2026-04-05'), { days: 4, hungry: 3, cold: 4 });
  assert.deepStrictEqual([h.pantry, h.fed, h.warm], [0, false, false]);
  // saved and opened again the same day: nothing more is eaten
  const again = House(R, JSON.parse(JSON.stringify(h)), '2026-04-05');
  assert.strictEqual(again.advance('2026-04-05'), null);
  // food and coal brought in on a hungry, cold day are used at once
  again.buyFood(p, eco, 2); again.store({ coal: 3 });
  assert.deepStrictEqual([again.pantry, again.coal, again.fed, again.warm], [1, 2, true, true]);
});

test('a clock set back costs nothing and gives nothing back', () => {
  const h = House(R, { day: '2026-05-10', pantry: 5, coal: 5 }, '2026-05-10');
  assert.strictEqual(h.advance('2026-05-01'), null);
  assert.strictEqual(h.advance('2026-05-10'), null);
  assert.deepStrictEqual([h.pantry, h.coal, h.day], [5, 5, '2026-05-10']);
});

test('the roof leaks after its days and is mended only with carried-up iron', () => {
  const h = House(R, null, '2026-06-01');
  h.advance(dayKey(new Date(2026, 5, 1 + R.house.roofSoundDays - 1)));
  assert.strictEqual(h.leaking(), false);
  h.advance(dayKey(new Date(2026, 5, 1 + R.house.roofSoundDays)));
  assert.strictEqual(h.leaking(), true);
  assert.strictEqual(h.mend(), false);
  h.store({ iron: R.house.ironPerRepair + 1 });
  assert.strictEqual(h.mend(), true);
  assert.deepStrictEqual([h.leaking(), h.iron], [false, 1]);
});

test('coal and iron keep their weight in the bag', () => {
  assert.deepStrictEqual([R.weight.coal, R.weight.iron, R.bagCapacity], [1, 2, 40]);
});

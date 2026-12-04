// BLOCKMINE 3D: the bell and the pick as recordings, in place of the ones made in code (js/sound.js).
// The same two files One Bell plays (onebell/assets/sounds; sources in the README), copied to 3d/sounds/.
// Loaded after js/sound.js: it replaces Sound.bell and adds Sound.pick. The knock and the small click stay as they were.
// If a recording cannot be loaded, the sound made in code is played instead, so the bell is never silent.
(function () {
  const S = window.Sound;
  if (!S || typeof Audio === 'undefined') return;
  const codeBell = S.bell, codeTick = S.tick, codeUnlock = S.unlock, codeSetMuted = S.setMuted;
  const rec = (src) => { const a = new Audio(src); a.preload = 'auto'; a.broken = false; a.addEventListener('error', () => { a.broken = true; }); return a; };
  const bell = rec('sounds/bell.mp3');
  const picks = [rec('sounds/pick.mp3'), rec('sounds/pick.mp3'), rec('sounds/pick.mp3')];   // three, so quick blows do not cut each other off
  const all = [bell, ...picks];
  let nextPick = 0, primed = false;

  // phones only allow a sound that was first started by a tap or a key: start each one silently, once
  function prime() {
    if (primed) return;
    primed = true;
    all.forEach((a) => {
      if (a.broken) return;
      a.muted = true;
      const p = a.play();
      const done = () => { if (!a.muted) return; a.pause(); a.currentTime = 0; a.muted = false; };   // not if a real bell or blow started meanwhile
      if (p && p.then) p.then(done, () => { a.muted = false; }); else done();
    });
  }
  function play(a, volume) {
    try { a.pause(); a.currentTime = 0; a.muted = false; a.volume = volume; const p = a.play(); if (p && p.catch) p.catch(() => {}); } catch (e) {}
  }

  S.bell = () => { if (S.muted()) return; if (bell.broken) return codeBell(); play(bell, 1); };
  S.pick = () => {
    if (S.muted()) return;
    const a = picks[nextPick]; nextPick = (nextPick + 1) % picks.length;
    if (a.broken) return codeTick();
    play(a, 0.9);
  };
  S.unlock = () => { prime(); return codeUnlock(); };
  S.setMuted = (m) => { codeSetMuted(m); if (m) all.forEach((a) => { try { a.pause(); } catch (e) {} }); };   // muting stops a bell that is still ringing
  window.addEventListener('pointerdown', prime, { once: true, capture: true });
  window.addEventListener('keydown', prime, { once: true, capture: true });
})();

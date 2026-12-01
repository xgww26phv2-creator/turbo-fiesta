/* Shared deterministic effects for the Foire promo. Everything is seeded: no Math.random. */
(function () {
  function rng(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0; a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  const PALETTE = ["#FF5CAD", "#FF8CC6", "#FFFFFF", "#0A0A0A", "#FF2E93", "#FFC2E0"];

  /* Builds n confetti pieces inside `box` (untimed children, animated by the caller's timeline). */
  function confetti(box, n, seed) {
    const r = rng(seed);
    const out = [];
    for (let i = 0; i < n; i++) {
      const p = document.createElement("i");
      const w = 10 + r() * 14, h = r() < 0.3 ? w : 18 + r() * 16;
      p.style.cssText =
        "position:absolute;left:0;top:0;display:block;opacity:0;border-radius:" +
        (r() < 0.25 ? "50%" : "3px") + ";width:" + w + "px;height:" + h + "px;background:" +
        PALETTE[Math.floor(r() * PALETTE.length)];
      p._r = [r(), r(), r(), r(), r()];
      box.appendChild(p);
      out.push(p);
    }
    return out;
  }

  /* Burst from (x, y): pieces fly out, then fall with gravity and tumble. */
  function burst(tl, parts, t, x, y, opts) {
    const o = Object.assign({ spread: 520, lift: 900, fall: 1500, dur: 2.2 }, opts || {});
    parts.forEach(function (p) {
      const [a, b, c, d, e] = p._r;
      const ang = -Math.PI / 2 + (a - 0.5) * Math.PI * 1.25;
      const v = 0.45 + b * 0.55;
      const dx = Math.cos(ang) * o.spread * v * 1.4;
      const dy = Math.sin(ang) * o.lift * v;
      tl.fromTo(p, { x: x, y: y, opacity: 1, rotation: 0, scale: 0.6 },
        { keyframes: [
            { x: x + dx * 0.75, y: y + dy, rotation: 200 * (c - 0.5) * 4, scale: 1, duration: o.dur * 0.35, ease: "power2.out" },
            { x: x + dx, y: y + dy + o.fall * (0.6 + d * 0.4), rotation: 720 * (c - 0.5) * 3, rotationX: 360 * e * 2, opacity: 0, duration: o.dur * 0.65, ease: "power1.in" },
          ] }, t + e * 0.06);
    });
  }

  /* Soft bokeh dots drifting upward across [t0, t0+dur]. */
  function bokeh(tl, box, n, seed, t0, dur, W, H) {
    const r = rng(seed);
    for (let i = 0; i < n; i++) {
      const d = document.createElement("i");
      const s = 30 + r() * 110;
      const col = PALETTE[Math.floor(r() * 5)];
      d.style.cssText = "position:absolute;left:0;top:0;display:block;border-radius:50%;width:" + s + "px;height:" + s +
        "px;background:radial-gradient(circle," + col + " 0%," + col + "aa 35%,transparent 70%);mix-blend-mode:screen;filter:blur(" + (2 + r() * 6) + "px)";
      box.appendChild(d);
      const x0 = r() * W, y0 = r() * H, op = 0.25 + r() * 0.45;
      tl.fromTo(d, { x: x0, y: y0, opacity: 0 }, { x: x0 + (r() - 0.5) * 160, y: y0 - 180 - r() * 260, opacity: op, duration: dur, ease: "none" }, t0);
      tl.to(d, { keyframes: [{ opacity: op * 0.3, duration: 0.6 + r() }, { opacity: op, duration: 0.6 + r() }], repeat: Math.floor(dur / 2.5), yoyo: true }, t0 + r());
    }
  }

  window.FX = { rng: rng, confetti: confetti, burst: burst, bokeh: bokeh, PALETTE: PALETTE };
})();

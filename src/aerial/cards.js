// Landmark cards, district names and the start and finish pins: plain page elements pinned to real places.
import * as THREE from 'three'; const v = new THREE.Vector3(), $ = (i) => document.getElementById(i);
// x, y = metres; zr = lowest and highest point of the pin; from/to = where along the course it shows. Facts are sourced in EASY_VS_HARD.md
export const CARDS = [];
export const card = (o) => { const e = o.e = document.createElement('div'); e.className = 'card' + (o.k ? ' ' + o.k : ''); e.innerHTML = o.k === 'dist' ? `<b>${o.n}</b>` : `<div><b>${o.n}</b>${o.f ? `<span>${o.f}</span>` : ''}</div>`; e.style.opacity = 0; $('cards').append(e); o.o = 0; o.h ??= 26; CARDS.push(o); return o; };
export function place(cam, W, H, top, bot, s, mode, dt, snap) {
  cam.updateMatrixWorld(); const u = Math.min(W / 390, 1.5), shown = []; for (const c of CARDS) {
    let on = c.mode === mode && s >= c.from && s <= c.to; const zr = mode === 'reveal' && c.zv ? c.zv : c.zr; if (!on && c.o < .004) continue; let zt = zr[1]; const need = top + (c.h + 56) * u, yAt = (z) => (1 - v.set(c.x, z, -c.y).project(cam).y) / 2 * H; if (yAt(zt) < need && !c.k) { let lo = zr[0], hi = zr[1]; for (let i = 0; i < 12; i++) { const m = (lo + hi) / 2; yAt(m) < need ? hi = m : lo = m; } zt = lo; }
    const Y = yAt(zt), X = (v.x + 1) / 2 * W, hw = (c.w || (c.w = (c.e.firstChild.offsetWidth || 90))) / 2, l = W * .035, r = W * (c.r || (mode === 'run' || mode === 'bridge' ? .82 : .965)), dx = Math.max(l + hw - X, Math.min(0, r - hw - X)); on = on && v.z < 1 && X > W * .03 && X < W * .97 && Y > (c.k ? top : need - 4) && Y < H - bot - 8;
    const b = [X + dx - hw - 4, Y - (c.h + 50) * u, X + dx + hw + 4, Y - c.h * u + 4]; if (c.k === 'dist') { b[1] = Y - 12 * u; b[3] = Y + 12 * u; } if (on && shown.some((q) => b[0] < q[2] && b[2] > q[0] && b[1] < q[3] && b[3] > q[1])) on = false; if (on) shown.push(b);
    c.o += ((on ? 1 : 0) - c.o) * (snap ? 1 : 1 - Math.exp(-dt * 6)); c.e.style.opacity = c.o < .004 ? 0 : c.o.toFixed(3); if (c.o > .004) { c.e.style.setProperty('--h', `${(c.h * u * (.7 + .3 * c.o)).toFixed(1)}px`); c.e.style.setProperty('--dx', `${dx.toFixed(1)}px`); c.e.style.transform = `translate3d(${X.toFixed(1)}px,${Y.toFixed(1)}px,0)`; } }
}

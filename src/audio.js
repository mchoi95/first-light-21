// Adaptive score and soundscape. All music loops share one clock, and every footstep lands on it (89 beats, 178 steps a minute).
// The score was written at 88 beats a minute and is played a shade faster, so that it keeps her own step.
import { T_IN, T_OUT } from './aerial/tunnel.js'; import { journeyV } from './aerial/rig.js';
export const BPM = 89, BEAT = 60 / BPM, RATE = BPM / 88, LOOP = 32 * BEAT, PRE = .175; const HALF = 21097.5;
const cv = (P, s) => { if (s <= P[0][0]) return P[0][1]; for (let i = 1; i < P.length; i++) if (s <= P[i][0]) { const a = P[i - 1], b = P[i]; return a[1] + (b[1] - a[1]) * (s - a[0]) / (b[0] - a[0]); } return P[P.length - 1][1]; };
// level of each music layer against distance
const M = {
  padA: [[0, .7], [5770, .8], [5970, 1], [6445, 1], [6845, .8], [11145, .8], [11745, 0], [13701, 0], [15480, 0], [15985, .75], [18615, .8], [19315, .0]],
  pianoA: [[0, .5], [60, .15], [420, .1], [900, .75], [2100, .8], [2300, .35], [3375, .7], [5375, .6], [5770, .9], [6445, 1], [6645, .5], [8145, .5], [8845, .95], [10245, .9], [10745, .6], [11245, .5], [11775, 0], [15680, 0], [16230, .8], [16965, 1], [18515, .9], [19115, .4], [19415, 0]],
  arpA: [[0, 0], [40, .55], [2150, .75], [5670, .7], [5870, .16], [6420, .2], [6520, .75], [11245, .8], [11745, 0], [12940, 0], [13190, .22], [13640, .6], [13700, .7], [13703, 0], [15880, 0], [16350, .5], [16965, .4], [18515, .7], [19315, 0]],
  bassA: [[0, 0], [380, 0], [430, .7], [5710, .8], [5790, 0], [6435, 0], [6475, .8], [11450, .8], [11725, 0], [15780, 0], [15985, .7], [16965, .55], [17715, .75], [19215, .8], [19315, 0]],
  drums1: [[0, 0], [70, .5], [430, .8], [5710, .85], [5790, 0], [6435, 0], [6475, .85], [11450, .8], [11725, 0], [15780, 0], [15985, .75], [16965, .6], [17715, .8], [19215, .9], [19315, 0]],
  tunnel: [[11540, 0], [11745, .9], [12980, 1], [13605, .75], [13700, .6], [13704, 0]],
  padB: [[13700, 0], [13703, .85], [15380, .8], [15880, 0], [19165, 0], [19315, .8], [20120, .8], [HALF, .72]],
  bassB: [[13700, 0], [13703, .85], [15580, .8], [15880, 0], [19255, 0], [19315, .8], [HALF, .85]],
  arpB: [[13700, 0], [13703, .7], [15580, .8], [15880, .0], [19165, .0], [19365, .75], [HALF, .7]],
  drums2: [[13700, 0], [13703, .8], [15680, .75], [15880, 0], [19315, 0], [19375, .75], [HALF, .85]],
  leadB: [[13700, 0], [13750, .45], [14580, .8], [15230, .5], [15480, 0], [20095, 0], [20160, .8], [20900, .95], [HALF, 1]],
  choirB: [[13700, 0], [13703, .6], [14680, .5], [15080, 0], [20525, 0], [20665, .55], [HALF, .9]],
  drums3: [[20505, 0], [20585, .6], [20900, .8], [HALF, .9]],
};
const CROWD = [[0, 170, 1], [950, 1050, .5], [1960, 2200, .55], [3130, 3215, .35], [3775, 3855, .3], [5870, 5920, .3], [10995, 11045, .4], [14815, 14865, .3], [17015, 17350, .6], [17470, 17565, .4], [18535, 18655, .4], [19375, 19575, .6], [20140, 20525, .75], [20525, HALF, 1]];
const near = (s, r = 110) => { let m = 0; for (const [a, b, g] of CROWD) m = Math.max(m, g * Math.max(0, 1 - Math.max(0, a - s, s - b) / r) ** 1.5); return m; };
const open = (s) => cv([[5075, 0], [5575, .5], [5820, .95], [6435, .9], [6545, .55], [8845, .6], [9745, .45], [10745, .1], [11245, 0], [13845, 0], [14225, .55], [15180, .4], [16470, .3], [17165, .2], [17715, 0]], s);
const inn = (s) => s > T_IN - 10 && s < T_OUT ? Math.min(1, (s - T_IN + 10) / 60) : 0;
const FX = {
  kerb: (s, n, d) => (d == null ? near(s) : Math.min(1, d) ** .8) * (s > 20900 ? .7 : .8) * (1 - inn(s)), roar: (s) => Math.max(cv([[19915, 0], [20170, .14], [20730, .34], [20950, .7], [HALF, 1]], s), cv([[0, .34], [170, .22], [330, 0]], s)),
  wind: (s) => open(s) * .8, cable: (s) => cv([[5670, 0], [5920, .5], [6365, .4], [6495, 0]], s), sea: (s) => cv([[16670, 0], [17115, .7], [17915, .5], [18515, 0]], s), pack: (s) => cv([[0, .8], [2000, .6], [5075, .45], [11660, .5], [11775, .95], [13675, .95], [13795, .45], [HALF, .45]], s),
  city: (s, n) => (.35 + .4 * n) * (1 - inn(s)) * (1 - open(s) * .6), birds: (s, n) => (1 - n) * cv([[0, .25], [4075, .1], [13675, 0], [16865, .3], [18815, .5], [19715, .2], [20900, .2], [HALF, .1]], s),
};
const LEN = { kerb: 15, roar: 17, wind: 19, cable: 16, sea: 15, birds: 14, city: 16, pack: 12 };
const SHOTS = { tick: [10, 2.3, .22], tram: [0, 3, .5], horn: [4, 5.5, .42], air: [13, 3, .4], bells: [17, 3.4, .3] };
const CUES = [[240, 'tick'], [620, 'tick'], [1180, 'tick'], [1720, 'tick'], [2080, 'bells'], [9095, 'horn'], [17085, 'horn'], [17470, 'horn'], [19435, 'bells'], [20150, 'tram'], [20380, 'tick'], [20565, 'tram'], [20775, 'bells'], [20860, 'tram'], [21010, 'bells']];
export class Sound {
  constructor(asset) { this.asset = asset; this.raw = new Map(); this.buf = {}; this.n = {}; this.m = false; try { this.m = localStorage.getItem('fl.mute') === '1'; } catch {} this.finAt = null; }
  now() { return this.vt ?? this.ctx.currentTime; }
  async get(k) { if (!this.raw.has(k)) this.raw.set(k, fetch(this.asset(`audio/${k}.mp3`)).then((r) => { if (!r.ok) throw 0; return r.arrayBuffer(); }).catch(() => { this.raw.delete(k); throw new Error('sound ' + k); })); return (await this.raw.get(k)).slice(0); }
  async load(k) { if (this.buf[k] || this.busy?.[k]) return this.busy?.[k]; (this.busy ||= {})[k] = this.get(k).then((a) => new Promise((ok, no) => this.ctx.decodeAudioData(a, ok, no))).then((b) => { this.buf[k] = b; delete this.busy[k]; return b; }).catch(() => { delete this.busy[k]; }); return this.busy[k]; }
  build(ctx) {
    this.ctx = ctx; const G = (v = 1) => { const g = ctx.createGain(); g.gain.value = v; return g; }; this.master = G(this.m && !this.vt ? 0 : 1); const lim = ctx.createDynamicsCompressor(); lim.threshold.value = -9; lim.knee.value = 8; lim.ratio.value = 7; lim.attack.value = .004; lim.release.value = .22; this.out = lim; this.master.connect(lim).connect(ctx.destination);
    this.mus = G(.92); this.mlp = ctx.createBiquadFilter(); this.mlp.type = 'lowpass'; this.mlp.frequency.value = 19000; this.mlp.Q.value = .4; const sh = ctx.createBiquadFilter(); sh.type = 'highshelf'; sh.frequency.value = 4200; sh.gain.value = 4.5; this.mus.connect(this.mlp).connect(sh).connect(this.master); this.fx = G(.95); this.fx.connect(this.master); this.ft = G(1); this.ft.connect(this.master);
    // the tunnel: a long concrete tube
    const n = Math.floor(ctx.sampleRate * 3.2), ir = ctx.createBuffer(2, n, ctx.sampleRate); let seed = 9; const R = () => (seed = (seed * 16807) % 2147483647) / 1073741823.5 - 1; for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); let lp = 0; for (let i = 0; i < n; i++) { const t = i / ctx.sampleRate, k = .55 * Math.exp(-t * 1.2) + .05; lp += (R() - lp) * k; d[i] = lp * Math.exp(-t * 2.0) * Math.min(1, t / .02) * .5; } for (let j = 1; j < 9; j++) d[Math.floor((.031 * j + .009 * c * (j % 2)) * ctx.sampleRate)] += .75 / j; }
    this.cnv = ctx.createConvolver(); this.cnv.buffer = ir; this.echo = G(0); this.echo.connect(this.cnv).connect(this.master); this.ft.connect(this.echo); this.fxe = G(.0); this.fx.connect(this.fxe).connect(this.echo);
    this.t0 = this.now() + .12; this.step = 0; for (const k of ['steps', 'oneshots']) this.load(k);
  }
  start() { if (!this.ctx) { try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch {} const C = window.AudioContext || window.webkitAudioContext; if (!C) return; this.build(new C({ latencyHint: 'interactive' })); } if (this.ctx.state !== 'running') this.ctx.resume?.(); this.off = false; }
  suspend(v) { if (!this.ctx || this.vt != null) return; v ? this.ctx.suspend() : this.ctx.resume(); }
  duck(v) { this.dk = v; } toggle() { this.m = !this.m; try { localStorage.setItem('fl.mute', this.m ? '1' : '0'); } catch {} if (this.ctx) this.master.gain.setTargetAtTime(this.m ? 0 : 1, this.now(), .05); return this.m; }
  // start a loop as though it had been playing since t0
  voice(k, mus) { const b = this.buf[k], L = mus ? LOOP : LEN[k], s = this.ctx.createBufferSource(), g = this.ctx.createGain(); s.buffer = b; s.loop = true; const r = mus ? RATE : 1; s.playbackRate.value = r; s.loopStart = PRE; s.loopEnd = PRE + L * r; g.gain.value = 0; s.connect(g).connect(mus ? this.mus : this.fx); const w = this.now() + .03, ph = (((w - this.t0) % L) + L) % L; s.start(w, PRE + ph * r); this.n[k] = { s, g, v: 0, idle: 0 }; }
  drop(k) { const v = this.n[k]; if (v) { try { v.s.stop(this.now()); } catch {} v.g.disconnect(); delete this.n[k]; } delete this.buf[k]; }
  shot(k, at, g = 1, bus = this.fx) { const b = this.buf[k]; if (!b) return; const s = this.ctx.createBufferSource(), n = this.ctx.createGain(); s.buffer = b; if (bus === this.mus) s.playbackRate.value = RATE; n.gain.value = g; s.connect(n).connect(bus); s.start(at); return { s, n }; }
  cue(k) { const b = this.buf.oneshots, c = SHOTS[k]; if (!b) return; const s = this.ctx.createBufferSource(), g = this.ctx.createGain(); s.buffer = b; g.gain.value = c[2]; s.connect(g).connect(this.fx); s.start(this.now() + .02, c[0], c[1]); }
  // beats of the score since it began, as heard right now: one beat is one stride
  beats() { return (this.now() - (this.ctx.outputLatency || 0) - this.t0) / BEAT; }
  // the watch: two short motor buzzes against the wrist and a small chime on top
  buzz(at) { const c = this.ctx; for (const [d, l] of [[0, .40], [.60, .42]]) { const g = c.createGain(), f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 620; g.gain.setValueAtTime(0, at + d); g.gain.linearRampToValueAtTime(.34, at + d + .025); g.gain.setValueAtTime(.34, at + d + l - .06); g.gain.linearRampToValueAtTime(0, at + d + l); f.connect(g).connect(this.master); for (const [h, k] of [[172, .6], [176, .4], [344, .18]]) { const o = c.createOscillator(), n = c.createGain(); o.type = 'sawtooth'; o.frequency.value = h; n.gain.value = k; o.connect(n).connect(f); o.start(at + d); o.stop(at + d + l + .02); } } for (const [d, h] of [[0, 2093], [.14, 2637]]) { const o = c.createOscillator(), g = c.createGain(); o.frequency.value = h; g.gain.setValueAtTime(0, at + d); g.gain.linearRampToValueAtTime(.075, at + d + .006); g.gain.exponentialRampToValueAtTime(.0006, at + d + .30); o.connect(g).connect(this.master); o.start(at + d); o.stop(at + d + .32); } }
  finish() { if (!this.ctx) return; const n = this.now(), k = Math.ceil((n + .04 - this.t0) / (BEAT / 2)), at = this.t0 + k * BEAT / 2; this.finAt = at; this.fv = this.shot('finale', at, 1.1, this.mus); }
  levels(o) {
    const L = {}; if (o.mode === 'intro') { L.padA = .55; L.pianoA = .6; } else if (o.mode === 'bridge') { const u = o.br; L.padB = cv([[0, .3], [8, .8], [60, .7]], u); L.arpB = cv([[4, 0], [12, .6], [60, .5]], u); L.leadB = cv([[14, 0], [20, .5], [38, .75], [58, .5]], u); L.choirB = cv([[16, 0], [28, .7], [40, .6], [60, .3]], u); L.bassB = cv([[10, 0], [13, .6], [60, .6]], u); L.drums2 = cv([[30, 0], [34, .5], [56, .5], [60, 0]], u); }
    else if (o.mode === 'fin') { const u = this.finAt == null ? 99 : this.now() - this.finAt; if (u > 26) { L.padA = .5; L.pianoA = .6; } } else for (const k in M) L[k] = cv(M[k], o.s); return L;
  }
  update(o) {
    if (!this.ctx || this.off) return; const now = this.now(), st = o.mode === 'stop', br = o.mode === 'bridge', fin = o.mode === 'fin'; if (!fin && this.fv) { this.fv.n.gain.setTargetAtTime(0, now, .3); this.fv = null; this.finAt = null; }
    if (Math.abs(o.s - (this.ls ?? o.s)) > 400) this.jumped = true; const L = this.levels(o), F = {}; for (const k in FX) F[k] = FX[k](o.s, o.night, o.kerb); if (o.mode === 'intro') { F.kerb = .25; F.roar = .12; F.pack = 0; } if (br) { for (const k in F) F[k] = 0; F.wind = .85; F.pack = o.pack || 0; F.cable = cv([[8, .2], [20, .8], [34, .7], [44, .3]], o.br); F.sea = cv([[0, .8], [12, .3], [16, 0]], o.br); } if (fin) { const u = now - (this.finAt ?? now); F.roar = cv([[0, 1.15], [9, 1.1], [16, .7], [30, .42]], u); F.kerb = .8; F.pack = 0; F.wind = 0; } if (!o.moving) F.pack = 0;
    for (const [T, mus] of [[L, 1], [F, 0]]) for (const k in mus ? M : FX) { let v = T[k] || 0; const g = this.n[k]; if (v > .012 && !g) { if (this.buf[k]) this.voice(k, mus); else this.load(k); } if (g) { if (Math.abs(v - g.v) > .008 || (v === 0 && g.v)) { g.g.gain.setTargetAtTime(v, now, fin ? .12 : this.jumped ? .18 : v > g.v ? .28 : .35); g.v = v; } if (v < .012 && !this.keep) { g.idle += o.dt; if (g.idle > 9) this.drop(k); } else g.idle = 0; } } this.jumped = false;
    // look ahead so that the next layers are ready before they are needed
    if (!this.keep && (this.la = (this.la || 0) - o.dt) < 0) { this.la = 1; const s2 = o.s + 700 + (o.real ? 0 : 900); if (o.mode === 'run') { for (const k in M) if (!this.buf[k] && (cv(M[k], s2) > .01 || cv(M[k], o.s + 500) > .01)) this.load(k); for (const k in FX) if (!this.buf[k] && FX[k](s2, o.night, o.kerb) > .01) this.load(k); if (o.s > 11600 && o.s < T_OUT) { this.load('riser'); this.load('hits'); } if (o.s > 18500) this.load('finale'); if (o.s > 11500 && o.s < T_OUT || o.real) this.load('breath'); } }
    const tun = inn(o.s) * (br || fin ? 0 : 1), set = (p, v, c = .15) => { if (p._v !== v) { p._v = v; p.setTargetAtTime(v, now, c); } };
    set(this.echo.gain, Math.round(tun * 20) / 20 * .62); set(this.fxe.gain, Math.round(tun * 10) / 10 * .5); set(this.mlp.frequency, st ? 750 : o.s > T_IN - 160 && o.s < T_IN && !br && !fin && o.mode === 'run' ? Math.round(19000 * Math.exp(-(o.s - T_IN + 160) / 60) / 100) * 100 + 600 : tun ? 5200 : 19000, st ? .12 : .06); set(this.mus.gain, o.mus ? o.mus : st ? .55 : o.real ? .36 : tun && !fin ? .85 : o.mode === 'intro' ? .7 : .92, .2); set(this.fx.gain, st ? .75 : .95);
    if (o.buzz) this.buzz(now + .01);
    // footsteps on the grid
    const gk = Math.ceil((now + .005 - this.t0) / (BEAT / 2)); if (this.step < gk || this.step > gk + 4) this.step = gk; while (this.t0 + this.step * BEAT / 2 < now + .14) { if (o.moving && o.mode === 'run' && this.buf.steps) { const b = this.buf.steps; if (this.on == null) { const d = b.getChannelData(0); let i = 0; while (i < 9000 && Math.abs(d[i]) < .03) i++; this.on = Math.max(0, i / b.sampleRate - .002); } const i = (this.step * 5 + (this.step >> 3)) % 12, s = this.ctx.createBufferSource(), g = this.ctx.createGain(), at = this.t0 + this.step * BEAT / 2; s.buffer = b; g.gain.value = (o.real ? 1 : tun ? .6 : .36) * (.9 + .2 * ((this.step * 7) % 5) / 5); s.connect(g).connect(this.ft); s.start(Math.max(now, at), this.on + i * .3, .24); if (this.step % 8 === 0 && this.buf.breath && (tun || o.real)) this.shot('breath', Math.max(now, at), o.real ? .95 : .2, this.ft); } this.step++; }
    this.beat = ((now - (this.ctx.outputLatency || 0) - this.t0) / BEAT % 1 + 1) % 1; 
    if (o.mode === 'run') { const a = this.ls ?? 0, b = o.s; if (b > a && b - a < 60) { for (const [s, k] of CUES) if (a < s && b >= s) this.cue(k); if (this.buf.riser && !this.ris && b > 12700 && b < T_OUT) { let t = 0; for (let q = b; q < T_OUT && t < 7; q += 4) t += 4 / (o.v || journeyV(q)); if (t <= 5.95 / RATE) { this.ris = this.shot('riser', now + .01, .9, this.mus); } } if (a < T_OUT && b >= T_OUT) this.shot('hits', now + .01, 1.05, this.mus); } if (b > T_OUT || b < 12700) this.ris = null; } if (st && this.ris) { this.ris.n.gain.setTargetAtTime(0, now, .1); this.ris = null; }
    this.ls = o.s;
  }
}

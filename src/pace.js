// Even-effort pacing. Pure functions so they can be tested without a browser.
export const HALF = 21097.5;

// Relative cost of running at grade g (percent). ESTIMATE: a softened gradient-adjusted-pace curve.
// Up costs about 3.3 % per 1 %, down gives back about 1.8 % per 1 % and flattens out (steep descents stop helping).
export function effort(g) {
  if (g >= 0) return 1 + 0.033 * g + 0.0012 * g * g;
  const d = -g; return 1 - 0.0195 * d + 0.0022 * d * d;
}

// course: {total, step, z[]}. Returns cumulative time (s) at each sample for a goal in seconds.
export function buildPlan(course, goal) {
  const n = course.z.length, S = new Float64Array(n), T = new Float64Array(n), f = new Float64Array(n);
  for (let i = 0; i < n; i++) S[i] = i === n - 1 ? course.total : i * course.step;
  const win = Math.round(60 / course.step);            // look at ~120 m of road, as a runner's effort does
  for (let i = 0; i < n; i++) {
    const a = Math.max(0, i - win), b = Math.min(n - 1, i + win);
    f[i] = effort(100 * (course.z[b] - course.z[a]) / (S[b] - S[a]));
  }
  for (let i = 1; i < n; i++) T[i] = T[i - 1] + (S[i] - S[i - 1]) * (f[i] + f[i - 1]) / 2;
  const k = goal / T[n - 1];
  for (let i = 0; i < n; i++) T[i] *= k;
  T[n - 1] = goal;
  return { goal, S, T, total: course.total };
}
function lerpAt(X, Y, x) {
  let lo = 0, hi = X.length - 1;
  if (x <= X[0]) return Y[0]; if (x >= X[hi]) return Y[hi];
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (X[m] <= x) lo = m; else hi = m; }
  return Y[lo] + (Y[hi] - Y[lo]) * (x - X[lo]) / (X[hi] - X[lo]);
}
export const timeAt = (p, s) => lerpAt(p.S, p.T, s);
export const distAt = (p, t) => lerpAt(p.T, p.S, t);
export function paceAt(p, s) {                          // seconds per km around s
  const a = Math.max(0, s - 25), b = Math.min(p.total, s + 25);
  return (timeAt(p, b) - timeAt(p, a)) / (b - a) * 1000;
}
// Whole-second splits: round the running total, then difference it. They always sum to the goal exactly.
export function splits(p) {
  const marks = []; for (let k = 1; k * 1000 < p.total; k++) marks.push(k * 1000); marks.push(p.total);
  let prev = 0, ps = 0;
  return marks.map((m) => {
    const cum = m === p.total ? Math.round(p.goal) : Math.round(timeAt(p, m));
    const r = { from: ps, to: m, split: cum - prev, cum }; prev = cum; ps = m; return r;
  });
}
export function hms(t) { t = Math.round(t); const h = Math.floor(t / 3600), m = Math.floor(t / 60) % 60, s = t % 60; return `${h}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`; }
export function ms(t) { t = Math.round(t); return `${Math.floor(t / 60)}:${String(t % 60).padStart(2, '0')}`; }

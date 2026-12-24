// The course at eye level: a smooth line she runs on, how wide the race lane is, and what stands beside it.
// Widths, bridges and fronts are read off the survey; the reading of what each strip is (kerb, hedge, wall) is by hand.
import { T_IN, T_OUT } from '../aerial/tunnel.js';
const lerp = (T, s) => { let a = 0, b = T.length - 1; if (s <= T[0][0]) return T[0]; if (s >= T[b][0]) return T[b]; while (b - a > 1) { const m = (a + b) >> 1; T[m][0] <= s ? a = m : b = m; } const p = T[a], q = T[b], f = (s - p[0]) / (q[0] - p[0]); return p.map((v, i) => v + (q[i] - v) * f); };
// metres right of the line: left edge, right edge of the race lane
const LANE = [[0, -5.35, 4.55], [2150, -5.35, 4.55], [2205, -7, 7.2], [2560, -6.6, 6.2], [2600, -4.6, 4.4], [2740, -4.6, 4.4], [2790, -7, 5], [2930, -7.4, 5.6], [2990, -6.6, 4.6], [3060, -5.6, 4.4], [3120, -6, 6], [3200, -6.2, 4.8], [3560, -6, 4.8], [3760, -6, 5.6], [4120, -5.4, 5], [4540, -3.8, 5.2], [4900, -4.4, 5.8], [5040, -4.8, 7], [5300, -4.8, 7], [5480, -4.8, 5.6], [5640, -4.4, 4.4], [5870, -4.4, 4.4], [5920, -4.2, 5.2], [5960, -3.9, 4.8], [5985, -4.3, 4.6], [6020, -4.6, 4.4], [6060, -4.5, 4.4], [6800, -4.6, 4.4], [6845, -4.7, 4.4], [6880, -4.1, 4.6], [6932, -4.2, 5], [6990, -6, 5], [7020, -8, 5], [7420, -9, 5.4], [8050, -9, 5.8], [8320, -8, 7], [8760, -7.8, 6.8], [9500, -8.2, 6.8], [9850, -8.8, 8.2], [10180, -8.4, 8.6], [10480, -7, 8.4], [10860, -7, 9], [11120, -7.6, 9], [11300, -9, 9], [11470, -9, 8], [11600, -8.4, 6.2], [T_IN, -5.6, 5.4], [T_OUT, -5.6, 5.4], [13800, -6, 5.6], [13900, -5.4, 5.2], [14060, -4.6, 6], [14220, -5.4, 6], [14320, -3.6, 4.4], [14600, -4, 4.6], [14700, -4.2, 6], [14860, -4.6, 7], [14980, -5, 6.2], [15780, -5.4, 5.6], [15900, -5, 5], [15990, -3.4, 5], [16120, -3.2, 5.4], [16200, -4.6, 5], [16260, -5.4, 3.8], [16500, -4.8, 3.8], [16620, -3.8, 3.8], [16780, -3.8, 3.8], [16840, -3.6, 4], [17100, -3.4, 4], [17330, -4, 3.6], [17460, -4.6, 5], [17600, -5.4, 5.2], [18900, -5.6, 5.4], [19140, -6, 5.6], [19680, -6, 5.6], [19780, -4.6, 5], [19800, -3.8, 4.4], [20030, -3.8, 4.4], [20060, -5, 5], [20120, -5, 6], [20170, -7.6, 6.4], [20620, -8, 6.4], [20770, -8, 6.6], [20830, -5, 5], [20860, -3.4, 4.2], [20900, -3.6, 4], [20960, -4.4, 4.6], [21097, -4.4, 4.6], [21400, -4.4, 4.6]];
// tables of drinks and the U-turn take a little of the lane away
export const DRINK = [[4010, 4058], [5800, 5848], [8010, 8066], [11205, 11262], [14700, 14748], [16690, 16732], [19250, 19300]];
// zones. L and R list the strips going outwards from the lane, both starting at road level:
//  |  crowd barrier   :  cones   u d  step up / down   k  kerb stone   p a r g c  paving, asphalt, road, grass, concrete (width)   J  concrete barrier
//  P  bridge parapet   H  hedge (width/height)   W  wall (height, or g = up to that height above sea)   N  noise barrier   R  railing   S  sea railing
//  T  row of trees (spacing/height)   l  lamp posts (spacing)   F  building fronts   X  end
const Z = [
  [-120, '| a.2 u k p3 T9/11 F', '| a.05 u c1.1 l34 d r10 R u k p2.6 T11/10 F', 0],
  [370, '| a.2 u k F', '| a.05 u c1.1 R l34 d r10 u k R F', 0],
  [2160, '| a9 X', '| a16 X', 3],
  [2185, '| a9 X', '| a4 u k p12 X', 3],
  [2204, '| a.2 u k F', '| a.2 u k F', 0],
  [2566, '| a8 X', '| a8 X', 3],
  [2600, '| a.05 u c1.3 T10/7 l36 d r10 u k p3 X', '| a.2 u k p2.4 T12/8 F', 0],
  [2745, '| a.05 u c1.4 d r12 X', '| a.2 u k p2.4 T12/8 F', 0],
  [2935, '| a.2 u k p3 R X', '| a.2 u k p2.2 H1/1.1 p3 X', 0],
  [3110, '| a.05 u c1 l36 d r8 u k p2 X', '| a.2 u k g4 T8/7 X', 0],
  [3225, '| a.05 u c1.8 l32 d a11 X', '| a.2 u k p2.6 R g3 T10/7 X', 0],
  [3560, 'J a7 X', '| a.2 u k p1.6 b7/4 T7/8 X', 1],
  [3752, 'J a3.4 Wg19', '| a.2 u k p1.4 g3 T7/9 g4 T6/10 X', 1],
  [4138, 'J a1.6 X', 'J c1.2 W6.4', 1],
  [4546, 'P', 'P', 1],
  [4730, 'J a1 W2.2>7', 'P', 1],
  [4870, 'J g3 T14/6 X', 'J g4 T8/8 X', 1],
  [5050, 'J g3.4 T15/5 X', 'J g4 T9/7 X', 1],
  [5560, 'P', 'P', 1],
  [5884, 'J X', 'P', 1],
  [5930, ': a.4', 'P', 1],
  [6415, ': a.4', 'P', 6], // no lane marks where everyone swings round
  [6424, '', '', 6],
  [6441, ': a.4', 'J r14 P', 6],
  [6454, ': a.4', 'J r14 P', 1],
  [6932, 'P', 'J r14 P', 1],
  [6960, 'P', 'J l45 r14 P', 1],
  [8316, 'c.6 W9', 'J l45 r14 P', 1],
  [8712, 'P', 'J l45 r14.5 P', 1],
  [9596, 'J c1 N4.5', 'J l45 r14.5 P', 1],
  [9846, 'J c1 N4.5', ': a11 J g3 X', 1],
  [10040, 'J g3 T8/8 g5 T7/9 X', ': a11 J g3 T9/8 X', 1],
  [10880, 'J g2 X', ': a13 J g3 X', 1],
  [11130, ': a10 J X', ': a16 J X', 1],
  [11440, ': a5 Wg8', ': a.4 J r13 X', 1],
  [11560, 'a.6 J a1.4 Wg6', 'J a.4 r13 a.5 Wg6', 1],
  [T_IN, '', '', 1],
  [T_OUT, 'a.4 J a5 Wg6.4', 'J a.5 r12 a.5 Wg6.4', 1],
  [13792, 'a.4 J b5/2.2 X', 'J r12 J X', 1],
  [13880, 'J g4 T12/5 X', 'J r11 J g2 X', 1],
  [14060, 'J a3 X', 'J a8 X', 1],
  [14300, 'P', 'J W3.4>.3', 1],
  [14612, 'P', 'a4 P', 1],
  [14880, 'P', 'J r11 P', 1],
  [15452, 'P', 'J a6 X', 1],
  [15780, 'P', 'P', 0],
  [15985, '| a.2 u k g1.4 H1.4/1.4 g8 T9/8 X', '| a.2 u k p2 W7', 0],
  [16112, '| a.2 u k p2 H1/1.1 g6 T9/8 X', '| a.2 u k p2.4 H1/1.1 g5 T9/8 X', 0],
  [16206, '| a7 X', '| a4 X', 3],
  [16244, '| a.2 u k g1.4 H1.2/1.3 g3 X', '| a.2 u k H1.4/1.1 g6 T8/7 X', 0],
  [16520, '| a.2 u k g1 W1.2>4.6', '| a.2 u k H1.4/1.1 g6 T8/7 X', 0],
  [16700, '| a.2 u k g5 T7/8 X', '| a.2 u k H1.4/1.1 g6 T8/7 X', 0],
  [16792, '| a5 X', '| a3 X', 3],
  [16834, '| a.2 u k p4.6 T10/8 R X', '| a.2 u k H1.4/1 g6 T8/7 X', 0],
  [17320, '| a.2 u k p2.4 T7/8 W2.6', '| a.2 u k g3 T9/9 g5 T8/10 X', 0],
  [17446, '| a4 W2.6', '| a7 X', 3],
  [17480, '| a.2 u k p2.4 W2.6', '| a.2 u k p2.4 W2.6', 0],
  [17590, '| a.2 u k p2.4 H1/.9 g7 T9/6 X', '| a.05 u c2.4 H1.6/.8 l34 d r7.4 u k p3 g5 T10/6 X', 0],
  [18146, '| a.2 u c.5 d Wg5.6', '| a.05 u c1 d r8 Wg5.6', 0],
  [18326, '| a.2 u k p2.4 H1/.9 g7 T9/6 X', '| a.05 u c2.4 H1.6/.8 l34 d r7.4 u k p3 g5 T10/6 X', 0],
  [18740, '| a.2 u k p4.4 S X', '| a.2 u k p4.4 S X', 0],
  [18932, '| a.2 u k p7 X', '| a.2 u k p7 X', 0],
  [19098, '| a.2 u k p3 H1/1 g4 T10/6 X', '| a.2 u k p2.6 H1.2/1 g4 T8/7 X', 0],
  [19684, '| a5 X', '| a5 X', 3],
  [19716, '| a.2 u k p3 T10/7 X', '| a.2 u k p3 T8/7 X', 0],
  [19790, 'P', 'P', 0],
  [20036, '| a.2 u k F', '| a.2 u k F', 0],
  [20112, '| a9 X', '| a12 X', 3],
  [20150, '| r5.4 u k F', '| a.2 u k F', 2],
  [20640, '| r7 u k F', '| a.2 u k F', 2],
  [20796, '| a10 X', '| a8 X', 3],
  [20846, '| a.2 u k F', '| a.2 u k F', 0],
  [20902, '| a6 X', '| a6 X', 3],
  [20930, '| g5 T7/9 g8 T8/10 X', '| g5 T7/9 g8 T8/10 X', 4],
  [20992, '| C30 X', '| C30 X', 5],
];
const parse = (t) => { const S = [], I = []; let o = 0, h = 0; const seg = (w, dh, k, x) => { S.push({ o0: o, h0: h, o1: o + w, h1: h + dh, k, ...x }); o += w; h += dh; }; for (const q of t.split(' ').filter(Boolean)) { const c = q[0], a = q.slice(1).split(/[/>]/), n = parseFloat(a[0]), m = parseFloat(a[1]);
  if (c === '|') I.push({ t: 'bar', o: .05, h }); else if (c === ':') I.push({ t: 'cone', o: .15, h }); else if (c === 'u') seg(0, .14, 5); else if (c === 'd') seg(0, -.14, 5); else if (c === 'k') seg(.18, 0, 4); else if (c === 'p') seg(n, 0, 3); else if (c === 'a') seg(n, 0, 1, { n: 0 }); else if (c === 'r') q[1] === 'U' ? seg(parseFloat(q.slice(2)), 0, 0, { n: 2 }) : seg(n, 0, 1, { n: Math.max(1, Math.round(n / 3.4)) }); else if (c === 'g') seg(n, 0, 7); else if (c === 'c') seg(n, 0, 2); else if (c === 'C') seg(n, 0, 11);
  else if (c === 'J') { I.push({ t: 'jer', o, h }); seg(.10, .20, 13); seg(.10, .14, 13); seg(.05, .52, 13); seg(.14, 0, 13); seg(.05, -.52, 13); seg(.10, -.14, 13); seg(.10, -.20, 13); }
  else if (c === 'P') { seg(.06, .95, 13); seg(.26, 0, 13); I.push({ t: 'steel', o: o - .13, h }); seg(.04, -3.1, 12); } else if (c === 'H') { seg(.10, .24, 2); seg(.05, m - .24, 8); seg(n, .06, 8); seg(.05, -(m - .3), 8); seg(.05, -.0, 8); h = S[S.length - 1].h1; } else if (c === 'b') seg(n, m, 7);
  else if (c === 'W') { q[1] === 'g' ? S.push({ o0: o, h0: h, o1: o, h1: 0, k: 6, g: parseFloat(q.slice(2)) }) : S.push({ o0: o, h0: h, o1: o, h1: n, k: 6, hb: m || n }); S.push({ o0: o, h0: 0, o1: o + .5, h1: 0, k: 2, top: 1 }); o += .5; } else if (c === 'N') { seg(.12, .9, 13); seg(.02, n - .9, 9); seg(.12, .02, 10); }
  else if (c === 'B') { seg(.30, .16, 13); I.push({ t: 'para', o: o - .15, h }); } else if (c === 'R') I.push({ t: 'rail', o: o - .1, h }); else if (c === 'S') I.push({ t: 'sea', o: o - .2, h }); else if (c === 'T') I.push({ t: 'tree', o: S.length && S[S.length - 1].k !== 4 ? (S[S.length - 1].o0 + o) / 2 : o, h, sp: n, sz: m }); else if (c === 'l') I.push({ t: 'lamp', o: S.length && S[S.length - 1].k === 2 ? (S[S.length - 1].o0 + o) / 2 : o - .3, h, sp: n }); else if (c === 'F') { S.push({ o0: o, h0: h, o1: 99, h1: h, k: 3, f: 1 }); I.push({ t: 'front', o, h }); } else if (c === 'X') { S.push({ o0: o, h0: h, o1: o + .02, h1: h - 1.6, k: 12 }); } }
  return { S, I, o }; };
const zones = (Z, end) => Z.map((z, i) => ({ a: z[0], b: Z[i + 1]?.[0] ?? end, L: parse(z[1]), R: parse(z[2]), st: z[3], bar: /^\|/.test(z[1]) }));
export const ZONES = zones(Z, 21150);
// building fronts: from, to, side, nearest and furthest believable front, gap beyond, least height, use only the walls above the trees
export const FRONTS = [[0, 370, 1, 18.6, 20, 24, 14, 1], [370, 2150, -1, 9.3, 11.6, 15, 14], [370, 2160, 1, 18.9, 21, 27, 14], [2200, 2562, -1, 11.4, 14, 22, 14], [2200, 2562, 1, 14.4, 18, 22, 14], [2600, 2930, 1, 9.4, 13, 18, 12], [20004, 20112, -1, 10.4, 12.6, 16, 16], [20004, 20112, 1, 10.6, 12.6, 16, 16], [20146, 20640, -1, 16.4, 20.4, 27, 14], [20146, 20640, 1, 10.2, 13, 21, 14], [20646, 20792, -1, 18, 20.4, 27, 14], [20646, 20792, 1, 11, 14.6, 21, 14], [20846, 20902, -1, 5.8, 8, 11, 14], [20846, 20902, 1, 6.6, 9, 12, 14]];
export const LOTS = [{ side: -1, a: 46, b: 264, fr: 18.2, h: 7.6, low: 1 }, { side: 1, a: 2185, b: 2204, fr: 15.6, h: 16.4, low: 1 },
  // Hennessy Road, seen from Marsh Road: the far side straight ahead, and the inner corner
  ...[[20086, 20101, 52, 1], [20101, 20116, 66, 4], [20116, 20131, 58, 0], [20131, 20146, 70, 3]].map(([a, b, h, st]) => ({ side: 1, s0: 20146, near: 20098, a, b, fr: 13, up: 13, h, st })), { side: -1, s0: 20146, a: 20118, b: 20132, fr: 16.4, up: 14, h: 61, st: 5 }, { side: -1, s0: 20146, a: 20132, b: 20146, fr: 16.4, up: 14, h: 61, st: 5 }]; // the low arcade along Kowloon Park, the foot of the corner tower in Mong Kok
// buildings wrapped in green site netting, white hoarding round the foot: Site 3 and its neighbour on the Central waterfront, still going up in
// the survey. side, from, to, front, back, height
export const SITE = [[1, 16209, 16277, 18.4, 48, 44], [-1, 17396, 17522, 9.2, 45, 44], [1, 17470, 17534, 8.4, 48, 44]];
// lumps in the photo model beside the road (blurred trees, lamp posts, loose scraps): nothing above road level is kept here.
// side, from, to, nearest, furthest
export const CLEAR = [[1, 5996, 6330, 4.4, 42], [1, 16208, 16278, 7, 18.2], [1, 16278, 16345, 7, 40], [-1, 17328, 17396, 6, 42]];
// everything that crosses overhead. s, width along the road, clear height, kind, how far it is turned (degrees), from u, to u
export const OVER = [
  [1034, 9, 8.6, 'fly', 0], [2489, 4, 8.4, 'foot', 0], [2507, 8, 11, 'fly', 0], [2875, 11, 7.6, 'fly', 28, -34, 16], [3100, 6, 9, 'white', -20], [3372, 6, 13.5, 'foot', 42], [3580, 13, 6.6, 'fly', 8], [3610, 22, 7.4, 'fly', 14, -40, 14],
  [4856, 13, 8.6, 'fly', 74, -60, 60], [4924, 5, 15, 'truss', 14, -50, 50], [5012, 10, 7.2, 'fly', 60, -30, 40], [5034, 9, 7.2, 'fly', 0, -30, 12], [5365, 12, 14, 'fly', 52, -40, 40], [5406, 6, 16, 'truss', 6, -60, 60], [5445, 26, 14, 'fly', 10, -40, 40], [5520, 34, 14, 'fly', 14, -40, 12],
  [7452, 9, 14, 'fly', 14, -50, 50], [7436, 11, 9, 'fly', 58, -60, 60], [7942, 9, 13, 'truss', -10, -60, 60], [9528, 4.4, 8, 'foot', 62, -40, 44], [9634, 5, 8.4, 'foot', 0, -16, 44], [9748, 5, 8, 'foot', -66, -40, 44], [10319, 14, 12, 'fly', 4], [10470, 7, 8.6, 'fly', 32, -40, 40], [10492, 7, 8.6, 'fly', 34, -40, 40], [10577, 8, 7.4, 'fly', 12, -40, 40], [10880, 28, 8, 'fly', 0, -40, 40], [11090, 9, 8.6, 'fly', 34, -40, 18],
  [11384, 9, 9, 'toll', 0, -34, 40], [14080, 11, 8.6, 'fly', 8, -30, 30], [14126, 13, 8.8, 'fly', 34, -40, 40], [14258, 11, 8.6, 'fly', 68, -40, 40], [15916, 6, 8.6, 'foot', 26, -34, 34], [16584, 6, 8.8, 'foot', 12, -34, 34], [17036, 6, 9, 'foot', 4, -8, 30], [17346, 7, 8, 'foot', 20, -22, 30], [18780, 32, 7.6, 'deck', 0, -9, 34], [19398, 6, 9.6, 'foot', 0, -20, 34], [20268, 27, 7.8, 'fly', 4], [20434, 6, 8.6, 'foot', 4], [20818, 5, 8.4, 'ring', 0], [20914, 13, 7.4, 'fly', 14]];
// roads inside or under buildings. from, to, clear height, left edge, right edge, kind
export const COVER = [[4144, 4544, 6.6, -9.4, 9.6, 'pod'], [18196, 18257, 5.6, -8.4, 17, 'park'], [18937, 19094, 9.4, -16, 18, 'hall']];
// highways on legs running beside her. from, to, inner u, outer u, height of the deck underside
export const DECK = [[2762, 2868, -11, -24, 7.4], [3232, 3566, -9.4, -27, 6.8], [3630, 3744, -10, -30, 8.4], [4930, 5552, -10, -34, 15], [5040, 5330, 13, 30, 15], [10890, 11080, -10.6, -19, 7.4], [14178, 14290, 12, 22, 8]];
// sign gantries. s, boards from left to right (index in road.ktx2), first u, last u; r = seen from the back because she runs against the usual traffic
export const GANTRY = [[3792, [15], -11, 6, 1], [3862, [13, 14], -9, 7], [5742, [5], -6, 6, 1], [5868, [0, 5], -6, 6, 1], [5986, [0, 1], -15, 6, 1], [6212, [0, 1, 5], -31, -15], [6462, [0, 1], -15, 5.6], [6656, [7, 7], 5, 20, 1], [6806, [6, 0, 1], -5, 6], [6998, [6, 0], -9, 6], [7262, [7, 7], 6, 21, 1], [7462, [2, 0], -10, 7], [7660, [7, 7], 6, 22, 1], [7922, [2, 0, 1], -10, 7], [8404, [7, 7], 8, 24, 1], [9343, [3, 0, 1], -9, 8], [9840, [3, 4, 0, 1], -10, 22], [10146, [4], -12, 6], [10467, [4, 0], -9, 10], [10748, [4, 0, 1], -10, 13], [10766, [7, 7], 12, 26, 1], [11020, [0, 1, 1], -9, 18], [11622, [1, 1], -10, 7], [13716, [8, 9], -9, 7], [13846, [10, 8, 9], -7, 7], [14024, [10, 8], -6, 9], [14152, [8, 9], -8, 9], [14376, [8], -5, 6], [14980, [9, 8], -7, 7], [15290, [8], -7, 8], [15496, [9, 8], -8, 7], [15742, [15, 8], -7, 7], [15878, [15], -7, 8], [16004, [11], -5, 6]];
// street name plates: s, plate, side
export const PLATE = [[2226, 0, -1], [2520, 0, 1], [2616, 1, 1], [2820, 1, 1], [3250, 2, 1], [15994, 3, -1], [16130, 3, 1], [16270, 4, 1], [16600, 4, 1], [16880, 4, -1], [17240, 4, -1], [17500, 5, 1], [17620, 6, -1], [18120, 6, -1], [18360, 6, -1], [18760, 7, -1], [19120, 8, -1], [19500, 8, 1], [19740, 9, 1], [20046, 9, -1], [20162, 10, 1], [20300, 10, 1], [20560, 10, 1], [20660, 11, 1], [20770, 11, 1], [20852, 12, -1], [30, 13, -1], [420, 13, -1], [20936, 14, -1]];
// boards put up for the race: s, board, side
export const BOARD = [[3985, 0, -1], [5776, 0, -1], [6060, 1, 1], [6300, 1, 1], [7985, 0, -1], [11180, 0, -1], [14672, 0, -1], [16664, 0, -1], [19226, 0, -1], [20097.5, 4, 1], [20697.5, 5, 1], [20897.5, 6, 1], [9000, 3, -1], [12600, 3, -1], [2196, 3, -1], [11460, 3, -1], [17566, 3, -1], [16880, 7, 1], [7200, 7, -1], [20180, 7, -1]];
export const DEN = [[-20, 1], [260, 1], [420, .62], [980, .8], [1100, .6], [2100, .6], [2250, .8], [2500, .4], [2900, .2], [3200, .10], [3700, .04], [4100, 0], [15900, 0], [16100, .08], [16900, .16], [17300, .14], [17620, .24], [18740, .3], [18950, .34], [19090, .3], [19680, .4], [19790, 0], [20034, 0], [20044, .7], [20160, .85], [20600, 1], [21400, 1]];
export const den = (s) => lerp(DEN, s)[1];
// everything one course needs. The race itself, and the bonus run over Stonecutters Bridge
export const RACE = { id: 'race', LANE, ZONES, FRONTS, LOTS, SITE, CLEAR, OVER, COVER, DECK, GANTRY, PLATE, BOARD, DRINK, DEN, tin: T_IN, tout: T_OUT, turn: 6432, end: 21150 };
export const BRIDGE = { id: 'bridge', LANE: [[1200, -12, 7.6], [1480, -11.8, 7.2], [1580, -11.6, 6.4], [1800, -8.6, 5.7], [1840, -8, 6.1], [3190, -8, 6.1], [3260, -9, 6.6], [4076, -6, 4]], ZONES: zones([[-120, 'P', 'P', 1], [1808, 'B c2.8 B X', 'B c.3 X', 1], [3236, 'P', 'P', 1]], 4200), FRONTS: [], LOTS: [], SITE: [], OVER: [], COVER: [], DECK: [], GANTRY: [], PLATE: [], BOARD: [], DRINK: [], DEN: [[0, 0], [1e5, 0]], tin: 1e9, tout: 1e9, turn: 1e9, end: 4060 };
export class Way {
  constructor(line, total, tb = RACE) {
    this.tb = tb; this.total = total; const B = this.B = 130, N = this.N = Math.ceil(total) + B + 330, n = line.x.length, st = line.step, X = this.X = new Float32Array(N), Y = this.Y = new Float32Array(N), Zz = this.Z = new Float32Array(N), P = [line.x, line.y, line.z], k = Math.floor(total / st), at = (A, s) => { const u = Math.max(0, Math.min(k - 1e-6, s / st)), i = Math.floor(u), f = u - i, a = A[Math.max(0, i - 1)], b = A[i], c = A[Math.min(k, i + 1)], d = A[Math.min(k, i + 2)]; return b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a))); };
    const e = k * st, d0 = P.map((A) => (A[4] - A[0]) / (4 * st)), d1 = P.map((A) => (A[k] - A[k - 5]) / (5 * st)); for (let i = 0; i < N; i++) { const s = i - B, v = P.map((A, j) => s < 0 ? A[0] + d0[j] * s * (j < 2 ? 1 : 0) : s > e ? A[k] + d1[j] * (s - e) * (j < 2 ? 1 : 0) : at(A, s)); X[i] = v[0]; Y[i] = v[1]; Zz[i] = v[2]; }
    const nm = (A) => { const l = Math.hypot(d1[0], d1[1]); void A; return l; }; nm(); const H = new Float64Array(N); for (let i = 0; i < N; i++) { const a = Math.max(0, i - 3), b = Math.min(N - 1, i + 3); H[i] = Math.atan2(Y[b] - Y[a], X[b] - X[a]); if (i) { let q = H[i] - H[i - 1]; while (q > Math.PI) { H[i] -= 2 * Math.PI; q -= 2 * Math.PI; } while (q < -Math.PI) { H[i] += 2 * Math.PI; q += 2 * Math.PI; } } } this.H = H;
    const K = this.K = new Float32Array(N); for (let i = 4; i < N - 4; i++) K[i] = -(H[i + 4] - H[i - 4]) / 8; // + bends to her right
  }
  _(A, s) { const u = Math.max(0, Math.min(this.N - 1.001, s + this.B)), i = Math.floor(u); return A[i] + (A[i + 1] - A[i]) * (u - i); }
  k(s) { return this._(this.K, s); } z(s) { return this._(this.Z, s); } hd(s) { return this._(this.H, s); }
  // course position -> world. s along, u to her right, h up. On the inside of a tight bend everything squeezes up instead of folding over
  at(s, u = 0, h = 0) { const k = this.k(s), q = k * u; if (q > .72) u = (.72 + .2 * (1 - Math.exp(-(q - .72)))) / k; const a = this.hd(s), x = this._(this.X, s), y = this._(this.Y, s), z = this._(this.Z, s); return [x + Math.sin(a) * u, z + h, -(y - Math.cos(a) * u)]; }
  dir(s) { const a = this.hd(s), x = Math.cos(a), y = Math.sin(a); return { f: [x, 0, -y], r: [y, 0, x], b: [-x, 0, y], l: [-y, 0, -x] }; }
  slope(s) { return (this.z(s + 5) - this.z(s - 5)) / 10; }
  head(s) { const a = this.hd(s); return Math.atan2(Math.cos(a), -Math.sin(a)); } // compass turn for a figure facing along the course
  zoneAt(s) { const Z = this.tb.ZONES; let a = 0, b = Z.length - 1; while (a < b) { const m = (a + b + 1) >> 1; Z[m].a <= s ? a = m : b = m - 1; } return Z[a]; }
  den(s) { return lerp(this.tb.DEN, s)[1]; }
  lane(s) { const v = lerp(this.tb.LANE, s); return { l: v[1], r: v[2] }; }
  // where runners may be: tables narrow the lane
  room(s) { const L = this.lane(s); for (const [a, b] of this.tb.DRINK) if (s > a - 14 && s < b + 8) L.l += 1.5 * Math.min(1, (s - a + 14) / 12, (b + 8 - s) / 8); return L; }
}

// Where she is, what to think. s = metres. sv:true gets a "real street" button; key moments also pre-simplify the far scenery.
export const PLACES = [
  { s: 0, n: 'Nathan Road, Tsim Sha Tsui', z: '尖沙咀彌敦道', sv: 1, cap: 'Breathe. Everyone goes out too fast here. You won’t.', tip: 'Start calmer than you feel. The first 2 km should seem almost too easy.' },
  { s: 700, n: 'Jordan', z: '佐敦', tip: 'Drop your shoulders and unclench your hands. The signs can do the shouting.' },
  { s: 1450, n: 'Yau Ma Tei', z: '油麻地', sv: 1, tip: 'Run straight lines. Weaving through the crowd adds metres you didn’t sign up for.' },
  { s: 2140, n: 'Mong Kok, turning into Argyle Street', z: '旺角亞皆老街', sv: 1, key: 1, cap: 'Mong Kok. First corner, two kilometres already gone.', tip: 'Take the corner wide and smooth. No surge out of it.' },
  { s: 3100, n: 'Cherry Street to Lin Cheung Road', z: '櫻桃街 · 連翔道', sv: 1, tip: 'The city opens up. Find your rhythm: light, quick steps, about 176 a minute.' },
  { s: 4060, n: 'Lin Cheung Road', z: '連翔道', tip: 'Take a few sips at the first drink table, even if you’re not thirsty.' },
  { s: 5050, n: 'Onto the highway', z: '上公路', sv: 1, tip: 'A gentle rise. Let the pace drift to {pace} a km and keep the effort the same.' },
  { s: 5740, n: 'Stonecutters Bridge comes into view', z: '昂船洲大橋', key: 1, cap: 'Stonecutters Bridge. You don’t have to climb it. Just look at it.', tip: 'It’s exposed and windy up here. Tuck in behind someone and let them work.' },
  { s: 6476, n: 'The U-turn, Tsing Kwai Highway', z: '青葵公路折返點', sv: 1, key: 1, cap: 'The turn. From here, every step is towards the finish.', tip: 'Shorten your stride into the turn, then give yourself 200 m to settle again.' },
  { s: 7600, n: 'West Kowloon Highway', z: '西九龍公路', tip: 'If you planned a gel, about now is good. Wash it down at the next table.' },
  { s: 8900, n: 'Past Olympic and Yau Ma Tei', z: '奧運 · 油麻地', sv: 1, cap: 'The quiet part. Let it be quiet.', tip: 'Count breaths, not kilometres. In for three steps, out for three.' },
  { s: 10549, n: 'Halfway', z: '半程', key: 1, cap: 'Halfway. You’ve done this much. You can do it again.', tip: 'Check in: jaw loose, hands loose, feet quick. You should still be able to speak a sentence.' },
  { s: 11250, n: 'Western Harbour Crossing', z: '西區海底隧道', sv: 1, key: 1, cap: 'There’s the Island, across the water. You’re about to run under it.', tip: 'Drink before the tunnel. It’s warm and still down there.' },
  { s: 12100, n: 'Going down', z: '隧道下坡', tip: 'Free speed. Lean slightly from the ankles and don’t brake with your heels.' },
  { s: 13010, n: 'The lowest point, about 30 m below sea level', z: '海底最深處', key: 1, cap: 'The lowest point. Nothing after this is deeper.', tip: 'GPS drops out in here. Trust your breathing, not your watch.' },
  { s: 13350, n: 'The climb out', z: '隧道上坡', cap: 'This is the hard one. It’s meant to be slower. Stay with it.', tip: 'The toughest stretch of the race. Short steps, strong arms. {pace} a km here is on plan.' },
  { s: 14045, n: 'Hong Kong Island', z: '香港島', sv: 1, key: 1, cap: 'And there it is.', tip: 'You’re out. Let your breathing come back before you think about pace.' },
  { s: 14900, n: 'Connaught Road West flyover', z: '干諾道西天橋', sv: 1, tip: 'Still rising a little. Hold the effort. The flat is coming.' },
  { s: 16050, n: 'Into Central', z: '中環', cap: 'Five kilometres to go. You know what five feels like.', tip: 'Five kilometres left. Pick a runner ahead and reel them in slowly.' },
  { s: 17150, n: 'Central Piers', z: '中環碼頭', sv: 1, key: 1, cap: 'The harbour is on your side now.', tip: 'Last chance for a gel or sports drink that will still help you.' },
  { s: 17900, n: 'Lung Wo Road', z: '龍和道', sv: 1, tip: 'This is where 2 hours is won. Not faster, just not slower.' },
  { s: 18950, n: 'Under the Convention Centre', z: '會議展覽中心', sv: 1, key: 1, cap: 'Two kilometres. {left} minutes. That’s all that’s left.', tip: 'Tall hips, quick feet. If it hurts, you’re doing it right.' },
  { s: 19750, n: 'Marsh Road, Wan Chai', z: '灣仔馬師道', sv: 1, tip: 'Swing your arms and your legs will follow.' },
  { s: 20120, n: 'Hennessy Road', z: '軒尼詩道', sv: 1, key: 1, cap: 'One kilometre. Listen to them.', tip: 'Start your build now. Pass one person, then the next.' },
  { s: 20610, n: 'Causeway Bay', z: '銅鑼灣', sv: 1, cap: 'Causeway Bay. Everyone here is shouting for you.', tip: 'Eyes up. Run tall for every person on this street.' },
  { s: 20860, n: 'Sugar Street', z: '糖街', sv: 1, key: 1, tip: 'The last corner. Everything you saved is for this.' },
  { s: 20985, n: 'Victoria Park', z: '維多利亞公園', key: 1, cap: 'Go, Yanni. Go!', tip: 'Don’t look at the clock. Look at the line, and run through it.' },
  { s: 21097.5, n: 'Finish, Victoria Park', z: '維多利亞公園終點', sv: 1, tip: 'Keep walking. Drink. Smile. Then find your person.' },
];
export function placeAt(s) { let r = PLACES[0]; for (const p of PLACES) if (s >= p.s - 1) r = p; return r; }

export function fill(t, o) { return t.replace(/\{(\w+)\}/g, (_, k) => o[k]); }

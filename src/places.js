// Where she is, what to think. s = metres. sv:true gets a "real street" button; key moments also pre-simplify the far scenery.
export const PLACES = [
  { s: 0, n: 'Nathan Road, Tsim Sha Tsui', z: '尖沙咀彌敦道', sv: 1, cap: 'Breathe. Everyone goes out too fast here. You won’t.', tip: 'Start calmer than you feel. The first 2 km should seem almost too easy.' },
  { s: 700, n: 'Jordan', z: '佐敦', tip: 'Drop your shoulders and unclench your hands. The signs can do the shouting.' },
  { s: 1450, n: 'Yau Ma Tei', z: '油麻地', sv: 1, tip: 'Run straight lines. Weaving through the crowd adds metres you didn’t sign up for.' },
  { s: 2140, n: 'Mong Kok, turning into Argyle Street', z: '旺角亞皆老街', sv: 1, key: 1, cap: 'Mong Kok. First corner, two kilometres already gone.', tip: 'Take the corner wide and smooth. No surge out of it.' },
  { s: 2590, n: 'Cherry Street', z: '櫻桃街', sv: 1, tip: 'The city opens up. Find your rhythm: light, quick steps.' },
  { s: 3235, n: 'Lin Cheung Road', z: '連翔道', sv: 1, tip: 'Long, wide and a little dull. Good. Settle in and let the kilometres come to you.' },
  { s: 3960, n: 'First drinks', z: '連翔道水站', tip: 'Take a few sips at the first table, even if you’re not thirsty.' },
  { s: 5130, n: 'Onto the highway', z: '上公路', sv: 1, tip: 'A gentle rise. Let the pace drift to {pace} a km and keep the effort the same.' },
  { s: 5990, n: 'Stonecutters Bridge comes into view', z: '昂船洲大橋', key: 1, cap: 'Look left: Stonecutters Bridge. You don’t have to climb it.', tip: 'Runners are coming back the other way. It’s exposed up here, so tuck in behind someone and let them take the wind.' },
  { s: 6405, n: 'The U-turn, Tsing Kwai Highway', z: '青葵公路折返點', sv: 1, key: 1, cap: 'The turn. From here, every step is towards the finish.', tip: 'Shorten your stride into the turn, then give yourself 200 m to settle again.' },
  { s: 7475, n: 'West Kowloon Highway', z: '西九龍公路', tip: 'If you planned a gel, about now is good. Wash it down at the next table.' },
  { s: 8775, n: 'Past Olympic and Yau Ma Tei', z: '奧運 · 油麻地', sv: 1, cap: 'The quiet part. Let it be quiet.', tip: 'Count breaths, not kilometres. In for three steps, out for three.' },
  { s: 10549, n: 'Halfway', z: '半程', key: 1, cap: 'Halfway. You’ve done this much. You can do it again.', tip: 'Check in: jaw loose, hands loose, feet quick. You should still be able to speak a sentence.' },
  { s: 11130, n: 'Western Harbour Crossing', z: '西區海底隧道', sv: 1, key: 1, cap: 'The Island is just across the water. You’re about to run under it.', tip: 'Drink before the tunnel. It’s warm and still down there.' },
  { s: 11760, n: 'Into the tunnel', z: '進入隧道', key: 1, cap: 'Your watch loses its satellites here. Trust your effort, the elapsed time and the km markers.', tip: 'Free speed on the way down. Current pace is wrong in here: go by effort, elapsed time and the km markers.' },
  { s: 12988, n: 'The lowest point, about 30 m below sea level', z: '海底最深處', key: 1, cap: 'The lowest point. Nothing after this is deeper.', tip: 'Ignore the pace on your watch. Effort, elapsed time and the km markers still tell the truth.' },
  { s: 13215, n: 'The climb out', z: '隧道上坡', cap: 'This is the hard one. It’s meant to be slower. Stay with it.', tip: 'The toughest stretch of the race. Short steps, strong arms. {pace} a km here is on plan.' },
  { s: 13706, n: 'Hong Kong Island', z: '香港島', sv: 1, key: 1, cap: 'And there it is.', tip: 'You’re out. Let your breathing come back before you think about pace.' },
  { s: 14330, n: 'Connaught Road West flyover', z: '干諾道西天橋', sv: 1, tip: 'Still rising a little. Hold the effort. The flat is coming.' },
  { s: 16090, n: 'Into Central', z: '中環', cap: 'Five kilometres to go. You know what five feels like.', tip: 'Five kilometres left. Pick a runner ahead and reel them in slowly.' },
  { s: 17060, n: 'Central Piers', z: '中環碼頭', sv: 1, key: 1, cap: 'The harbour is on your side now.', tip: 'Last chance for a gel or sports drink that will still help you.' },
  { s: 17920, n: 'Lung Wo Road', z: '龍和道', sv: 1, tip: 'This is where 2 hours is won. Not faster, just not slower. The road dips under a bridge soon: roll down, ease up.' },
  { s: 18940, n: 'Under the Convention Centre', z: '會議展覽中心', sv: 1, key: 1, cap: 'Two kilometres. {left} minutes. That’s all that’s left.', tip: 'Tall hips, quick feet. If it hurts, you’re doing it right.' },
  { s: 19775, n: 'Marsh Road flyover, Wan Chai', z: '灣仔馬師道天橋', sv: 1, key: 1, cap: 'One short bridge. The last climb there is.', tip: 'A quick rise of about 8 m, then straight back down. Short steps up, swing your arms, and let it roll on the other side.' },
  { s: 20136, n: 'Hennessy Road', z: '軒尼詩道', sv: 1, key: 1, cap: 'One kilometre. Listen to them.', tip: 'Start your build now. Pass one person, then the next.' },
  { s: 20632, n: 'Causeway Bay', z: '銅鑼灣', sv: 1, cap: 'Causeway Bay. Everyone here is shouting for you.', tip: 'Eyes up. Run tall for every person on this street.' },
  { s: 20850, n: 'Sugar Street', z: '糖街', sv: 1, key: 1, tip: 'The last corner. Everything you saved is for this.' },
  { s: 20975, n: 'Victoria Park', z: '維多利亞公園', key: 1, cap: 'Go, Yanni. Go!', tip: 'Don’t look at the clock. Look at the line, and run through it.' },
  { s: 21097.5, n: 'Finish, Victoria Park', z: '維多利亞公園終點', sv: 1, tip: 'Keep walking. Drink. Smile. Then find your person.' },
];
// the bonus run over the bridge. s = metres along the bridge road
export const BRIDGE = [
  { s: 0, n: 'Stonecutters Bridge, the climb', cap: 'Not in your race. Just for the view.' }, { s: 1960, n: 'The first tower', cap: '298 metres, straight up.' }, { s: 2540, n: 'The top, 87 m above the sea', cap: 'The top. Look left for the open sea, right for the city.' }, { s: 2980, n: 'The second tower' },
];
export function placeB(s) { let r = BRIDGE[0]; for (const p of BRIDGE) if (s >= p.s) r = p; return r; }
export function placeAt(s) { let r = PLACES[0]; for (const p of PLACES) if (s >= p.s - 1) r = p; return r; }

export function fill(t, o) { return t.replace(/\{(\w+)\}/g, (_, k) => o[k]); }

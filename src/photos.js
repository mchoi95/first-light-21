// Street photos inside the page, only when a Mapillary token has been saved on this phone.
export async function openPhotos(dlg, box, [la, lo], store, setup) {
  const tok = store.get('mly', ''); dlg.showModal(); box.textContent = '';
  const say = (t, btn) => { const p = document.createElement('p'); p.className = 'note'; p.textContent = t; box.append(p); if (btn) { const b = document.createElement('button'); b.className = 'go sm'; b.textContent = btn; b.onclick = setup; box.append(b); } };
  if (!tok) return say('Photos need a free Mapillary token. Add one once and they appear here, at every stop.', 'Add a token');
  say('Looking for photos near here…');
  try {
    const d = .0011, u = new URL('https://graph.mapillary.com/images'); u.search = new URLSearchParams({ access_token: tok, fields: 'id,thumb_1024_url,captured_at,creator,computed_geometry,geometry', bbox: [lo - d, la - d, lo + d, la + d].map((v) => v.toFixed(6)).join(','), limit: 24 });
    const r = await fetch(u); if (r.status === 401 || r.status === 400 || r.status === 403) { box.textContent = ''; return say('Mapillary didn’t accept that token. Check it was copied in full, starting with MLY.', 'Change token'); } if (!r.ok) throw new Error(r.status);
    const near = (await r.json()).data?.filter((i) => i.thumb_1024_url).map((i) => { const c = (i.computed_geometry || i.geometry)?.coordinates || [lo, la]; return { ...i, m: Math.hypot((c[0] - lo) * 103000, (c[1] - la) * 111000) }; }).sort((a, b) => a.m - b.m).slice(0, 6) || []; box.textContent = '';
    if (!near.length) return say('No Mapillary photos within about 100 m. Try another stop: the streets have more than the highway.');
    for (const i of near) { const f = document.createElement('figure'), im = new Image(); im.loading = 'lazy'; im.alt = 'Street photo near this point on the course'; im.src = i.thumb_1024_url; const s = document.createElement('small'); s.textContent = `${Math.round(i.m)} m away, ${new Date(i.captured_at).getFullYear()}. ${i.creator?.username ? 'By ' + i.creator.username + ', ' : ''}Mapillary, CC BY-SA`; f.append(im, s); box.append(f); }
  } catch { box.textContent = ''; say('Couldn’t reach Mapillary. Check your signal and try again.'); }
}

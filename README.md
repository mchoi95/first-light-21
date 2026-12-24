# First Light

An interactive 3D run through the Hong Kong half marathon course, seen through the runner's own eyes. Press play and run it, stop anywhere, look around, or switch to the view from the air.

- What is checked, estimated or imagined: [EASY_VS_HARD.md](EASY_VS_HARD.md)
- 3D city: 3D Visualisation Map © The Government of the Hong Kong Special Administrative Region, from the Lands Department via the [CSDI Portal](https://portal.csdi.gov.hk), trimmed, recoloured and relit. The Government owns the intellectual property in it; it is provided "as is".
- Road positions © OpenStreetMap contributors, via Overture Maps. Runners: Microsoft Rocketbox avatars, moved by Carnegie Mellon motion capture. Sounds and fonts: see [credits](public/credits.txt).

A personal project. Not connected with the race organisers.

`npm install`, then `npm run dev`. `npm test` checks that the splits add up, and `tools/watch-check.mjs` checks the watch against the pacing plan. `npm run build` makes the site in `dist`.

The packed city (`public/map`, about 300 MB) is kept only on the `gh-pages` branch, in its `map` folder. Copy it to `public/map` before building. `tools/ride.cjs` rides the whole course and reports problems; `tools/aerial/` holds the steps that turn the official map sheets into the packed city; `src/run/` is everything at street level.

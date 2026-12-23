#!/bin/bash
# usage: tools/fonts.sh <dir with full fonts>. Keeps only the letters we use.
python3 - <<'P'
import glob,re;t=''.join(open(f,encoding='utf8').read() for f in ['index.html',*glob.glob('src/aerial/*.js'),'src/places.js','src/photos.js'])
open('/tmp/glyphs.txt','w').write(''.join(sorted(set(c for c in t if ord(c)>31)|set(map(chr,range(32,127)))|set('’“”…–—−≈·'))))
P
pyftsubset "$1/WDXLLubrifontTC-Regular.ttf" --text-file=/tmp/glyphs.txt --flavor=woff2 --output-file=src/fonts/lub.woff2 --layout-features='*'
pyftsubset "$1/InstrumentSans-VF.ttf" --text-file=/tmp/glyphs.txt --flavor=woff2 --output-file=src/fonts/ins.woff2 --layout-features='*'

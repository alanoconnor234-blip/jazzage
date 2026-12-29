"""Build the read-only GitHub Pages index.html from the Jazz Age app source.

Usage: python3 -I build/build_index.py build/app.html <dump_dir> index.html
build/app.html is the published artifact's own content (from <title> onward,
without the claude.ai wrapper). The live-database loader is swapped for
static data, so the page has no add/edit buttons.
"""
import sys, os, re, subprocess

src, dump, out = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(src, encoding='utf-8').read()
head = ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" '
        'content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
        '<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">\n'
        '<link rel="icon" type="image/png" sizes="32x32" href="icons/favicon-32.png">\n'
        '<link rel="manifest" href="manifest.webmanifest">\n'
        '<meta name="theme-color" content="#050505">\n'
        '<meta name="apple-mobile-web-app-title" content="Jazz Age">\n'
        '<meta name="apple-mobile-web-app-capable" content="yes">\n'
        '<meta name="mobile-web-app-capable" content="yes">\n'
        '<meta name="apple-mobile-web-app-status-bar-style" content="black">\n'
        '<style>[hidden]{display:none!important}html{color-scheme:dark}body{margin:0}img{max-width:100%}</style>\n')
s = s.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', '')
i = s.index('<div class="wrap">')
s = s[:i] + '</head><body>\n' + s[i:]
a = s.index('(async function(){')
b = s.index('})();', a) + len('})();')
static = ('var DATA={"shows":[],"venues":[],"bands":[]};\n'
          'function wrap(a){return a.map(function(x){return{id:x.id,data:function(){return x}}})}\n'
          'applyBands(wrap(DATA.bands));applyVenues(wrap(DATA.venues));\n'
          'shows=DATA.shows.map(function(x){return Object.assign({},x)});\n'
          '$("addBtn").hidden=true;render();')
s = s[:a] + static + s[b:]
open(out, 'w', encoding='utf-8').write(head + s.rstrip() + '\n</body></html>\n')
here = os.path.dirname(os.path.abspath(__file__))
subprocess.check_call([sys.executable, '-I', os.path.join(here, 'update_index.py'), dump, out])

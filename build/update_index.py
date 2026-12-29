"""Refresh the data embedded in index.html from an ArtifactData dump.

Usage: python3 -I build/update_index.py <dump_dir> [index.html]
<dump_dir> holds shows/, venues/ and bands/ folders of <doc_id>.json files,
as written by ArtifactData "list" with out_dir. Past shows are dropped.
"""
import sys, os, re, json, glob, datetime

dump = sys.argv[1]
target = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), '..', 'index.html')
today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()

def load(col):
    out = []
    for f in sorted(glob.glob(os.path.join(dump, col, '*.json'))):
        d = json.load(open(f, encoding='utf-8'))
        d['id'] = os.path.basename(f)[:-5]
        out.append(d)
    if not out:
        sys.exit('No %s found in %s - refusing to write an empty page' % (col, dump))
    return out

data = {'shows': [s for s in load('shows') if s.get('date', '') >= today],
        'venues': load('venues'), 'bands': load('bands')}
data['shows'].sort(key=lambda s: (s.get('date', ''), s.get('time', '')))

src = open(target, encoding='utf-8').read()
pat = re.compile(r'var DATA=(.*?);(\s*function wrap)', re.S)
if not pat.search(src):
    sys.exit('Could not find "var DATA=...;" in ' + target)
blob = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')
new = pat.sub(lambda m: 'var DATA=' + blob + ';' + m.group(2), src, count=1)
open(target, 'w', encoding='utf-8').write(new)
print('%d shows, %d venues, %d bands written to %s' % (len(data['shows']), len(data['venues']), len(data['bands']), target))

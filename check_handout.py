"""Compare handout labels with data/gold.json and M4 predictions."""
import sys
from collections import Counter
from unittest.mock import patch
from main import X, G, RUNS, predict, default_profile, compare
from src import features, tree

CASES = [
 ('1a','HL2001_3a','i:ok j:ok'), ('1b','CP2026_2','i:ok j:ok'),
 ('2a','HL2001_3b','i:ok j:*'), ('2b','CP2026_4a','i:ok j:* k:ok'),
 ('3a','CP2026_5','i:ok j:* k:*'), ('3b','CP2026_6a','i:ok'),
 ('4a','HL2001_3d','i:* j:ok'), ('4b','CP2026_9a','i:* j:ok'),
 ('5','CP2026_14','i:* j:ok k:ok'),
 ('6a','HL2001_3c','i:ok'), ('6b','CP2026_8a','i:*'),
 ('7a','CP2026_12b','i:* j:* k:ok'), ('7b','CP2026_11b','i:ok j:* k:ok'),
 ('8a','CP2026_69a','i:* j:ok'), ('8b','CP2026_69b','i:ok j:ok'),
 ('9a','CP2026_15b','i:* j:ok k:*'), ('9b','CP2026_16b','i:% j:ok k:*'),
 ('10a','CP2026_59','i:ok j:ok'), ('10b','CP2026_67','i:* j:ok')]
EX = {ex['id']:ex for ex in X}

def check():
    if len(EX) != len(X) or set(EX) != set(G):
        raise ValueError('Duplicate or inconsistent example IDs')
    for e in X:
        s = e['tree']
        ix = [node.index for node in tree.nodes(tree.parse(s)) if node.index]
        if s.count('[') != s.count(']') or sorted(ix) != sorted(e['nominals']):
            raise ValueError('Tree / nominal mismatch: ' + e['id'])
    out = ['v10  | record          | ref | gold | M3                 | M4-main            | status']
    counts = Counter()
    for num, key, labels in CASES:
        marks = dict(x.split(':') for x in labels.split())
        if any(G[key].get(k) != v for k,v in marks.items()):
            raise ValueError('Handout differs from gold: '+key)
        ex = EX[key]
        before = predict(ex, 'M3')
        after = predict(ex, 'M4', default_profile(ex))
        for c,mark,st,res in compare(after,marks)[0]:
            old = before[c]['status']
            out.append(f'{num:4}| {key:16}| {c:4}| {mark:5}| {old:19}| {st:19}| {res}')
            counts[res] += 1
    out.append(f'{len(CASES)} example variants, {sum(counts.values())} labeled readings: {dict(counts)}')
    out.append('All scored readings by model: match / covered / total. Development data only.')
    for name, model, which, ov in RUNS:
        rows = {}
        for e in X:
            p = predict(e, model, default_profile(e, which) if model == 'M4' else None, ov)
            rows.setdefault(e['language'], []).extend(compare(p,G[e['id']])[0])
        def score(rs):
            return '%d/%d/%d' % (sum(r[-1]=='match' for r in rs),sum(r[-1]!='not covered' for r in rs),len(rs))
        out.append(f"{name:12} zh {score(rows['zh'])}   vi {score(rows['vi'])}   zh+vi {score(rows['zh']+rows['vi'])}   all {score(sum(rows.values(),[]))}")
    return out

def sensitivity():
    original = features.competitors
    def broader(ex,t,a,r,domain,kinds):
        return original(ex,t,a,r,domain,kinds | {'deictic'})
    changes = []
    for e in X:
        if e['language'] != 'vi': continue
        base = predict(e, 'M4', 'CP2026')
        with patch.object(features, 'competitors', broader):
            alt = predict(e, 'M4', 'CP2026')
        for c in G[e['id']]:
            if base[c]['status'] != alt[c]['status']:
                changes.append((e['id'], c, base[c]['status'], alt[c]['status']))
    return changes

if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    print('\n'.join(check()))
    print('Vietnamese only, add deictic competitors with all other code fixed:')
    for change in sensitivity(): print(*change)

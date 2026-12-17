"""How the 17 H/R/T/E categories behave in use, from the consensus coding table.
Run from the repository root: python3 review/analysis/category_use.py"""
import csv, itertools, math, re, collections

rows = list(csv.DictReader(open('review/resources-coding.csv')))
cats = [k for k in rows[0] if re.match(r'^[HRTE]_', k)]
assert len(cats) == 17 and len(rows) == 170
X = {c: [r[c] == 'captured' for r in rows] for c in cats}

print('== resources documenting each category')
for c in cats:
    print(f'{c:32s}{sum(X[c]):4d} {100 * sum(X[c]) / len(rows):5.1f}%')

def phi(a, b):
    n11 = sum(x and y for x, y in zip(a, b)); n10 = sum(x and not y for x, y in zip(a, b))
    n01 = sum((not x) and y for x, y in zip(a, b)); n00 = len(a) - n11 - n10 - n01
    d = math.sqrt((n11 + n10) * (n01 + n00) * (n11 + n01) * (n10 + n00))
    return (n11 * n00 - n10 * n01) / d if d else 0.0

pairs = list(itertools.combinations(cats, 2))
sep = min((sum(x != y for x, y in zip(X[a], X[b])), a, b) for a, b in pairs)
top = max((phi(X[a], X[b]), a, b) for a, b in pairs)
print('== overlap between categories')
print('pairs with identical codes:', sum(X[a] == X[b] for a, b in pairs))
print('fewest resources documenting one category of a pair and not the other:', sep)
print('largest phi between two categories: %.2f %s %s' % top)

# Groups of construction tasks, by keyword on the stated focal task.
# A resource that states several tasks may fall in more than one group.
GROUPS = collections.OrderedDict([
    ('masonry', r'brick|mason|block|mortar|tile|wall construction|plaster'),
    ('installation', r'install|drywall|panel|window|curtain|ceiling|drill|bolt|anchor|scaffold|reinforc|rebar|weld'),
    ('timber and assembly', r'timber|wood|assembl|truss|beam|joint|prefab|handover|pick-and-place|component'),
    ('fabrication and printing', r'fabricat|print|manufactur|design'),
    ('earthwork, transport, and maintenance', r'earth|excavat|level|maintenance|inspect|transport|deliver|carry|sorting|demolit'),
])
print('== categories used within each group of focal tasks')
stated = [i for i, r in enumerate(rows) if r['focal_task'] != 'not reported']
grouped = set()
for g, pat in GROUPS.items():
    idx = [i for i in stated if re.search(pat, rows[i]['focal_task'].lower())]
    grouped.update(idx)
    used = sum(any(X[c][i] for i in idx) for c in cats)
    print(f'{g:40s} resources={len(idx):3d} categories used={used}')
print('resources stating a focal task:', len(stated), ' assigned to a group:', len(grouped))

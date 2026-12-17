"""Terminological coverage of the search (Supplementary Section 5.2).

Part A. Reach of the query. Among the 885 unique records screened on title and
        abstract, how many use eight related collaboration and construction-activity
        terms in the title or abstract, and how many of them were assessed in full
        text and included. The counts are taken from the 0/1 term flags of the
        screening log, which were set from the title and abstract of each record
        (the abstracts are not redistributed).
Part B. Included corpus. Terms in the titles of the 172 included publications, and
        the headline indicators for resources whose publication titles do or do not
        carry a collaboration term of the query.

Run from the repository root: python3 review/analysis/search_terms.py
Inputs: review/screening-log.csv and review/resources-coding.csv
"""
import csv, re, collections

log = list(csv.DictReader(open('review/screening-log.csv', encoding='utf-8')))
coding = list(csv.DictReader(open('review/resources-coding.csv', encoding='utf-8-sig')))

norm = lambda s: re.sub(r'\s+', ' ', re.sub(r'[‐-―\-/]+', ' ', (s or '').lower()))
has = lambda p: (lambda t: bool(re.search(p, t)))
def query_term(t):   # HRC block of the search query
    return bool((re.search(r'human robot', t) and re.search(r'collaborat|cooperat', t))
                or re.search(r'cobot|collaborative robot', t))

# related collaboration and construction-activity terms: screening log column, label, title regex
COLLAB = [('worker_robot', 'worker-robot', r'worker robot'),
          ('robot_assisted', 'robot-assisted / robotic assistance', r'robot assisted|robotic assist|robot assist'),
          ('collaborative_assembly', 'collaborative assembly', r'collaborative assembl'),
          ('human_robot_teaming', 'human-robot teaming', r'human robot team|teaming'),
          ('human_machine', 'human-machine', r'human machine')]
ACTIVITY = [('prefabrication_modular_offsite', 'prefabrication / modular / off-site', None),
            ('construction_automation', 'construction automation', None),
            ('material_handling', 'material handling', None)]
HRI = ('human_robot_interaction', 'human-robot interaction (additional term)', r'human robot interaction|\bhri\b')

# ---------------- Part A
SCREENED = [r for r in log if not r['outcome'].startswith('excluded before screening')]
FT = [r for r in SCREENED if r['outcome'] in ('included', 'excluded at full-text assessment')]
INC = [r for r in SCREENED if r['outcome'] == 'included']
print('PART A. records screened', len(SCREENED), '| assessed in full text', len(FT), '| included', len(INC))
print(f'{"term in title or abstract":44s} screened  full-text  included')
flag = lambda cols: (lambda r: any(r['term_' + c] == '1' for c in cols))
def line(name, f):
    print(f'{name:44s} {sum(map(f, SCREENED)):8d} {sum(map(f, FT)):10d} {sum(map(f, INC)):9d}')
for c, name, _ in COLLAB + ACTIVITY: line(name, flag([c]))
C, A = [c for c, _, _ in COLLAB], [c for c, _, _ in ACTIVITY]
line('any related collaboration term', flag(C))
line('any related activity term', flag(A))
line('any of the eight related terms', flag(C + A))
line(HRI[1], flag([HRI[0]]))
line('any of the eight terms or human-robot interaction', flag(C + A + [HRI[0]]))

# ---------------- Part B
T = [norm(r['title']) for r in INC]
print('\nPART B. included publications', len(T))
print('title carries a query collaboration term :', sum(query_term(t) for t in T))
print('title carries no query collaboration term:', sum(not query_term(t) for t in T))
print('title without the word construction      :', sum('construction' not in t for t in T))
for _, name, p in COLLAB: print(f'  title: {name:38s}', sum(has(p)(t) for t in T))
print(f'  title: {"human-robot interaction":38s}', sum(has(HRI[2])(t) for t in T))
P_T = '|'.join(p for _, _, p in COLLAB) + '|' + HRI[2]
print('  title: any of these                        ', sum(has(P_T)(t) for t in T),
      '| of which no query term in title', sum(has(P_T)(t) and not query_term(t) for t in T))

bt = collections.defaultdict(list)             # resource -> titles of its publications
for r in INC:
    for res in r['reason_or_resource'].split(';'):
        bt[res.strip()].append(norm(r['title']))
assert set(bt) == {r['resource_id'] for r in coding}, 'resources in log and coding table differ'
FORMS = collections.OrderedDict([
    ('prefabrication / off-site / modular construction', r'prefab|off site|offsite|modular construction|module assembly|precast|panel manufactur'),
    ('material delivery / transport / handover', r'deliver|handover|hand over|transport|carrying (drywall|concrete)'),
])
for k, p in FORMS.items():
    print(f'form (focal task or title): {k:50s}',
          sum(has(p)(norm(r['focal_task']) + ' | ' + ' | '.join(bt[r['resource_id']])) for r in coding), 'resources')

H = [k for k in coding[0] if k.startswith('H_')]; R = [k for k in coding[0] if k.startswith('R_')]
ALL = [k for k in coding[0] if k[:2] in ('H_', 'R_', 'T_', 'E_')]
cap = lambda r, ks: any(r[k] == 'captured' for k in ks)
def stats(rs, name):
    n = len(rs); pc = lambda c: f'{sum(map(c, rs)):3d} ({100 * sum(map(c, rs)) / n:4.1f}%)'
    print(f'{name:24s} n={n:3d} | access not reported {pc(lambda r: r["access_status"] == "not reported")}'
          f' | human and robot both {pc(lambda r: cap(r, H) and cap(r, R))}'
          f' | no relation {pc(lambda r: r["cross_referent_relations"] == "notReported")}'
          f' | mean categories {sum(sum(r[k] == "captured" for k in ALL) for r in rs) / n:.2f}')
g = collections.defaultdict(list)
for r in coding:
    g['query term in title' if any(query_term(t) for t in bt[r['resource_id']]) else 'no query term in title'].append(r)
stats(coding, 'all resources')
for k in ('query term in title', 'no query term in title'): stats(g[k], k)

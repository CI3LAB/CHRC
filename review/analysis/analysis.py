"""Inter-coder agreement, diagnostic sensitivity, and stratified summary analyses.
Run from the repository root: python3 review/analysis/analysis.py"""
import csv, itertools, statistics, collections, sys, os
R='review/'
cons=list(csv.DictReader(open(R+'resources-coding.csv')))
coders=[list(csv.DictReader(open(R+'independent-coding-coder%d.csv'%i))) for i in range(1,5)]
cols=list(cons[0].keys())
CAT=[c for c in cols if c[:2] in('H_','R_','T_','E_')]
PROP=[c for c in cols if c.startswith('I_')]
ids=[r['resource_id'] for r in cons]
for c in coders: assert [r['resource_id'] for r in c]==ids
def fleiss(col):
    cats=sorted({c[i][col] for c in coders for i in range(len(ids))})
    n=4;N=len(ids);P=[];pj=collections.Counter()
    for i in range(N):
        cnt=collections.Counter(c[i][col] for c in coders)
        P.append((sum(v*v for v in cnt.values())-n)/(n*(n-1)))
        for k,v in cnt.items(): pj[k]+=v
    Pb=sum(P)/N; Pe=sum((v/(N*n))**2 for v in pj.values())
    return (Pb-Pe)/(1-Pe) if Pe<1 else float('nan'), Pb
print('== per-field Fleiss kappa, pairwise agreement, n rows with any disagreement, n rows where consensus != majority')
out=[]
for col in CAT+PROP:
    k,pb=fleiss(col)
    dis=sum(len({c[i][col] for c in coders})>1 for i in range(len(ids)))
    chg=0;tie=0
    for i in range(len(ids)):
        cnt=collections.Counter(c[i][col] for c in coders).most_common()
        if len(cnt)>1 and cnt[0][1]==cnt[1][1]: tie+=1
        elif cnt[0][0]!=cons[i][col]: chg+=1
    cap=sum(r[col] in('captured','reported') for r in cons)
    out.append((col,k,pb,dis,tie,chg,cap))
    print(f'{col:32s} k={k:.2f} agree={pb*100:5.1f}% anyDis={dis:3d} ties={tie:3d} consNEmaj={chg:3d} consensusPos={cap}')
with open('review/analysis/agreement_by_field.csv','w') as f:
    w=csv.writer(f);w.writerow(['field','fleiss_kappa','pairwise_agreement','resources_with_any_disagreement','two_two_splits','consensus_differs_from_majority','consensus_positive_count'])
    for o in out: w.writerow([o[0],round(o[1],3),round(o[2],3)]+list(o[3:]))
tot=len(ids)*len(CAT); 
print('category cells',tot,'any disagreement',sum(o[3] for o in out[:17]),'ties',sum(o[4] for o in out[:17]),'cons!=maj',sum(o[5] for o in out[:17]))
print('property cells',len(ids)*9,'any dis',sum(o[3] for o in out[17:]),'ties',sum(o[4] for o in out[17:]),'cons!=maj',sum(o[5] for o in out[17:]))
# majority-vote alternative for headline percentages
print('== headline category % : consensus vs majority (ties->notReported) vs any-coder vs all-coders')
for col in CAT:
    maj=sum(sum(c[i][col]=='captured' for c in coders)>=3 for i in range(len(ids)))
    anyc=sum(any(c[i][col]=='captured' for c in coders) for i in range(len(ids)))
    allc=sum(all(c[i][col]=='captured' for c in coders) for i in range(len(ids)))
    con=sum(r[col]=='captured' for r in cons)
    print(f'{col:32s} cons={con/1.7:5.1f} maj3={maj/1.7:5.1f} any={anyc/1.7:5.1f} all4={allc/1.7:5.1f}')
# relations
rel=lambda r: [x.strip() for x in r['cross_referent_relations'].split(';') if x.strip() and x.strip()!='notReported']
print('== relations: consensus freq', collections.Counter(x for r in cons for x in rel(r)).most_common())
print('relation present consensus', sum(bool(rel(r)) for r in cons))
if 'cross_referent_relations' in coders[0][0]:
    # kappa on presence
    for c in coders:
        for r in c: r['_rel']='y' if rel(r) else 'n'
    print('relation presence kappa', fleiss('_rel'))
    chg=sum(1 for i in range(len(ids)) if (sum(c[i]['_rel']=='y' for c in coders)>=3)!=bool(rel(cons[i])))
    print('relation presence majority3 != consensus', chg)
# groups
def grp(r,g): return any(r[c]=='captured' for c in CAT if c.startswith(g+'_'))
def ngr(r): return sum(grp(r,g) for g in 'HRTE')
sp=lambda r:r['I_spatialReference']=='reported'; tp=lambda r:r['I_temporalReference']=='reported'
print('== diagnostic sensitivity')
S=cons
def cnt(f): return sum(1 for r in S if f(r))
for name,f in [('>=3 groups',lambda r:ngr(r)>=3),('>=3 & rel',lambda r:ngr(r)>=3 and rel(r)),('>=3 & rel & (sp or tp)',lambda r:ngr(r)>=3 and rel(r) and (sp(r) or tp(r))),
 ('>=3 & rel & sp',lambda r:ngr(r)>=3 and rel(r) and sp(r)),('>=3 & rel & tp',lambda r:ngr(r)>=3 and rel(r) and tp(r)),('>=3 & rel & sp & tp',lambda r:ngr(r)>=3 and rel(r) and sp(r) and tp(r)),
 ('rel & sp & tp (no group cond)',lambda r:rel(r) and sp(r) and tp(r)),('H&R & rel & sp & tp',lambda r:grp(r,'H') and grp(r,'R') and rel(r) and sp(r) and tp(r)),
 ('H&R & tp',lambda r:grp(r,'H') and grp(r,'R') and tp(r)),('H&R & rel & tp',lambda r:grp(r,'H') and grp(r,'R') and rel(r) and tp(r)),('sp & tp',lambda r:sp(r) and tp(r)),('rel',lambda r:bool(rel(r))),('sp',sp),('tp',tp),
 ('>=2 & rel & sp & tp',lambda r:ngr(r)>=2 and rel(r) and sp(r) and tp(r)),('4 groups',lambda r:ngr(r)==4),('H&R',lambda r:grp(r,'H') and grp(r,'R')),('no H',lambda r:not grp(r,'H')),('no R',lambda r:not grp(r,'R')),('neither',lambda r:not grp(r,'H') and not grp(r,'R'))]:
    print(f'{name:34s}{cnt(f)}')
print('the three:', [(r['short_label'],r['focal_task']) for r in cons if ngr(r)>=3 and rel(r) and sp(r) and tp(r)])
# stratified: both sides (126)
both=[r for r in cons if grp(r,'H') and grp(r,'R')]
print('== stratified to H&R documented, n=',len(both))
print('access',collections.Counter(r['access_status'] for r in both))
print('basis',collections.Counter(r['record_basis'] for r in both))
for col in CAT: print(f'  {col:30s} all={sum(r[col]=="captured" for r in cons)/1.7:5.1f}  both={sum(r[col]=="captured" for r in both)/len(both)*100:5.1f}')
print('  rel',sum(bool(rel(r)) for r in both),'sp',sum(sp(r) for r in both),'tp',sum(tp(r) for r in both),'diag',sum(1 for r in both if ngr(r)>=3 and rel(r) and sp(r) and tp(r)))
# scale
ep=[r for r in cons if r['record_basis'] in('episode','mixed')]
print('== scale, episode-containing n=',len(ep))
nr=lambda r,c:r[c].strip().lower() in('not reported','notreported','')
for c in ['participants','robot_instances','robot_platforms','focal_tasks','environment_configurations','sessions_or_trials','duration']:
    print(' ',c,'reported',sum(not nr(r,c) for r in ep))
allfour=[r for r in ep if not any(nr(r,c) for c in ['participants','robot_instances','focal_tasks','environment_configurations'])]
print(' all four counts reported',len(allfour))
def num(x):
    try: return float(x)
    except: return None
j=[r for r in allfour if num(r['robot_instances'])==1 and num(r['focal_tasks'])==1 and num(r['environment_configurations'])==1]
print(' of those single robot/task/env',len(j))
rte=[r for r in ep if not any(nr(r,c) for c in ['robot_instances','focal_tasks','environment_configurations'])]
print(' R,T,E counts all reported',len(rte),'all ==1:',sum(1 for r in rte if num(r['robot_instances'])==1 and num(r['focal_tasks'])==1 and num(r['environment_configurations'])==1))
print(' any multi (robot>1 or task>1 or env>1) among ep',sum(1 for r in ep if any((num(r[c]) or 0)>1 for c in ['robot_instances','focal_tasks','environment_configurations'])))
print(' sessions values',[ (r['short_label'],r['sessions_or_trials']) for r in ep if not nr(r,'sessions_or_trials')])
print(' duration values',[ (r['short_label'],r['duration']) for r in ep if not nr(r,'duration')])
# ids / multi-resource pubs
print('== id suffixes',collections.Counter(r['resource_id'].split('-')[-1] for r in cons),'multi-pub',[(r['short_label']) for r in cons if ';' in r['linked_publications']])
print('== settings',collections.Counter(r['setting'] for r in cons))
print('== intent resources')
for r in cons:
    if r['H_intent']=='captured': print('  ',r['resource_id'],r['short_label'],'|',r['focal_task'],'|',r['record_basis'],'|enc',r['I_encodingMethod'],'|',r['cross_referent_relations'],'|',r['linked_publications'])
print('== worked examples')
for r in cons:
    if any(k in r['citation_key'].lower() or k in r['short_label'].lower() for k in ['rossini','pan2023','wang2021','wang2023']):
        print({k:v for k,v in r.items() if k in('short_label','setting','record_basis','origin','focal_task','participants','access_status','cross_referent_relations','linked_publications')}, [c for c in CAT if r[c]=='captured'],[c for c in PROP if r[c]=='reported'])

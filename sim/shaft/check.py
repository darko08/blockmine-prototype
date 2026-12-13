# Replays the shaft version with the scripted player and prints what comes back per 100 staked.
# Fixed-bell rows: trip measured, return computed exactly for a bell that is exponential with mean 600 s and full vaults (a patient player).
# Real-bell rows: the game's own random bell decides each run.
import timing,json,math,statistics as S,sys,os
jobs=[]
for f in range(1,11):
    for _ in range(4): jobs.append({'floor':f,'doors':1,'take':4})
for k in (1,2,3): jobs+= [{'floor':10,'doors':1,'take':k}]*2
for f in (1,2,3,5,7,9):
    for d in (2,3,4):
        if f==9 and d>3: continue
        jobs+= [{'floor':f,'doors':d}]*2
for f in (1,3,6,10): jobs+= [{'floor':f,'doors':1,'take':4,'bell':True}]*400
res=timing.run(jobs,maxreal=1500); json.dump(res,open(timing.HERE+'/check.json','w'))
fm=lambda s:'%d:%02d'%(s//60,s%60)
print('fixed bell: floor doors take  trip  sealed%  back/100 (min..max over door values)')
keys=[]
for r in res:
    if r.get('bell'): continue
    k=(r['floor'],r['doors'],r.get('take') or 4)
    if k not in keys: keys.append(k)
for k in keys:
    rr=[r for r in res if not r.get('bell') and (r['floor'],r['doors'],r.get('take') or 4)==k]
    if not all(r['kind']=='OUT' and not r.get('stuck') for r in rr): print(k,'bag full before the last door'); continue
    back=[100*r['val']*math.exp(-(r['tLad0']-3)/600)/(300*r['doors']) for r in rr]
    print('%2d %d %d  %s  %3.0f%%  %5.1f (%.1f..%.1f)'%(k[0],k[1],k[2],fm(rr[0]['tEnd']),100*(1-math.exp(-(rr[0]['tLad0']-3)/600)),S.mean(back),min(back),max(back)))
print('real bell: floor runs sealed% back/100 ± se   (formula says)')
for f in (1,3,6,10):
    rr=[r for r in res if r.get('bell') and r['floor']==f]; n=len(rr)
    got=[(r['net']+300)/3 for r in rr]; out=[r for r in rr if r['kind']=='OUT']
    form=S.mean(r['val'] for r in out)*math.exp(-(S.mean(r['tLad0'] for r in out)-3)/600)/3 if out else 0
    print('%2d %d  %3.0f%%  %5.1f ± %.1f   (%.1f)'%(f,n,100*(n-len(out))/n,S.mean(got),S.pstdev(got)/math.sqrt(n),form))

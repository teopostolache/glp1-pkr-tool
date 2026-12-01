"""
GLP-1 PKR, model behind app v14 (18 Nov 2026).
1. Fat partition from measured data: log10 Kpu_fat = a + b*logP - c*max(0, pKa_base - 7.4), fitted to 85 compounds with measured
   adipose:plasma partition (compilation of Pearce et al. 2017). Measured value used directly where one exists for the drug.
   Kp_fat = Kpu_fat * fu (human plasma).
2. Volumes. Reference adult 70 kg, 14.5 kg adipose: V_nonfat = Vss*70 - Kp_fat*14.5.  Before weight loss 105 kg, 54 kg adipose,
   non-fat tissue x0.92.  After: fat -33.9%, lean -10.9% (tirzepatide, DXA).
3. Kinetics. gut -> body without fat <-> fat (blood flow to fat 1.2 L/h per kg); clearance from the body without fat.
   Steady state with a dose every tau hours, closed form.  Average level = dose rate / clearance in every body.
"""
import json, math, sys, numpy as np
from scipy.stats import spearmanr
import os; R=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'fat_rule.json'))); A,B,C,SD=R['a'],R['b'],R['c'],R['sd']
QPK=65.0/54.0                 # L/h per kg adipose (2.0 mL/min per 100 g; Davies & Morris 1993 give 1.9 for the reference adult)
FAT_REF,FAT0,LEAN0=14.5,54.0,0.92; DFAT,DLEAN=0.339,0.109
# Fat-to-plasma ratio, in order of evidence: (1) human, from distribution volume in obese and lean adults; (2) measured in animals (unbound ratio x human free fraction); (3) rule from log P.
STUD=[ # drug, study, weight obese, weight lean (None = not in the abstract; 113 and 65 kg assumed, as in the companion studies), V obese, V lean (L), half-life obese, lean (h)
 ('Diazepam','Abernethy 1983',92,60,228,70,82,32),('Diazepam','Abernethy 1981',None,None,292,91,95,40),('Alprazolam','Abernethy 1984',None,None,114,73,22,11),
 ('Lorazepam','Abernethy 1983b',113,None,131,77,16.5,14.9),('Carbamazepine','Caraco 1995',111.4,63.2,98.4,60.7,59.4,31.0)]
def kp_human(Wo,Wc,Vo,Vc):
    Wo=Wo or 113.0; Wc=Wc or 65.0
    Ac=0.21*Wc; Ao=Ac+0.8*(Wo-Wc); Nc=Wc-Ac; No=Wo-Ao; r=No/Nc      # adipose: 21% of lean-adult weight, 80% of the excess weight
    return (Vo-Vc*r)/(Ao-Ac*r)
def human_table():
    out=[]
    for d,st,Wo,Wc,Vo,Vc,ho,hc in STUD: out.append(dict(drug=d,study=st,Wo=Wo,Wc=Wc,Vo=Vo,Vc=Vc,ho=ho,hc=hc,kp=kp_human(Wo,Wc,Vo,Vc)))
    k95=[x for x in out if x['study']=='Caraco 1995'][0]['kp']; v=(60.7-k95*0.21*63.2)/(63.2*0.79)
    out.append(dict(drug='Carbamazepine',study='Caraco 1992',Wo=None,Wc=None,Vo=106.2,Vc=77.7,ho=60.3,hc=30.8,kp=(106.2-77.7-v*6.0)/24.0))   # 30 kg lost: 24 kg adipose, 6 kg lean
    return out
_H=human_table(); HUMAN={}
for d in ('Diazepam','Alprazolam','Lorazepam','Carbamazepine'):
    ks=[x['kp'] for x in _H if x['drug']==d]; HUMAN[d]=(float('%.2g'%(sum(ks)/len(ks))),'obese and lean adults')
MEAS={'Chlorpromazine':(410.0,'rabbit'),'Haloperidol':(121.7,'rabbit'),'Valproate':(1.07,'rat, rabbit')}
ANIMAL_ALSO={'Diazepam':134.4,'Alprazolam':2.11}
# name: log P (experimental; EPA CompTox; Lombardo 2018), pKa (experimental; ChemAxon), basic centre?, free fraction, volume L/kg, IV clearance mL/min/kg, IV half-life h,
#       half-life of the measured moiety h, time to peak h, dose interval h, source, note
D=[
('Sertraline',(5.1,4.81,None),(9.5,9.56),1,.02,25,None,None,26,6,24,'label; review table','volume from DeVane 1998 (was 20); the label gives none'),
('Cariprazine',(3.22,4.6,None),(7.9,None),1,.04,13.1,None,None,336,4,24,'label; EU product information','apparent volume 916 L and binding 96-97% from the EU product information; log P 3.22 measured (EMA report), 4.6 computed; pKa not found'),
('Haloperidol',(4.30,4.29,4.3),(8.7,8.05),1,.08,17,7.8,35,24,4,12,'IV dataset; AGNP table','label gives no values; half-life 12-36 h in the AGNP table'),
('Chlorpromazine',(5.41,5.41,5.2),(9.3,9.2),1,.056,10,16,11,22,3,12,'IV dataset; AGNP table','volume was 20 before; label gives no values; half-life 15-30 h in the AGNP table'),
('Fluphenazine',(4.4,4.36,4.5),(7.9,7.81),1,.04,2.9,9.7,12.3,16,2,12,'IV dataset; AGNP table','volume was 10 before; label gives no values'),
('Aripiprazole',(4.5,5.52,5.2),(7.6,7.46),1,.01,4.9,.83,75,75,4,24,'IV dataset; label','dehydro-aripiprazole 94 h'),
('Brexpiprazole',(4.8,5.36,5.0),(7.8,8.4),1,.002,1.56,.34,54.4,91,4,24,'IV dataset; label','free fraction was 0.01 before'),
('Lurasidone',(5.6,None,None),(7.6,None),1,.01,12.3,None,None,18,2,24,'label','apparent volume 6173 L x 14% absorbed; log P and pKa not found in regulatory documents'),
('Fluoxetine',(4.05,4.05,None),(9.8,9.8),1,.055,25,None,None,240,7,24,'label; review table','half-life with norfluoxetine; volume from DeVane 1998 (was 30); the label gives none'),
('Paroxetine',(3.9,3.37,3.8),(9.9,9.77),1,.06,18,18,13,21,5,24,'IV dataset; label','volume was 8.7 before'),
('Amitriptyline',(5.0,4.92,4.6),(9.4,9.76),1,.07,8.7,6.1,17,19,4,24,'IV dataset; AGNP table','volume was 15 before; label gives no values; half-life 10-28 h in the AGNP table'),
('Nortriptyline',(4.5,4.51,4.1),(10.0,10.5),1,.12,22,10,30,30,8,24,'IV dataset; AGNP table','label gives no values'),
('Citalopram',(3.5,2.50,4.1),(9.6,9.78),1,.20,12,4.3,33,35,4,24,'IV dataset; label',''),
('Clozapine',(3.23,3.23,4.5),(7.6,7.35),1,.055,1.6,2.5,10,12,2.5,12,'IV dataset; label','volume was 5 before; published range 1.6-7.3; label binding 97%'),
('Olanzapine',(3.0,3.0,None),(7.4,7.24),0,.07,14.3,None,None,30,6,24,'label','1000 L'),
('Quetiapine',(2.8,2.77,None),(7.1,7.06),0,.17,10,None,None,6,1.5,12,'label','half-life was 12 h before (that is norquetiapine)'),
('Ziprasidone',(3.8,3.76,3.8),(6.7,7.09),0,.0012,1.0,5.1,3.1,7,7,12,'IV dataset; label','free fraction was 0.01 before; label apparent volume 1.5 L/kg'),
('Venlafaxine',(2.8,3.13,3.4),(9.5,8.91),1,.73,4.4,14,5,11,5.5,24,'IV dataset; label','half-life with O-desmethylvenlafaxine; label volume 7.5'),
('Escitalopram',(3.5,None,None),(9.6,9.78),1,.44,12,None,None,30,5,24,'label','volume is the label value for citalopram'),
('Carbamazepine',(2.45,2.45,None),(None,None),0,.24,.96,None,None,15,4.5,12,'label; human study','volume from the lean adults of Caraco 1995 (was 1.2); the label gives none'),
('Valproate',(2.75,2.75,2.6),(None,None),0,.10,.14,.16,12,12,4,12,'IV dataset; label',''),
('Diazepam',(2.82,2.9,2.8),(None,None),0,.023,1.0,.38,42,100,1.3,12,'IV dataset; label','label half-life with nordiazepam; parent up to 48 h'),
('Clonazepam',(2.41,2.41,2.7),(None,None),0,.15,2.9,.88,38,35,2,12,'IV dataset; label',''),
('Alprazolam',(2.12,2.12,2.0),(None,None),0,.29,.8,.74,12,11,1.5,8,'IV dataset; label','free fraction was 0.20 before (the label value)'),
('Lorazepam',(2.39,2.39,2.9),(None,None),0,.09,1.3,1.0,17,12,2,8,'IV dataset; label','label binding 85%'),
('Risperidone',(3.04,3.98,3.1),(8.3,8.76),1,.10,1.1,5.4,3.2,20,1,24,'IV dataset; label','label half-life with 9-hydroxyrisperidone'),
('Duloxetine',(4.7,3.77,4.0),(9.5,9.7),1,.04,11.7,8.57,12,12,6,24,'IV dataset; label','apparent volume 1640 L x about 50% absorbed'),
('Lamotrigine',(1.9,2.57,None),(5.7,5.87),0,.45,1.1,None,None,29,2,12,'label',''),
('Paliperidone',(1.8,1.75,1.5),(8.2,8.76),1,.26,3.0,1.18,24.6,23,24,24,'IV dataset; label','volume from IV clearance and half-life; the injection label gives an apparent volume of 391 L'),
]
def med(xs):
    v=[x for x in xs if x is not None]; return float(np.median(v)) if v else None
def css(V1,Cf,Q,CL,ka,tau,n=1440):
    k10,k12,k21=CL/V1,Q/V1,Q/Cf; s=k10+k12+k21; rt=math.sqrt(max(s*s-4*k10*k21,0)); al,be=(s+rt)/2,(s-rt)/2
    if abs(ka-al)<1e-6*al: ka*=1.0001
    if abs(ka-be)<1e-6*be: ka*=1.0001
    co=[((k21-al)/((ka-al)*(be-al)),al),((k21-be)/((ka-be)*(al-be)),be),((k21-ka)/((al-ka)*(be-ka)),ka)]
    t=np.linspace(0,tau,n+1); c=sum(a*np.exp(-l*t)/(1-math.exp(-l*tau)) for a,l in co)*ka/V1
    return float(c.max()), float(c[-1]), 1.0/(CL*tau), math.log(2)/be, float(t[c.argmax()])
def tmax1(V1,Cf,Q,CL,ka):
    k10,k12,k21=CL/V1,Q/V1,Q/Cf; s=k10+k12+k21; rt=math.sqrt(max(s*s-4*k10*k21,0)); al,be=(s+rt)/2,(s-rt)/2
    if abs(ka-al)<1e-6*al or abs(ka-be)<1e-6*be: ka*=1.0001
    t=np.linspace(0,72,7201); c=(k21-al)/((ka-al)*(be-al))*np.exp(-al*t)+(k21-be)/((ka-be)*(al-be))*np.exp(-be*t)+(k21-ka)/((al-ka)*(be-ka))*np.exp(-ka*t)
    return float(t[c.argmax()])
def fit_ka(V1,Cf,Q,CL,tm):
    lo,hi=0.01,30.0
    for _ in range(50):
        mid=math.sqrt(lo*hi)
        if tmax1(V1,Cf,Q,CL,mid)>tm: lo=mid
        else: hi=mid
    return math.sqrt(lo*hi)
def thalf(V1,Cf,Q,CL):
    k10,k12,k21=CL/V1,Q/V1,Q/Cf; s=k10+k12+k21; return math.log(2)/((s-math.sqrt(max(s*s-4*k10*k21,0)))/2)
def fit_cl(V1,Cf,Q,th):
    lo,hi=1e-4,1e5
    for _ in range(80):
        mid=math.sqrt(lo*hi)
        if thalf(V1,Cf,Q,mid)>th: lo=mid
        else: hi=mid
    return math.sqrt(lo*hi)
def one(name,lp,pk,basic,fu,vss,cliv,tiv,tlab,tm,tau,kshift=0.0,qmult=1.0,mode='label'):
    if name in HUMAN: kp=HUMAN[name][0]*10**(kshift*0.176/0.62); kpu=kp/fu
    elif name in MEAS: kpu=MEAS[name][0]*10**(kshift*0.3/0.62); kp=kpu*fu
    else: kpu=10**(A+B*lp-C*max(0.0,(pk or 0)-7.4)*(1 if basic else 0)+kshift); kp=kpu*fu
    vtot=vss*70.0; flag=''; vnf=vtot-kp*FAT_REF
    if vnf<0.15*vtot: vnf=0.15*vtot; flag='floor'
    q=QPK*qmult
    ref=(vnf,kp*FAT_REF,q*FAT_REF); b0=(vnf*LEAN0,kp*FAT0,q*FAT0); b1=(vnf*LEAN0*(1-DLEAN),kp*FAT0*(1-DFAT),q*FAT0*(1-DFAT))
    if mode=='label': CL=fit_cl(*ref,tlab)
    else: CL=cliv*70*0.06
    ka=fit_ka(*b0,CL,tm)
    p0,t0,a0,h0,tp0=css(*b0,CL,ka,tau); p1,t1,a1,h1,tp1=css(*b1,CL,ka,tau)
    f_ref=kp*FAT_REF/(kp*FAT_REF+vnf); f0=b0[1]/(b0[0]+b0[1]); dV=1-(b1[0]+b1[1])/(b0[0]+b0[1])
    kday=math.log(2)/(h0/24.0); trans=(1/(1-dV/(kday*504))-1)*100
    return dict(n=name,logP=lp,pKa=pk,fu=fu,Vss=vss,Kpu=kpu,Kp=kp,f_ref=f_ref,f0=f0,dV=dV*100,CL=CL,ka=ka,tau=tau,tm=tm,th_ref=thalf(*ref,CL),h0=h0,h1=h1,dh=(h1/h0-1)*100,
                peak=(p1/p0-1)*100,trough=(t1/t0-1)*100,avg=(a1/a0-1)*100,swing0=p0/t0,swing1=p1/t1,orig=(1/(1-f0*DFAT)-1)*100,trans=trans,flag=flag,fatT=kp/q,vnf=vnf)
def table(pick='median',mode='label',kshift=0.0,qmult=1.0,only=None):
    out=[]
    for (n,lps,pks,basic,fu,vss,cliv,tiv,tlab,tm,tau,src,note) in D:
        if mode=='iv' and (cliv is None): continue
        lp={'median':med(lps),'used':lps[0],'epa':lps[1] if lps[1] is not None else lps[0],'moka':lps[2] if lps[2] is not None else med(lps)}[pick]
        pk=med(pks)
        r=one(n,lp,pk,basic,fu,vss,cliv,tiv,tlab,tm,tau,kshift,qmult,mode); r.update(src=src,note=note,tiv=tiv,tlab=tlab,cliv=cliv,lps=lps,pks=pks,basic=basic,meas=(HUMAN[n][1] if n in HUMAN else MEAS.get(n,(None,''))[1]),tier=('human' if n in HUMAN else ('animal' if n in MEAS else 'rule'))); out.append(r)
    return out
def lithium():
    kp=0.152; vtot=0.8*70; vnf=vtot-kp*FAT_REF; q=QPK
    ref=(vnf,kp*FAT_REF,q*FAT_REF); b0=(vnf*LEAN0,kp*FAT0,q*FAT0); b1=(vnf*LEAN0*(1-DLEAN),kp*FAT0*(1-DFAT),q*FAT0*(1-DFAT))
    CL=fit_cl(*ref,24); ka=fit_ka(*b0,CL,2); p0,t0,a0,h0,_=css(*b0,CL,ka,12); p1,t1,a1,h1,_=css(*b1,CL,ka,12)
    f0=b0[1]/(b0[0]+b0[1]); dV=1-(b1[0]+b1[1])/(b0[0]+b0[1])
    return dict(n='Lithium',logP=None,pKa=None,fu=1.0,Vss=0.8,Kpu=kp,Kp=kp,f_ref=kp*FAT_REF/vtot,f0=f0,dV=dV*100,CL=CL,ka=ka,tau=12,tm=2,th_ref=24.0,h0=h0,h1=h1,dh=(h1/h0-1)*100,peak=(p1/p0-1)*100,
                trough=(t1/t0-1)*100,avg=(a1/a0-1)*100,swing0=p0/t0,swing1=p1/t1,orig=(1/(1-f0*DFAT)-1)*100,trans=(1/(1-dV/(math.log(2)/(h0/24)*504))-1)*100,flag='',fatT=kp/q,vnf=vnf,
                src='label',note='distributes in body water; fat is 15% water',tier='water',tiv=None,tlab=24,cliv=None,lps=(None,None,None),pks=(None,None),basic=0,meas='')
if __name__=='__main__':
    T=table(); L=lithium()
    print('rule: log10 Kpu_fat = %.2f + %.3f*logP - %.3f*max(0,pKa-7.4); SD %.2f; n=%d'%(A,B,C,SD,R['n']))
    print('%-15s %5s %5s %6s %5s | %7s %6s | fat share: lean %4s obese %4s | t1/2 ref %5s obese %5s after %5s (%5s) | peak %5s trough %6s | orig %5s trans %5s | fatT h'%('drug','logP','pKa','fu','Vss','Kpu','Kp','','','','','','d%','%','%','%','%'))
    for r in T+[L]:
        print('%-15s %5s %5s %6.4f %5.2f | %7.1f %6.2f | %14.0f%% %9.0f%% | %12.0f %11.0f %11.0f (%5.1f) | %10.1f %13.1f | %10.1f %10.2f | %5.1f %s'%(r['n'],'' if r['logP'] is None else '%.2f'%r['logP'],'' if not r['pKa'] else '%.1f'%r['pKa'],r['fu'],r['Vss'],r['Kpu'],r['Kp'],100*r['f_ref'],100*r['f0'],r['th_ref'],r['h0'],r['h1'],r['dh'],r['peak'],r['trough'],r['orig'],r['trans'],r['fatT'],r['flag']))
    X=[r for r in T]
    lp=[r['logP'] for r in X]
    def sp(k): return spearmanr(lp,[r[k] for r in X])
    print('n=29 organic drugs. Spearman with log P: Kpu_fat %.2f | Kp_fat %.2f | fat share obese %.2f (p=%.3f) | half-life change %.2f (p=%.3f) | peak change %.2f (p=%.3f) | trough change %.2f (p=%.3f) | original-hypothesis prediction %.2f'%(sp('Kpu')[0],sp('Kp')[0],*sp('f0'),*sp('dh'),*sp('peak'),*sp('trough'),sp('orig')[0]))
    al=T+[L]
    for k,lab in (('f0','fat share before, %'),('dh','half-life change %'),('peak','peak %'),('trough','trough %'),('orig','original hypothesis %'),('trans','transient %'),('avg','average %')):
        v=np.array([r[k]*(100 if k=='f0' else 1) for r in al]); print('  %-24s median %6.2f  min %6.2f  max %6.2f'%(lab,np.median(v),v.min(),v.max()))
    json.dump(dict(rule=R,rows=al),open('model_v14_out.json','w'),default=float,indent=0)

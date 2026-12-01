# Reference curves from the Python model: level over one dosing interval, % of the average level, before and after
# (105-kg adult with 54 kg adipose; fat -33.9%, lean -10.9%), at nine times, for all 30 drugs.
import json, importlib.util, numpy as np
s=importlib.util.spec_from_file_location('m','../reference/model_v14.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
E=json.load(open('v14_expected.json')); QPK=65/54; ADIP=54; dF=0.339; dL=0.109; LEAN_SCALE=0.92
def curve(V1,Cf,Q,CL,ka,tau,n=1440):
    k10,k12,k21=CL/V1,Q/V1,Q/Cf; ssum=k10+k12+k21; rt=np.sqrt(max(ssum*ssum-4*k10*k21,0)); al,be=(ssum+rt)/2,(ssum-rt)/2
    t=np.linspace(0,tau,n+1); c=np.zeros(n+1)
    for co,lam in [((k21-al)/((ka-al)*(be-al)),al),((k21-be)/((ka-be)*(al-be)),be),((k21-ka)/((al-ka)*(be-ka)),ka)]:
        c+=co*np.exp(-lam*t)/(1-np.exp(-lam*tau))
    return c*ka/V1*CL*tau*100
out={}
for n,e in E.items():
    vnf,vf=e["vnf"]*LEAN_SCALE,e["Kp"]*ADIP
    a=curve(vnf,vf,QPK*ADIP,e['CL'],e['ka'],e['tau']); b=curve(vnf*(1-dL),vf*(1-dF),QPK*ADIP*(1-dF),e['CL'],e['ka'],e['tau'])
    idx=[int(round(1440*k/8)) for k in range(9)]
    out[n]={'tau':e['tau'],'before':[float(a[i]) for i in idx],'after':[float(b[i]) for i in idx],'mean_before':float(np.trapezoid(a)/1440),'mean_after':float(np.trapezoid(b)/1440),
            'peak':float((b.max()/a.max()-1)*100),'trough':float((b[-1]/a[-1]-1)*100)}
    assert abs(out[n]['peak']-e['peak'])<0.02 and abs(out[n]['trough']-e['trough'])<0.02,(n,out[n]['peak'],e['peak'])
json.dump(out,open('v141_curves_expected.json','w'),indent=1); print(len(out),'drugs; dF',round(dF*100,2),'dL',round(dL*100,2))
print({k:(round(v['mean_before'],2),round(v['mean_after'],2)) for k,v in list(out.items())[:4]})

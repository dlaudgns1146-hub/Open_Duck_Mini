import json,struct,numpy as np,os
D=json.load(open('fusion_placement.json'))
os.makedirs('fusion_meshes',exist_ok=True)
dt=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')])
def load(f):
    b=open(D['dir']+'/'+f,'rb').read(); n=struct.unpack('<I',b[80:84])[0]
    return np.frombuffer(b[84:84+50*n],dtype=dt)['v'].reshape(-1,3).astype(np.float64)
def save(path,P):
    P=P.reshape(-1,3,3); n=len(P)
    nr=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); l=np.linalg.norm(nr,axis=1,keepdims=True); nr=nr/np.where(l==0,1,l)
    a=np.zeros(n,dtype=dt); a['n']=nr; a['v']=P.reshape(n,9)
    with open(path,'wb') as fh: fh.write(b'\0'*80+struct.pack('<I',n)+a.tobytes())
SERVO={'wj-wk00-0122topcabinetcase_95.stl','wj-wk00-0123middlecase_56.stl','wj-wk00-0124bottomcase_45.stl','drive_palonier.stl','passive_palonier.stl'}
out=[]
for L in D['links']:
    A=np.array(L['m']).reshape(4,4); servo=[]; cnt={}
    for v in L['vis']:
        M=A@np.array(v['m']).reshape(4,4); p=load(v['mesh'])*100
        w=(M[:3,:3]@p.T).T+M[:3,3]+np.array([0,0,19.6229])
        if v['mesh'] in SERVO: servo.append((v['mesh'],w,M[:3,3])); continue
        base=v['mesh'][:-4]; cnt[base]=cnt.get(base,0)+1
        nm=base if cnt[base]==1 else f"{base}_{cnt[base]}"
        fn=f"{L['name']}__{nm}.stl"; save('fusion_meshes/'+fn,w); out.append({'link':L['name'],'name':nm,'file':fn,'rgba':v['rgba']})
    # group servo parts: cluster by nearest case
    cases=[s for s in servo if 'case' in s[0] and 'middle' in s[0]]
    groups=[[] for _ in cases]
    for s in servo:
        c=s[1].mean(0); i=int(np.argmin([np.linalg.norm(c-k[1].mean(0)) for k in cases])); groups[i].append(s[1])
    for i,g in enumerate(groups):
        nm=f"STS3215_{i+1}" if len(groups)>1 else "STS3215"
        fn=f"{L['name']}__{nm}.stl"; save('fusion_meshes/'+fn,np.vstack(g)); out.append({'link':L['name'],'name':nm,'file':fn,'rgba':[0.15,0.15,0.15,1]})
json.dump({'dir':os.path.abspath('fusion_meshes').replace(os.sep,'/'),'items':out},open('fusion_baked.json','w'))
print(len(out),'meshes; servos',sum('STS' in o['name'] for o in out))

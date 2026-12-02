import xml.etree.ElementTree as ET, numpy as np, json, os
r=ET.parse('robot.urdf').getroot()
def T(o):
    xyz=[float(v) for v in o.get('xyz','0 0 0').split()] if o is not None else [0,0,0]
    rpy=[float(v) for v in o.get('rpy','0 0 0').split()] if o is not None else [0,0,0]
    r_,p,y=rpy
    Rx=np.array([[1,0,0],[0,np.cos(r_),-np.sin(r_)],[0,np.sin(r_),np.cos(r_)]])
    Ry=np.array([[np.cos(p),0,np.sin(p)],[0,1,0],[-np.sin(p),0,np.cos(p)]])
    Rz=np.array([[np.cos(y),-np.sin(y),0],[np.sin(y),np.cos(y),0],[0,0,1]])
    M=np.eye(4); M[:3,:3]=Rz@Ry@Rx; M[:3,3]=xyz; return M
links={l.get('name'):l for l in r.findall('link')}
parent={}
for j in r.findall('joint'):
    parent[j.find('child').get('link')]=(j.find('parent').get('link'),T(j.find('origin')),j.get('name'),j.get('type'))
def W(l):
    if l not in parent: return np.eye(4)
    p,M,_,_=parent[l]; return W(p)@M
out=[]
for name,l in links.items():
    Wl=W(name)
    for v in l.findall('visual'):
        f=v.find('geometry/mesh').get('filename').replace('package:///','')
        M=Wl@T(v.find('origin'))
        M[:3,3]*=100
        c=v.find('material/color'); rgba=[float(x) for x in c.get('rgba').split()] if c is not None else [0.8,0.8,0.8,1]
        out.append({'link':name,'mesh':f,'m':M.flatten().tolist(),'rgba':rgba})
zs=[o['m'][11] for o in out]
print(len(out),'visuals; z range cm',min(zs),max(zs))
json.dump({'dir':os.path.abspath('.').replace(os.sep,'/'),'items':out},open('../../../fusion_placement.json','w'))
print([ (k,v[2]) for k,v in parent.items() if v[3]=='revolute'])

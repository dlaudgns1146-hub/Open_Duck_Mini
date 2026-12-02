import sys
exec(open(sys.argv[1]).read().split('out=[]')[0])
import json
out={'dir':os.path.abspath('.').replace(os.sep,'/'),'links':[]}
for name,l in links.items():
    Wl=W(name); A=Wl.copy(); A[:3,3]*=100
    vis=[]
    for v in l.findall('visual'):
        f=v.find('geometry/mesh').get('filename').replace('package:///','')
        Lm=T(v.find('origin')); Lm[:3,3]*=100
        c=v.find('material/color'); rgba=[float(x) for x in c.get('rgba').split()] if c is not None else [0.8,0.8,0.8,1]
        vis.append({'mesh':f,'m':Lm.flatten().tolist(),'rgba':rgba})
    j=parent.get(name)
    out['links'].append({'name':name,'m':A.flatten().tolist(),'joint':j[2] if j else None,'jtype':j[3] if j else None,'parent':j[0] if j else None,'vis':vis})
json.dump(out,open('../../../fusion_placement.json','w'))
print(len(out['links']), sum(len(l['vis']) for l in out['links']))

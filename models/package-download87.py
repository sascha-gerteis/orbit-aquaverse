from pathlib import Path
import hashlib,json
P=Path(__file__).resolve().parent.parent;D=P/'downloads/parts';D.mkdir(parents=True,exist_ok=True)
p=P/'models/ORBIT_Aquaverse_Park_8.7.blend';b=p.read_bytes();chunk=7*1024*1024;parts=[]
for i in range(0,len(b),chunk):
 data=b[i:i+chunk];name='blender87-%02d.part'%(i//chunk);(D/name).write_bytes(data);parts.append(dict(url='downloads/parts/'+name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
m=dict(version='8.7',files=dict(blender=dict(name=p.name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),parts=parts)))
(P/'downloads/manifest.json').write_text(json.dumps(m,indent=2));assert b''.join((P/x['url']).read_bytes() for x in parts)==b
p=P/'park.html';s=p.read_text().replace('href="models/ORBIT_Aquaverse_Park_8.7.blend" download','href="download.html?file=blender&v=8.7"');p.write_text(s)
print('native bytes',len(b),'parts',len(parts),'reassembly verified')

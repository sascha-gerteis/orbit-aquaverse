"""Retain Blender colour multipliers that the glTF exporter cannot encode from node graphs."""
from pathlib import Path
import struct,json,sys
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('ORBIT_Aquaverse_Park_8.5.glb')
b=p.read_bytes();n,typ=struct.unpack_from('<II',b,12);j=json.loads(b[20:20+n]);tail=b[20+n:]
for m in j['materials']:
 if m['name']=='lawn':m['pbrMetallicRoughness']['baseColorFactor']=[.28,.72,.23,1]
 if m['name'] in ['wood','bamboo','thatch']:m['pbrMetallicRoughness']['baseColorFactor']=[.62,.39,.18,1]
s=json.dumps(j,separators=(',',':')).encode();s+=b' '*((-len(s))%4)
p.write_bytes(struct.pack('<III',0x46546c67,2,20+len(s)+len(tail))+struct.pack('<II',len(s),typ)+s+tail)
print('Applied portable material factors:',p.name)

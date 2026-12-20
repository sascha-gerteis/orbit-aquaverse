import bpy,math,json,subprocess,sys
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'renders86';OUT.mkdir(exist_ok=True);BASE=ROOT.parent.parent;TMP=ROOT/'render-temp';TMP.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'ORBIT_Aquaverse_Park_8.6.blend'));s=bpy.context.scene;c=s.camera
meta=json.loads((ROOT/'park86-meta.json').read_text());views=meta['views'];oidn=Path(__import__('os').environ.get('OIDN_DENOISE','oidnDenoise'))
def cam(pos,target,lens):c.location=pos;c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='PERSP';c.data.lens=lens

def render(name,w=1600,h=1050,samples=24):
 s.render.resolution_x=w;s.render.resolution_y=h;s.cycles.samples=samples;s.render.filepath=str(TMP/(name+'.jpg'));bpy.ops.render.render(write_still=True)
 subprocess.run(['magick',str(TMP/(name+'.jpg')),'-strip','-endian','LSB',str(TMP/'in.pfm')],check=True)
 with (TMP/'oidn.log').open('w') as log:subprocess.run([str(oidn),'--ldr',str(TMP/'in.pfm'),'--srgb','-o',str(TMP/'out.pfm'),'--threads','4'],stdout=log,stderr=log,check=True)
 subprocess.run(['magick',str(TMP/'out.pfm'),'-strip','-quality','91',str(OUT/(name+'.jpg'))],check=True);print('READY',name,flush=True)
quick='--quick' in sys.argv
order=['whole','overhead','kart','entrance'] if '--kart-patch' in sys.argv else ['whole','overhead'] if quick else ['whole','overhead','slides','jumanji','hotel','wave','entrance','kart','golf']
for name in order:
 v=next(x for x in views if x['id']==name);p=v['position'];t=v['target'];cam((p[0],-p[2],p[1]),(t[0],-t[2],t[1]),v['lens']);render(name,1200 if quick else 1600,790 if quick else 1050,12 if quick else 24)
if quick:print('QA_READY',flush=True);sys.exit(0)
cam((500,-138,295),(-28,10,0),32);render('hero',1800,740,24)
frames=[];base=math.atan2(-145,425)
for i in range(12):
 a=base+i*math.tau/12;cam((-25+500*math.cos(a),10+500*math.sin(a),300),(-25,10,0),43);render('orbit-%02d'%i,1200,790,12);frames.append('models/renders86/orbit-%02d.jpg'%i)
(OUT/'orbit-manifest.json').write_text(json.dumps(dict(frames=frames,description='Twelve camera renders from the aerial-traced Blender model. Standard render denoising only.')))
print('ALL_RENDERS_READY',flush=True)

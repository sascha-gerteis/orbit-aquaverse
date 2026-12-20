import bpy,sys,json,math,time,subprocess,os
from pathlib import Path
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'renders87';OUT.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'ORBIT_Aquaverse_Park_8.7.blend'));s=bpy.context.scene;c=s.camera
s.cycles.use_denoising=False;s.cycles.samples=16;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.05;s.render.image_settings.quality=92
meta=json.loads((ROOT/'park87-meta.json').read_text())
# Camera faces the actual gateway and screen fronts.
for v in meta['views']:
 if v['id']=='entrance':v.update(position=[160,17,35],target=[107,4.5,-6.5],lens=48)
 if v['id']=='jumanji':v.update(position=[-35,115,70],target=[-15,3,95],lens=48)
 if v['id']=='hotel':v.update(position=[120,45,40],target=[65,4,-63],lens=48)
 if v['id']=='surf':v.update(position=[70,75,58],target=[31,2,0],lens=55)
 if v['id']=='wave':v.update(position=[80,55,-15],target=[-2,1,-78],lens=43)
(ROOT/'park87-meta.json').write_text(json.dumps(meta,separators=(',',':')))
def cam(p,t,l):
 c.location=p;c.rotation_euler=(Vector(t)-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='PERSP';c.data.lens=l

def render(name,w,h,n):
 s.render.resolution_x=w;s.render.resolution_y=h;s.cycles.samples=n;tmp=ROOT/'render-temp87';tmp.mkdir(exist_ok=True);s.render.filepath=str(tmp/(name+'.jpg'));bpy.ops.render.render(write_still=True)
 subprocess.run(['magick',str(tmp/(name+'.jpg')),'-strip','-endian','LSB',str(tmp/'in.pfm')],check=True)
 oidn=os.environ.get('OIDN_DENOISE','oidnDenoise')
 subprocess.run([oidn,'--ldr',str(tmp/'in.pfm'),'--srgb','-o',str(tmp/'out.pfm'),'--threads','4'],check=True,stdout=subprocess.DEVNULL)
 subprocess.run(['magick',str(tmp/'out.pfm'),'-strip','-quality','92',str(OUT/(name+'.jpg'))],check=True);print('READY',name,flush=True)
quick='--qa' in sys.argv
names=(['surf'] if '--surf' in sys.argv else ['jumanji','entrance','surf']) if quick else [v['id'] for v in meta['views']]
for name in names:
 v=next(v for v in meta['views'] if v['id']==name);p=v['position'];t=v['target'];cam((p[0],-p[2],p[1]),(t[0],-t[2],t[1]),v['lens']);render(('qa-' if quick else '')+name,900 if quick else 1600,590 if quick else 1050,8 if quick else 16)
if '--surf' in sys.argv:print('QA_READY',flush=True);sys.exit(0)
# A reference-angle orthographic render used only for the explicit photograph comparison page.
D=Vector((.414,-.530,1)).normalized();R=Vector((.00971,.0872,0));R=(R-D*R.dot(D)).normalized();U=D.cross(R).normalized();target=Vector((12.85,-59.2,0));c.location=target+D*250;c.rotation_euler=Matrix(((R.x,U.x,D.x),(R.y,U.y,D.y),(R.z,U.z,D.z))).to_euler();c.data.type='ORTHO';c.data.ortho_scale=164;render(('qa-' if quick else '')+'reference-slide-layout',1200 if quick else 1820,675 if quick else 1024,12 if quick else 24)
if quick:print('QA_READY',flush=True);sys.exit(0)
cam((500,-138,295),(-28,10,0),32);render('hero',1800,740,16)
frames=[];base=math.atan2(-145,425)
for i in range(12):
 a=base+i*math.tau/12;cam((-25+500*math.cos(a),10+500*math.sin(a),300),(-25,10,0),43);render('orbit-%02d'%i,1200,790,12);frames.append('models/renders87/orbit-%02d.jpg'%i)
(OUT/'orbit-manifest.json').write_text(json.dumps(dict(frames=frames,description='Twelve rendered views of the same detailed model. No generated imagery.')))
print('ALL_RENDERS_READY',flush=True)

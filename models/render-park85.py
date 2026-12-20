import bpy,math,json,random,subprocess,os,time
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent;BASE=R.parent;OUT=R/'renders';OUT.mkdir(exist_ok=True);TMP=R/'render-temp';TMP.mkdir(exist_ok=True);bpy.ops.wm.open_mainfile(filepath=str(R/'ORBIT_Aquaverse_Park_8.5.blend'));s=bpy.context.scene;c=s.camera
for n in s.world.node_tree.nodes:
 if n.type=='BACKGROUND':n.inputs['Strength'].default_value=.06
s.view_settings.exposure=.1;s.cycles.samples=24;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.08;s.cycles.max_bounces=4;s.cycles.transmission_bounces=2;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
views=[('whole',(300,-420,315),(0,10,1),43),('slides',(-170,-215,110),(-72,-4,11),52),('jumanji',(-148,5,62),(-94,65,8),45),('hotel',(150,-133,56),(86,-28,5),50),('wave',(159,-23,42),(77,57,3),43),('entrance',(134,-161,28),(104,-102,8),50),('overhead',(0,-10,450),(0,10,0),42)]
meta=json.loads((R/'park85-meta.json').read_text());meta['views']=[dict(id=n,position=[p[0],p[2],-p[1]],target=[t[0],t[2],-t[1]],lens=lens,image='models/renders/'+n+'.jpg') for n,p,t,lens in views];meta['sceneObjects']=len(s.objects);(R/'park85-meta.json').write_text(json.dumps(meta,separators=(',',':')))
def cam(pos,target,lens):c.location=pos;c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=lens
cam(views[0][1],views[0][2],views[0][3]);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'ORBIT_Aquaverse_Park_8.5.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(R/'ORBIT_Aquaverse_Park_8.5_uncompressed.glb'),export_format='GLB',export_cameras=False,export_lights=False,export_extras=True,export_apply=True,export_texcoords=True,export_normals=True,export_tangents=True,export_materials='EXPORT',export_image_format='JPEG',export_jpeg_quality=86)
print('MASTER_READY',flush=True)
oidn=Path(os.environ.get('OIDN_DENOISE','oidnDenoise'))
def render(name,w=1600,h=1050,samples=24):
 s.render.resolution_x=w;s.render.resolution_y=h;s.cycles.samples=samples;s.render.filepath=str(TMP/(name+'.jpg'));bpy.ops.render.render(write_still=True)
 subprocess.run(['magick',str(TMP/(name+'.jpg')),'-strip','-endian','LSB',str(TMP/'in.pfm')],check=True)
 with open(TMP/'oidn.log','w') as log:subprocess.run([str(oidn),'--ldr',str(TMP/'in.pfm'),'--srgb','-o',str(TMP/'out.pfm'),'--threads','4'],stdout=log,stderr=log,check=True)
 subprocess.run(['magick',str(TMP/'out.pfm'),'-strip','-quality','91',str(OUT/(name+'.jpg'))],check=True);print('READY',name,flush=True)
# Finish the key reference views before rendering all orbit angles.
for name,pos,target,lens in views:
 cam(pos,target,lens);render(name)
cam((-210,-285,178),(-10,6,6),35);render('hero',1800,740,24)
frames=[];base=math.atan2(-420,300)
for i in range(12):
 a=base+i*math.tau/12;cam((516*math.cos(a),10+516*math.sin(a),315),(0,10,1),43);render('orbit-%02d'%i,1200,790,12);frames.append('models/renders/orbit-%02d.jpg'%i)
(OUT/'orbit-manifest.json').write_text(json.dumps({'frames':frames,'description':'Twelve camera renders from the actual downloadable model. Standard render denoising only.'}))
for ob in s.objects:
 if ob.type!='CAMERA':ob.hide_render=True
c.location=(0,0,1000);c.rotation_euler=(math.pi/2,0,0);c.data.type='PANO';c.data.panorama_type='EQUIRECTANGULAR';s.render.resolution_x=1024;s.render.resolution_y=512;s.cycles.samples=1;s.render.image_settings.file_format='HDR';s.render.filepath=str(R/'park-sky.hdr');bpy.ops.render.render(write_still=True)
print('ALL_RENDERS_READY',flush=True)

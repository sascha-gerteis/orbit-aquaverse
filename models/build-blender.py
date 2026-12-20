import bpy,json,math,sys
from pathlib import Path
from mathutils import Vector
root=Path(__file__).parent;data=json.loads((root/'park-scene.json').read_text())
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
materials={};groups={}
def material(o):
 k=o['color']+'|'+o['layer']
 if k not in materials:
  m=bpy.data.materials.new(k);m.diffuse_color=tuple(int(o['color'][i:i+2],16)/255 for i in [1,3,5])+(1,);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=.28 if o['layer']=='water' else .8;materials[k]=m
 return materials[k]
def pos(p):return(p[0],-p[2],p[1])
for i,o in enumerate(data['objects']):
 t=o['type'];p=pos(o['position']);ob=None
 if t=='box':
  bpy.ops.mesh.primitive_cube_add(size=1,location=p);ob=bpy.context.object;ob.scale=(o['size'][0],o['size'][2],o['size'][1]);ob.rotation_euler.z=-o.get('rotation',0)
 elif t=='cylinder':
  bpy.ops.mesh.primitive_cone_add(vertices=12,radius1=o['radius'],radius2=o['radiusTop'],depth=o['height'],location=p);ob=bpy.context.object
 elif t=='sphere':
  bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=7,radius=1,location=p);ob=bpy.context.object;ob.scale=(o['size'][0],o['size'][2],o['size'][1])
 elif t=='polygon':
  points=o['points'];n=len(points);verts=[(x,-z,h) for h in [o['position'][1],o['position'][1]+o['depth']] for x,z in points];faces=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)];me=bpy.data.meshes.new(o['name']);me.from_pydata(verts,[],faces);me.update();ob=bpy.data.objects.new(o['name'],me);bpy.context.collection.objects.link(ob)
 else:
  cu=bpy.data.curves.new(o['name'],'CURVE');cu.dimensions='3D';cu.resolution_u=4;cu.bevel_depth=o['radius'];cu.bevel_resolution=1;cu.use_fill_caps=True;s=cu.splines.new('BEZIER');s.bezier_points.add(len(o['points'])-1)
  for q,pnt in zip(s.bezier_points,o['points']):q.co=pos(pnt);q.handle_left_type='AUTO';q.handle_right_type='AUTO'
  s.use_cyclic_u=o.get('closed',False);ob=bpy.data.objects.new(o['name'],cu);bpy.context.collection.objects.link(ob)
  ob.location=p
  if t=='river' or o['layer']=='paths' or o.get('flat'):ob.scale.z=.08
 ob.name=o['name'];ob.data.materials.append(material(o));ob['park_area']=o['zone'];ob['layer']=o['layer'];groups.setdefault((o['zone'],o['layer'],o['color']),[]).append(ob)
 if i%200==0:print('Built',i,flush=True)
# bake and merge by area/material for portable exports
for key,objects in groups.items():
 bpy.ops.object.select_all(action='DESELECT')
 for ob in objects:ob.select_set(True)
 bpy.context.view_layer.objects.active=objects[0];bpy.ops.object.convert(target='MESH');bpy.ops.object.join();bpy.context.object.name=' · '.join(key[:2])+' '+key[2]
# camera and presentation scene
bpy.ops.object.camera_add(location=(390,-480,400));camera=bpy.context.object;camera.rotation_euler=(Vector((0,10,0))-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.type='ORTHO';camera.data.ortho_scale=570;bpy.context.scene.camera=camera
bpy.ops.object.light_add(type='AREA',location=(-150,-100,360));bpy.context.object.data.energy=2300000;bpy.context.object.data.shape='DISK';bpy.context.object.data.size=250
scene=bpy.context.scene;scene.world.color=(.7,.78,.73);scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False;scene.render.resolution_x=1600;scene.render.resolution_y=1200;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.filepath=str(root/'park-preview.png');scene.view_settings.view_transform='AgX';scene['model_limitations']=data['disclaimer'];scene['source_urls']='\n'.join(s['url'] for s in data['sources'])
bpy.ops.wm.save_as_mainfile(filepath=str(root/'ORBIT_Aquaverse_Park_8.4.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(root/'ORBIT_Aquaverse_Park_8.4.glb'),export_format='GLB',export_cameras=False,export_lights=False,export_extras=True)
print('EXPORT_COMPLETE',flush=True);bpy.ops.render.render(write_still=True)

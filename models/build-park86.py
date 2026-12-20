import bpy,math,random,json,os,time
from pathlib import Path
from mathutils import Vector
random.seed(86)
ROOT=Path(__file__).resolve().parent;BASE=ROOT.parent;TEX=ROOT/'textures';OUT=ROOT/'renders';OUT.mkdir(exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for x in list(bpy.data.materials):bpy.data.materials.remove(x)
M={};B={};Z=[]
def mat(name,color,rough=.45,metal=0,texture=None,normal=None,scale=1,trans=0):
 color=tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in color);m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;nt=m.node_tree;p=nt.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 if 'Coat Weight' in p.inputs:p.inputs['Coat Weight'].default_value=.35 if 'flume' in name else .08
 if trans:p.inputs['Transmission Weight'].default_value=trans;p.inputs['IOR'].default_value=1.333
 if texture and (TEX/texture).exists():
  tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(TEX/texture),check_existing=True);nt.links.new(tex.outputs['Color'],p.inputs['Base Color'])
  if name in ['wood','bamboo','thatch']:
   mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(.62,.39,.18,1);nt.links.new(tex.outputs['Color'],mix.inputs[1]);nt.links.new(mix.outputs[0],p.inputs['Base Color'])
 if normal and (TEX/normal).exists():
  tn=nt.nodes.new('ShaderNodeTexImage');tn.image=bpy.data.images.load(str(TEX/normal),check_existing=True);tn.image.colorspace_settings.name='Non-Color';n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=.55;nt.links.new(tn.outputs['Color'],n.inputs['Color']);nt.links.new(n.outputs[0],p.inputs['Normal'])
 M[name]=m;return name
# Retain CC0 photographic material pixels in the GLB at useful mobile resolutions.
for p in list(TEX.glob('*.jpg')):
 im=bpy.data.images.load(str(p),check_existing=True)
 if max(im.size)>1536:
  ratio=1024/max(im.size);im.scale(int(im.size[0]*ratio),int(im.size[1]*ratio));im.filepath_raw=str(p);im.file_format='JPEG';im.save()
mat('concrete',(.62,.51,.40),.86,texture='concrete_diff.jpg',normal='concrete_normal.jpg')
mat('pool_tiles',(.25,.78,.83),.23);mat('pool_coping',(.86,.82,.70),.7,texture='concrete_diff.jpg',normal='concrete_normal.jpg')
mat('wet_deck',(.63,.48,.36),.43,texture='concrete_diff.jpg',normal='concrete_normal.jpg')
mat('soil',(.22,.25,.13),.95);mat('lawn',(.19,.29,.10),.95,texture='grass_diff.jpg',normal='grass_normal.jpg');mat('asphalt',(.105,.125,.13),.93);mat('line',(.85,.84,.72),.7)
mat('steel_dark',(.035,.045,.048),.34,.68);mat('steel_blue',(.035,.11,.21),.38,.65);mat('steel_yellow',(.93,.58,.018),.36,.5);mat('steel_red',(.65,.045,.035),.35,.5);mat('steel_white',(.83,.83,.77),.4,.5);mat('steel_green',(.045,.36,.27),.39,.55)
for n,c in [('green',(.025,.52,.27)),('lime',(.46,.71,.10)),('blue',(.03,.42,.66)),('white',(.90,.91,.83)),('cyan',(.20,.70,.77)),('yellow',(.98,.66,.035)),('red',(.84,.045,.065)),('pink',(.74,.12,.43)),('purple',(.25,.12,.43)),('black',(.025,.035,.042)),('orange',(.94,.24,.055))]:mat('flume_'+n,c,.25,.045)
mat('wood',(.29,.18,.075),.85,texture='palm_diff.jpg',normal='palm_normal.jpg');mat('bamboo',(.46,.29,.115),.7,texture='palm_diff.jpg',normal='palm_normal.jpg');mat('thatch',(.28,.23,.145),.98,texture='palm_diff.jpg',normal='palm_normal.jpg')
mat('leaf',(.07,.28,.055),.7);mat('leaf_light',(.14,.38,.075),.68);mat('leaf_dark',(.025,.16,.045),.8);mat('palm_bark',(.32,.25,.13),.9,texture='palm_diff.jpg',normal='palm_normal.jpg')
mat('rock',(.28,.29,.23),.95);mat('rock_dark',(.15,.17,.13),.95);mat('sand',(.63,.55,.39),.95);mat('cream',(.85,.80,.65),.66);mat('fabric_white',(.93,.91,.82),.9);mat('fabric_yellow',(.95,.65,.06),.88);mat('cushion',(.65,.64,.52),.94)
mat('water',(.07,.72,.82),.10,.07,trans=.20);mat('foam',(.77,.94,.94),.5);mat('glass',(.11,.20,.23),.13,.4);mat('screen',(.03,.04,.075),.23);mat('sign_gold',(.92,.56,.025),.35,.45)
for label,rect in [('left',(.327,.55,.405,.66)),('centre',(.414,.55,.561,.665)),('right',(.572,.55,.646,.66))]:
 material=mat('screen_'+label,(.3,.3,.3),.35)
 nt=M[material].node_tree;node=nt.nodes.new('ShaderNodeTexImage');node.image=bpy.data.images.load(str(ROOT.parent/'media/wave-pool-reference.jpg'),check_existing=True);p=nt.nodes.get('Principled BSDF');nt.links.new(node.outputs['Color'],p.inputs['Base Color']);nt.links.new(node.outputs['Color'],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=.2

# physically model water surface normal variation, retained in Blender render
for name in ['water']:
 nt=M[name].node_tree;p=nt.nodes.get('Principled BSDF');tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=5;tex.inputs['Detail'].default_value=4;b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.2;b.inputs['Distance'].default_value=.06;nt.links.new(tex.outputs['Fac'],b.inputs['Height']);nt.links.new(b.outputs[0],p.inputs['Normal'])
def zone(id,name,x,y,description):Z.append(dict(id=id,name=name,position=[x,5,-y],description=description))
def add(verts,faces,material,zone='site',layer='amenities',uv=None):
 key=(zone,layer,material);b=B.setdefault(key,[[],[],[]]);offset=len(b[0]);b[0].extend(verts);b[1].extend([tuple(i+offset for i in f) for f in faces]);b[2].extend(uv if uv else [(p[0]/3,p[1]/3) for p in verts])
def box(p,s,m,z='site',l='amenities',rz=0):
 x,y,h=p;a,b,c=[i/2 for i in s];v=[]
 for X,Y,H in [(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)]:v.append((x+X*math.cos(rz)-Y*math.sin(rz),y+X*math.sin(rz)+Y*math.cos(rz),h+H))
 add(v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,z,l)
def cyl(p,r,h,m,z='site',l='amenities',rt=None,N=12):
 rt=r if rt is None else rt;x,y,q=p;v=[];uv=[]
 for j,R in enumerate([r,rt]):
  for i in range(N+1):
   a=i*math.tau/N;v.append((x+R*math.cos(a),y+R*math.sin(a),q+(j-.5)*h));uv.append((i/N,h*j/2))
 f=[tuple(range(N-1,-1,-1)),tuple(range(N+1,(N+1)*2-1))]+[(i,i+1,i+N+2,i+N+1) for i in range(N)];add(v,f,m,z,l,uv)
def beam(a,b,r,m,z='site',l='amenities',N=7):
 A=Vector(a);D=Vector(b)-A;d=D.normalized();u=d.cross(Vector((0,0,1)))
 if u.length<.01:u=d.cross(Vector((0,1,0)))
 u.normalize();v=d.cross(u).normalized();verts=[]
 for P in [A,Vector(b)]:
  for j in range(N):verts.append(tuple(P+r*(math.cos(j*math.tau/N)*u+math.sin(j*math.tau/N)*v)))
 add(verts,[tuple(range(N-1,-1,-1)),tuple(range(N,N*2))]+[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)],m,z,l)
def sphere(p,s,m,z='site',l='amenities',seg=16,rings=10,noise=0):
 v=[]
 for i in range(rings+1):
  th=math.pi*i/rings
  for j in range(seg):
   a=math.tau*j/seg;f=1+noise*(math.sin(a*7+th*9)+.5*math.sin(a*13-th*5));v.append((p[0]+s[0]*math.sin(th)*math.cos(a)*f,p[1]+s[1]*math.sin(th)*math.sin(a)*f,p[2]+s[2]*math.cos(th)*f))
 add(v,[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(rings) for j in range(seg)],m,z,l)
def smooth(points,n=12,closed=False):
 pts=[Vector(p) for p in points];a=pts[-1:]+pts+pts[:2] if closed else [pts[0]]+pts+[pts[-1]];out=[]
 for i in range(1,len(a)-2):
  P0,P1,P2,P3=a[i-1:i+3]
  for j in range(n):
   t=j/n;out.append(.5*((2*P1)+(-P0+P2)*t+(2*P0-5*P1+4*P2-P3)*t*t+(-P0+3*P1-3*P2+P3)*t*t*t))
 out.append(out[0] if closed else pts[-1]);return out
def pipe(points,r,m,z='site',l='amenities',N=8,steps=8):
 P=smooth(points,steps);v=[]
 for i,p in enumerate(P):
  t=(P[min(len(P)-1,i+1)]-P[max(0,i-1)]).normalized();u=t.cross(Vector((0,0,1)))
  if u.length<.1:u=Vector((1,0,0))
  u.normalize();w=t.cross(u).normalized()
  for j in range(N):v.append(tuple(p+r*(u*math.cos(j*math.tau/N)+w*math.sin(j*math.tau/N))))
 add(v,[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(len(P)-1) for j in range(N)],m,z,l)
def flume(name,points,r,colors,z,closed=True,step=.85,support=True):
 # Every flume is a smooth hollow surface with real seams and edge rails.
 P=smooth(points,16);cum=[0]
 for i in range(1,len(P)):cum.append(cum[-1]+(P[i]-P[i-1]).length)
 vertices=[];uv=[];frames=[];N=20 if closed else 14
 for i,p in enumerate(P):
  t=(P[min(len(P)-1,i+1)]-P[max(0,i-1)]).normalized();u=t.cross(Vector((0,0,1)))
  if u.length<.02:u=Vector((1,0,0))
  u.normalize();w=u.cross(t).normalized();frames.append((u,w))
  for j in range(N+1):
   a=j*math.tau/N if closed else -1.9+j*3.8/N
   q=p+r*(u*math.sin(a)+w*(1-math.cos(a))) if not closed else p+r*(u*math.sin(a)+w*math.cos(a))
   vertices.append(tuple(q));uv.append((j/N,cum[i]/2))
 # separate material groups share actual vertices without unbounded object counts
 faces={}
 for i in range(len(P)-1):
  m=colors[int(cum[i]/2.2)%len(colors)]
  for j in range(N):faces.setdefault(m,[]).append((i*(N+1)+j,i*(N+1)+j+1,(i+1)*(N+1)+j+1,(i+1)*(N+1)+j))
 for m,f in faces.items():add(vertices,f,m,z,'rides',uv)
 # moulded seams and support cradles
 last=-5
 for i,p in enumerate(P):
  if cum[i]-last>3.4:
   last=cum[i];u,w=frames[i]
   if p.z>2.8 and support:
    beam((p.x,p.y,.05),(p.x,p.y,p.z-r*.95),.15,'steel_dark',z,'rides');beam((p.x-1.2,p.y,.1),(p.x,p.y,p.z-r*.95),.07,'steel_yellow',z,'rides')
    cyl((p.x,p.y,.12),.42,.18,'steel_white',z,'rides')
   if closed:
    pts=[p+(r+.035)*(u*math.sin(j*math.tau/24)+w*math.cos(j*math.tau/24)) for j in range(25)]
    for a,b in zip(pts,pts[1:]):beam(a,b,.023,'steel_white',z,'rides',5)
 if not closed:
  for a in [-1.9,1.9]:pipe([tuple(p+r*(u*math.sin(a)+w*(1-math.cos(a)))) for p,(u,w) in zip(P[::4],frames[::4])],.055,colors[0],z,'rides',6,2)
 return P

def polygon(points,h,m,z='site',l='paths'):
 add([(x,y,h) for x,y in points],[tuple(range(len(points)))],m,z,l)
def oval(x,y,a,b,n=70):return [(x+a*math.cos(j*math.tau/n),y+b*math.sin(j*math.tau/n)) for j in range(n)]
def ribbon(points,width,h,m,z='site',l='paths',closed=True):
 P=smooth([(x,y,h) for x,y in points],8,closed);v=[]
 for i,p in enumerate(P):
  t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();u=Vector((-t.y,t.x,0));v.extend([tuple(p+u*width/2),tuple(p-u*width/2)])
 add(v,[(i*2,i*2+1,i*2+3,i*2+2) for i in range(len(P)-1)],m,z,l)
 return P

def railing(a,b,h,z,m='steel_blue'):
 A=Vector(a);C=Vector(b);d=(C-A);count=max(1,int(d.length/.65));beam(A+Vector((0,0,h)),C+Vector((0,0,h)),.045,m,z,'rides');beam(A+Vector((0,0,h*.45)),C+Vector((0,0,h*.45)),.03,m,z,'rides')
 for i in range(count+1):p=A+d*(i/count);beam(p,p+Vector((0,0,h)),.025,m,z,'rides',5)
def platform(x,y,w,d,h,z):
 box((x,y,h),(w,d,.20),'steel_blue',z,'rides')
 for a,b in [((x-w/2,y-d/2,h),(x+w/2,y-d/2,h)),((x+w/2,y-d/2,h),(x+w/2,y+d/2,h)),((x+w/2,y+d/2,h),(x-w/2,y+d/2,h)),((x-w/2,y+d/2,h),(x-w/2,y-d/2,h))]:railing(a,b,1.1,z)
 # closely spaced deck slats catch light and break the flat-block appearance
 for yy in range(int(d/.45)):beam((x-w/2,y-d/2+yy*.45,h+.13),(x+w/2,y-d/2+yy*.45,h+.13),.018,'steel_white',z,'rides',4)
def tower(x,y,w,d,h,z):
 for a in [-w/2,w/2]:
  for b in [-d/2,d/2]:
   for k in range(math.ceil(h/1.5)):cyl((x+a,y+b,k*1.5+.75),.25,min(1.5,h-k*1.5),'steel_yellow' if k%2 else 'steel_dark',z,'rides')
   cyl((x+a,y+b,.12),.58,.24,'steel_white',z,'rides')
 for lev in [h/3,h*2/3,h]:
  platform(x,y,w+1,d+1,lev,z)
  for b in [-d/2,d/2]:
   beam((x-w/2,y+b,lev-h/3),(x+w/2,y+b,lev),.075,'steel_yellow',z,'rides');beam((x+w/2,y+b,lev-h/3),(x-w/2,y+b,lev),.075,'steel_yellow',z,'rides')
 # actual stair treads, stringers and railings
 for j in range(6):
  y1=y-d/2+(0 if j%2==0 else d);y2=y+d/2 if j%2==0 else y-d/2;x1=x+w/2+2;start=j*h/6;end=(j+1)*h/6
  for k in range(13):box((x1,y1+(y2-y1)*(k+.5)/13,start+(end-start)*(k+.5)/13),(2,.45,.1),'steel_blue',z,'rides')
  for dx in [-1,1]:
   beam((x1+dx,y1,start),(x1+dx,y2,end),.11,'steel_dark',z,'rides');beam((x1+dx,y1,start+1),(x1+dx,y2,end+1),.045,'steel_blue',z,'rides')
  for k in range(7):
   q=k/6
   for dx in [-1,1]:beam((x1+dx,y1+(y2-y1)*q,start+(end-start)*q),(x1+dx,y1+(y2-y1)*q,start+(end-start)*q+1),.025,'steel_blue',z,'rides',5)

def roof(x,y,w,d,h,peak,z,material='thatch',front=True):
 # two genuinely pitched faces, with structural rafters underneath
 v=[(x-w/2,y-d/2,h),(x+w/2,y-d/2,h),(x,y-d/2,peak),(x-w/2,y+d/2,h),(x+w/2,y+d/2,h),(x,y+d/2,peak)]
 add(v,[(0,3,5,2),(2,5,4,1)],material,z,'amenities')
 for yy in [y-d/2+i*d/max(1,int(d/1.6)) for i in range(int(d/1.6)+1)]:
  beam((x-w/2,yy,h-.15),(x,yy,peak-.15),.13,'bamboo',z);beam((x+w/2,yy,h-.15),(x,yy,peak-.15),.13,'bamboo',z)
 for xx in [-w/2,w/2]:
  for yy in [y-d/2,y+d/2]:beam((x+xx,yy,.2),(x+xx,yy,h),.19,'bamboo',z)
 # thick thatch eave and ridge, a smooth sloping surface rather than a solid prism
 beam((x,y-d/2,peak),(x,y+d/2,peak),.16,'wood',z)
 for side in [-1,1]:
  for k in range(1,9):
   t=k/9;beam((x+side*w/2*t,y-d/2,h*t+peak*(1-t)+.04),(x+side*w/2*t,y+d/2,h*t+peak*(1-t)+.04),.07,'thatch',z)

def text(body,p,size,m,z,rot=(math.pi/2,0,0),extrude=.025):
 cu=bpy.data.curves.new(body,'FONT');cu.body=body;cu.size=size;cu.align_x='CENTER';cu.extrude=extrude;cu.bevel_depth=.008;ob=bpy.data.objects.new(body,cu);bpy.context.collection.objects.link(ob);ob.location=p;ob.rotation_euler=rot;cu.materials.append(M[m]);ob['zone']=z;ob['layer']='amenities';return ob
# Layout traced from Esri/Vantor imagery dated 2025-03-23, source overview 2048 x 2048.
# Pixel coordinates are retained for reproducibility; heights use photographs and remain approximate.
S=.371;X0=825;Y0=1080
F=[]
def P(x,y,h=0):return ((x-X0)*S,(Y0-y)*S,h)
def pp(points,h=0):return [P(*q) if len(q)==3 else P(*q,h) for q in points]
def poly(points,h,m,z='site',l='paths',smoothen=True):
 pts=pp(points,h);pts=smooth(pts,5,True) if smoothen else pts;polygon([(v[0],v[1]) for v in pts],h,m,z,l);return [(v[0],v[1]) for v in pts]
def center(points):return (sum(p[0] for p in points)/len(points),sum(p[1] for p in points)/len(points))
def feat(id,name,z,points,kind,confidence='traced footprint; photographic heights'):
 cx,cy=center(points);F.append(dict(id=id,name=name,zone=z,pixels=points,kind=kind,position=[P(cx,cy)[0],5,-P(cx,cy)[1]],basis=confidence))
def patch(points,m='soil',z='landscape',h=-.43):return poly(points,h,m,z,'landscape')
def pathpix(points,w,m='concrete',h=-.35,z='site',closed=False):return ribbon([P(*p)[:2] for p in points],w,h,m,z,'paths',closed)
def pool(id,name,points,z,depth=.7):
 f=poly(points,-depth,'pool_tiles',z,'water');poly(points,-.14,'water',z,'water');pipe([(x,y,-.06) for x,y in f],.15,'cream',z,'paths',7,2);feat(id,name,z,points,'pool');return f
# Building and structure placement transforms the same detailed parts used in 8.5.
def placed(px,py,angle,fn):
 counts={k:len(v[0]) for k,v in B.items()};before=set(bpy.data.objects);fn();a=math.radians(-angle);ca,sa=math.cos(a),math.sin(a);cx,cy,_=P(px,py)
 for k,v in B.items():
  for i in range(counts.get(k,0),len(v[0])):
   x,y,h=v[0][i];v[0][i]=(cx+x*ca-y*sa,cy+x*sa+y*ca,h)
 for ob in set(bpy.data.objects)-before:
  x,y,h=ob.location;ob.location=(cx+x*ca-y*sa,cy+x*sa+y*ca,h);ob.rotation_euler.z+=a

def building(id,name,cx,cy,w,d,ang,h,peak,z='food',material='thatch',walls=True):
 def make():
  if walls:
   box((0,0,h/2-.3),(w*S,d*S,h),'cream',z)
   for x in range(int(w*S/3.5)):
    xx=-w*S/2+1.5+x*3.5;box((xx,-d*S/2-.03,1.5),(1.8,.08,2),'glass',z)
  roof(0,0,w*S,d*S,h,peak,z,material)
 placed(cx,cy,ang,make);feat(id,name,z,[(cx-w/2,cy-d/2),(cx+w/2,cy+d/2)],'building')
 return P(cx,cy)
def label(name,px,py,h=3,size=.8,z='site',angle=math.pi/2):
 x,y,_=P(px,py);return text(name,(x,y,h),size,'flume_white',z,rot=(math.pi/2,0,angle))
def ride(id,name,points,r,colors,z,closed=True):
 flume(name,pp(points),r,colors,z,closed);feat(id,name,z,[p[:2] for p in points],'slide', 'aerial path and attraction photographs; vertical profile approximate')
def rect_water(px,py,w,d,z):pool(z+'-water','Landing water',[(px-w/2,py-d/2),(px+w/2,py-d/2),(px+w/2,py+d/2),(px-w/2,py+d/2)],z)
# Accurate irregular developed outline, with the kart/onsen wing west of the main pool.
site=[(415,706),(717,700),(840,706),(946,725),(1074,731),(1140,878),(1214,911),(1191,1010),(1146,1118),(1070,1295),(990,1465),(928,1467),(860,1449),(735,1430),(681,1402),(679,1341),(602,1311),(627,1222),(729,1236),(738,1152),(747,1081),(703,1044),(608,1041),(608,968),(578,941),(417,916),(403,858)]
box((0,0,-2),(1600,1600,2),'lawn','landscape','landscape');poly(site,-.65,'concrete','site','paths',False);feat('park-boundary','Developed park footprint','site',site,'boundary')
# Frontage road and access lanes follow the real diagonal eastern boundary.
pathpix([(1435,650),(1333,905),(1235,1132),(1143,1355),(1041,1580)],30,'asphalt',-.63,'parking')
for d in [-6,0,6]:
 pathpix([(1435+d,650),(1333+d,905),(1235+d,1132),(1143+d,1355),(1041+d,1580)],.12,'line',-.43,'parking')
pathpix([(1222,937),(1213,996),(1155,1120),(1095,1272),(1049,1393),(1022,1460)],7,'asphalt',-.5,'parking')
# Low actual boundary walls and the west-side service access.
for points in [[(407,710),(403,906),(591,944),(609,1041),(721,1055)],[(681,1350),(692,1411),(929,1470)],[(1074,729),(978,710),(838,697),(416,698)]]:
 pts=pp(points,.1)
 for a,b in zip(pts,pts[1:]):beam(a,b,.30,'cream','site','paths');beam((a[0],a[1],1.6),(b[0],b[1],1.6),.08,'steel_green','site','paths')
pathpix([(397,687),(596,685),(839,686),(1084,700)],4,'asphalt',-.55,'backstage')
# Shared spatial anchors, not schematic guessed positions.
zones=[('entry','Entrance & guest services',1071,1060,'Bamboo arrival hall, welcome counters and Hollywood Square beside the front entrance.'),('ghost','Ghostbusters',900,1324,'Shared launch structure, Proton Stream dome, Ghost Trap pods and paired speed-racer tubes.'),('zombie','Zombieland',876,1167,'Six mat-racing lanes, launch structures, two drop-slide routes and their actual runout corridor.'),('jumanji','Jumanji',780,1324,'The intertwined Jungle Stampede and Viper routes, Jaguar Mountain ramp and landing area.'),('river','Swallow Falls River',756,1170,'The winding water channel through the southern attraction island, traced around the rides.'),('wave','Mega Wave Pool',810,877,'The traced freeform lagoon, narrow screen-side neck, three-screen stage and surrounding cabanas.'),('hotel','Hotel Transylvania',993,882,'The asymmetric play pool, nine flume routes, buckets, platforms, bridges and monster entry.'),('surf',"Surf’s Up",904,1080,'Double sheet-wave surface and the bamboo-roofed spectator bar behind it.'),('golf','Emoji Golf',699,989,'The landscaped nine-hole course south-west of the wave pool, with themed obstacles.'),('kart','Gran Turismo Race Club',613,817,'The western serpentine circuit, pits, start grid and track-side facilities.'),('food','Bamboo Food Pavilion',820,1002,'The large curved food pavilion following the southern wave-pool edge, plus concessions.'),('bumper','Frozen Empire bumper cars',1148,936,'The covered attraction on the entrance-side of the Transylvania district, reconciled with the newer operator map.'),('onsen','Onsen & wellness',468,781,'The separate relaxation-pool wing west of the kart circuit, with sauna and spa buildings.'),('parking','Arrival & parking',1148,1053,'Road-side arrival, parking bays and the pedestrian entrance corridor.'),('backstage','Service & support',659,1261,'Visible pump, service and storage buildings on the western perimeter.'),('square','Hollywood Square',1005,1027,'The central show and arrival square, including the octagonal canopy.'),('changing','Lockers & changing',1101,812,'The long eastern changing-room and locker building beside the family water-play zone.'),('carnival','Carnival & frontage',1045,1268,'The long connected frontage canopy with stalls and sheltered guest space.')]
for a,b,x,y,desc in zones:
 xx,yy,_=P(x,y);zone(a,b,xx,yy,desc)
# Mega Wave Pool: exact traced outline replaces the previous oversized oval.
wavepx=[(749,781),(826,767),(834,809),(845,825),(870,836),(889,849),(901,864),(897,884),(891,900),(890,915),(878,931),(857,937),(844,947),(824,952),(803,957),(783,955),(767,947),(753,929),(739,917),(730,900),(730,880),(738,862),(746,842),(755,823)]
wavepoly=pool('wave-lagoon','Mega Wave Pool waterline',wavepx,'wave')
# Stage block and separate screen apertures are rotated to their aerial roof footprint.
def stage():
 box((0,1.5,3),(42,12,6),'flume_red','wave');box((0,2,8),(43,11,.4),'flume_cyan','wave')
 for x,w,label_,rect in [(-14,10,'left',(.327,.55,.405,.66)),(0,15,'centre',(.414,.55,.561,.665)),(14,10,'right',(.572,.55,.646,.66))]:
  box((x,-4.7,7),(w+.5,.7,9),'steel_dark','wave');u1,v1,u2,v2=rect;add([(x-w/2,-5.1,3),(x+w/2,-5.1,3),(x+w/2,-5.1,11),(x-w/2,-5.1,11)],[(0,1,2,3)],'screen_'+label_,'wave','amenities',[(u1,v1),(u2,v1),(u2,v2),(u1,v2)])
  for xx in [x-w/2-.5,x+w/2+.5]:beam((xx,-5.2,0),(xx,-5.2,13),.11,'steel_white','wave')
 text('COLUMBIA PICTURES',(0,-5.3,12.5),1.05,'flume_white','wave');text('AQUAVERSE',(0,-5.3,1),2.5,'flume_white','wave')
 for x in [-20,20]:
  pts=[(x+(2.5 if j%2==0 else 1.05)*math.cos(math.pi/2+j*math.pi/5),-5.2,12.5+(2.5 if j%2==0 else 1.05)*math.sin(math.pi/2+j*math.pi/5)) for j in range(10)];add(pts,[tuple(range(10))],'sign_gold','wave')
placed(780,750,-13,stage);feat('three-screen-stage','Three-screen stage and plant room','wave',[(717,723),(831,710),(845,771),(739,796)],'building')
# Hotel Transylvania waterline includes the narrow north spur and deep southern lobes.
hotelpx=[(962,789),(999,786),(1020,796),(1030,818),(1054,829),(1067,844),(1066,859),(1055,875),(1061,894),(1058,909),(1044,920),(1032,930),(1027,947),(1014,962),(992,974),(970,973),(950,964),(940,950),(934,929),(922,916),(914,895),(915,877),(923,855),(928,835),(944,820)]
hotelpoly=pool('transylvania-pool','Hotel Transylvania pool waterline',hotelpx,'hotel')
# The scaffold follows the actual long north-south structure; two main tipping features, not six identical roofs.
playnodes=[(960,854,8),(980,840,9),(1001,853,10),(1013,880,10),(1001,908,8),(978,923,7),(956,902,8)]
for i,(x,y,h) in enumerate(playnodes):
 def make(i=i,h=h):
  for a in [-1.5,1.5]:
   for b in [-1.5,1.5]:beam((a,b,-.3),(a,b,h+1.6),.11,['flume_purple','flume_orange','flume_cyan','flume_green'][i%4],'hotel','rides')
  platform(0,0,3.5,3.5,h,'hotel')
  if i in [0,2,4]:roof(0,0,4,4,h+1.5,h+3,'hotel','flume_purple')
  if i in [1,5]:
   cyl((0,0,h+3),1.25,2,'flume_lime','hotel','rides',rt=1.5,N=24)
   for dx in [-.45,.45]:sphere((dx,-1.4,h+3.2),(.3,.15,.38),'flume_white','hotel','rides');sphere((dx,-1.55,h+3.2),(.13,.05,.2),'flume_black','hotel','rides')
 placed(x,y,0,make)
for (ax,ay,ah),(bx,by,bh) in zip(playnodes,playnodes[1:]+playnodes[:1]):
 A=Vector(P(ax,ay,ah));C=Vector(P(bx,by,bh));n=(C-A).cross(Vector((0,0,1))).normalized()*.65;add([tuple(A+n),tuple(A-n),tuple(C-n),tuple(C+n)],[(0,1,2,3)],'steel_blue','hotel','rides')
 for sign in [-1,1]:railing(A+n*sign,C+n*sign,1,'hotel','flume_cyan')
# Visible cyan, black/white and magenta helices, plus long low family chutes.
for i,(cx,cy,sx,sy,h,colors) in enumerate([(1040,867,1002,854,10,['flume_cyan','flume_white']),(953,865,979,841,9,['flume_black','flume_white']),(965,933,978,921,7,['flume_pink','flume_purple'])]):
 pts=[(sx,sy,h)]
 for k in range(29):
  a=k*math.tau*1.9/28;pts.append((cx+16*math.cos(a),cy+16*math.sin(a),h-.25*k))
 pts.append((cx+22,cy+8,.6));ride('hotel-helix-'+str(i+1),'Transylvania spiral '+str(i+1),pts,.6,colors,'hotel',i==1)
family=[[(1012,879,9),(1040,886,7),(1039,913,5),(1010,935,2),(997,944,.5)],[(1008,879,9),(1033,892,6),(1032,915,4),(1005,937,1.5),(990,947,.5)],[(1000,908,8),(1020,919,5),(1021,941,2),(1004,956,.6)],[(978,924,7),(982,941,4),(970,951,1),(951,950,.5)],[(958,902,8),(935,911,5),(941,929,2),(951,933,.5)],[(959,854,7),(937,848,4),(927,865,2),(931,887,.5)]]
for i,pts in enumerate(family):ride('hotel-family-'+str(i+1),'Transylvania family slide '+str(i+1),pts,.55,['flume_yellow','flume_orange'] if i<2 else ['flume_pink'] if i==2 else ['flume_cyan','flume_white'],'hotel',i==3)
# Monster heads, water cannons, arch and distinctively blue octopus entrance.
for x,y in [(953,891),(985,878),(1000,898),(1019,882)]:
 xx,yy,_=P(x,y);beam((xx,yy,0),(xx,yy,6),.10,'flume_purple','hotel','rides');sphere((xx,yy,7),(1.2,.8,1),'flume_lime','hotel','rides')
 for dx in [-.45,.45]:sphere((xx+dx,yy-.76,7.2),(.26,.12,.3),'flume_white','hotel','rides');sphere((xx+dx,yy-.87,7.2),(.1,.05,.15),'flume_black','hotel','rides')
xx,yy,_=P(1017,967);sphere((xx,yy,4),(2.1,1,2.3),'flume_blue','hotel','rides',24,16)
for dx in [-.8,.8]:sphere((xx+dx,yy-1,4.6),(.7,.2,1),'flume_white','hotel','rides');sphere((xx+dx,yy-1.2,4.5),(.3,.08,.45),'flume_black','hotel','rides')
for sign in [-1,1]:pipe([(xx+sign,yy,3),(xx+sign*3,yy-1,2),(xx+sign*4,yy-2,.5),(xx+sign*3.7,yy-3,.1)],.5,'flume_blue','hotel','rides',12,10)
feat('hotel-play-system','Seven linked platforms and nine slide routes','hotel',[(945,836),(1056,843),(1042,957),(940,947)],'play structure')
# River trace follows the southern island; it does not surround an invented rectangular park.
riverpx=[(764,1084),(781,1066),(811,1075),(855,1103),(899,1133),(940,1170),(964,1197),(969,1215),(945,1210),(905,1175),(864,1142),(830,1119),(802,1104),(789,1122),(794,1153),(811,1179),(841,1203),(841,1223),(827,1251),(811,1278),(805,1304),(812,1336),(824,1367),(829,1390),(817,1410),(793,1418),(753,1406),(726,1397),(712,1381),(708,1357),(715,1323),(724,1290),(739,1250),(747,1214),(751,1173),(753,1130),(756,1105)]
pathpix(riverpx,6.8,'pool_coping',-.35,'river',True);ribbon([P(*q)[:2] for q in riverpx],5.2,-.14,'water','river','water',True);feat('lazy-river','Swallow Falls River centreline','river',riverpx,'channel','visible water corridor traced; covered portions inferred')
# Local landing pools fitted between the river and rides.
pool('jumanji-landing','Jumanji landing pool',[(784,1245),(813,1237),(834,1257),(820,1286),(806,1304),(778,1294)],'jumanji')
pool('ghost-landing','Ghostbusters runout basin',[(842,1391),(892,1393),(902,1424),(850,1429)],'ghost')
# Shared Ghostbusters structure, scaled to the actual cluster, with only the observed linked spans.
placed(905,1280,-43,lambda:tower(0,0,11,9,24,'ghost'))
placed(883,1305,-43,lambda:tower(0,0,9,7,21,'ghost'))
placed(894,1291,-43,lambda:platform(0,0,12,18,22,'ghost'))
feat('ghost-launch','Shared Ghostbusters launch tower','ghost',[(868,1288),(902,1254),(930,1280),(896,1318)],'tower')
ride('proton-stream','Proton Stream',[(901,1274,24),(927,1287,23),(953,1309,22),(977,1330,19),(982,1353,16),(972,1370,14),(950,1377,12),(936,1380,10)],1.25,['flume_white','flume_cyan','flume_white','flume_blue'],'ghost')
ride('ghost-trap','Ghost Trap Adventure',[(888,1280,23),(889,1300,21),(875,1318,18),(860,1328,15),(842,1340,14),(839,1360,12),(857,1374,11),(882,1363,10),(891,1337,9),(911,1312,8.5),(941,1310,8)],.83,['flume_white','flume_white','flume_black','flume_white','flume_yellow'],'ghost')
ride('ghost-trap-runout','Ghost Trap runout',[(949,1318,7),(969,1326,6),(965,1345,4),(945,1354,2),(925,1340,1)],.9,['flume_cyan','flume_white'],'ghost',False)
# Yellow raft figure-eight is compact and nests beside the tower rather than filling the park.
ride('yellow-raft','Yellow raft channel',[(900,1272,23),(921,1269,22),(936,1254,20),(939,1234,18),(926,1225,17),(913,1230,16),(910,1248,15),(897,1262,14),(883,1256,12),(884,1242,10),(898,1240,9),(913,1255,7),(938,1264,3),(951,1248,1)],1.15,['flume_yellow'],'ghost',False)
for i in range(2):
 pts=[(892+i*4,1292,22),(876+i*4,1307,20),(869+i*4,1326,17),(880+i*4,1340,14),(903+i*4,1350,12),(920+i*4,1342,9),(914+i*4,1324,7),(902+i*4,1329,5),(899+i*4,1351,3),(884+i*4,1378,1)]
 ride('slimer-racer-'+str(i+1),'Slimer Speed Racer lane '+str(i+1),pts,.55,['flume_cyan','flume_white'],'ghost')
# Actual ride pods and smaller water dome. Orient circular faces toward the frontage.
def pod():
 x=y=0;q=0;r=3.3;N=48;v=[]
 for xx in [-2.4,2.4]:
  for j in range(N):a=j*math.tau/N;v.append((xx,r*math.cos(a),r*math.sin(a)))
 add(v,[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)],'flume_red','ghost','rides')
 for a in [0,math.tau/6,math.tau*2/6,math.tau*3/6,math.tau*4/6,math.tau*5/6]:beam((-2.4,r*math.cos(a),r*math.sin(a)),(2.4,r*math.cos(a),r*math.sin(a)),.04,'steel_red','ghost','rides')
 add([(2.43,0,0)]+[(2.43,r*.98*math.cos(j*math.tau/N),r*.98*math.sin(j*math.tau/N)) for j in range(N)],[tuple(range(N+1))],'flume_black','ghost','rides')
 ring=[(2.48,1.85*math.cos(j*math.tau/48),1.85*math.sin(j*math.tau/48)) for j in range(49)];pipe(ring,.23,'flume_red','ghost','rides',8,2)
 sphere((2.54,0,.45),(.1,.9,1.35),'flume_white','ghost','rides',24,14)
 for sign in [-1,1]:sphere((2.56,sign*.85,-.3),(.1,.7,.35),'flume_white','ghost','rides');sphere((2.67,sign*.3,.8),(.04,.13,.25),'flume_black','ghost','rides')
 beam((2.72,-1.35,-1.35),(2.72,1.35,1.35),.24,'flume_red','ghost','rides')
for px,py,h in [(861,1329,15),(943,1310,8)]:
 counts={k:len(v[0]) for k,v in B.items()};placed(px,py,0,pod)
 for k,v in B.items():
  for j in range(counts.get(k,0),len(v[0])):x,y,z=v[0][j];v[0][j]=(x,y,z+h)
 xx,yy,_=P(px,py)
 for a in [-2,2]:beam((xx+a,yy,0),(xx+a,yy,h-2),.18,'steel_red','ghost','rides')
xx,yy,_=P(951,1380);sphere((xx,yy,4),(7.5,7.5,8.7),'flume_green','ghost','rides',48,24)
for i in range(18):
 a=i*math.tau/18;pipe([(xx+7.6*math.cos(t)*math.cos(a),yy+7.6*math.cos(t)*math.sin(a),4+8.8*math.sin(t)) for t in [k*math.pi/40 for k in range(21)]],.05,'steel_green','ghost','rides',6,2)
feat('proton-dome','Stay Puft water dome','ghost',[(931,1360),(971,1400)],'ride dome')
# Zombieland’s long mat lanes share an actual starting spine, rather than an invented separate district.
placed(828,1108,-43,lambda:tower(0,0,9,7,20,'zombie'))
placed(849,1135,-43,lambda:platform(0,0,10,23,20,'zombie'))
for i in range(6):
 pts=[(827+i*3,1115,20),(846+i*3,1135,18),(864+i*3,1153,11),(877+i*3,1165,9),(893+i*3,1180,3),(922+i*3,1207,1)]
 ride('zombie-chase-'+str(i+1),'Zombie Chase lane '+str(i+1),pts,.45,['flume_white' if i%2 else 'flume_cyan'],'zombie',False)
# The two drop routes are kept in their photographed corridor. No invented vertical loop is added.
for i in range(2):
 ride('zombie-drop-'+str(i+1),'The Beast' if i==0 else 'Double Tap',[(840+i*5,1110,23+i*2),(858+i*5,1123,20),(872+i*5,1146,7),(879+i*5,1164,3),(898+i*5,1188,1.5),(929+i*5,1216,.8)],.48,['flume_white','flume_cyan'] if i==0 else ['flume_green','flume_lime'],'zombie',True)
# Jumanji retains the photographed intertwined paths, registered to the southern island.
placed(775,1320,45,lambda:tower(0,0,7,6,12,'jumanji'));placed(775,1320,45,lambda:roof(0,0,9,8,13.2,15,'jumanji','wood'))
def JP(x,y,h):return (775+.07*((x-630)+(y-280)),1320+.07*(-(x-630)+(y-280)),h)
A=[(620,280,11.7),(570,350,11),(400,354,10.5),(270,375,10),(240,444,9),(330,483,8.5),(442,480,8),(507,430,7.4),(505,527,6.8),(405,579,6),(268,548,5.2),(216,455,4.7),(248,344,4.1),(354,311,3.5),(487,348,2.8),(826,338,1.2)]
C=[(673,281,11.7),(695,384,11),(694,510,10),(784,558,9.5),(889,499,8.5),(910,393,8),(994,315,7),(1012,220,6.2),(953,171,5.6),(841,157,5),(791,220,4.5),(845,282,4),(941,298,3.3),(980,348,1.2)]
ride('jungle-stampede','Jungle Stampede',[JP(*q) for q in A],1.02,['flume_green','flume_lime','flume_green','flume_cyan'],'jumanji')
ride('viper','Viper',[JP(*q) for q in C],1.02,['flume_green','flume_green','flume_lime','flume_cyan'],'jumanji')
# Jaguar Mountain yellow ramp follows the observed diagonal; open channel includes curved wall and raised edges.
def ramp(px,py,qx,qy,w,h,z,m):
 A=Vector(P(px,py));C=Vector(P(qx,qy));D=C-A;u=D.normalized();n=Vector((-u.y,u.x,0));v=[];N=40;K=20
 for i in range(N+1):
  t=i/N
  for j in range(K+1):
   x=j/K*2-1;p=A+D*t+n*x*w*.5*(1+.12*t);p.z=.6+h*t**2.65+.8*abs(x)**5;v.append(tuple(p))
 for i in range(N):
  for j in range(K):add([v[i*(K+1)+j],v[i*(K+1)+j+1],v[(i+1)*(K+1)+j+1],v[(i+1)*(K+1)+j]],[(0,1,2,3)],m,z,'rides')
 for j in [0,K]:pipe([v[i*(K+1)+j] for i in range(0,N+1,2)],.08,m,z,'rides',7,2)
 for i in range(4,N+1,5):
  for j in [0,K]:p=v[i*(K+1)+j];beam((p[0],p[1],0),p,.13,'steel_dark',z,'rides')
ramp(774,1325,736,1352,7.5,17,'jumanji','flume_yellow');feat('jaguar-ramp','Jaguar Mountain yellow ramp','jumanji',[(726,1341),(741,1364),(783,1334),(768,1317)],'ramp')
# Rock-and-jaguar head only where observed, retaining the ramp’s relative scale.
xx,yy,_=P(731,1355)
for i in range(8):sphere((xx+random.uniform(-2,2),yy+random.uniform(-1.5,1.5),14+i*.45),(2.2,1.8,2),'rock','jumanji','rides',20,13,.08)
sphere((xx+1,yy-1,20),(2.7,1.8,2),'rock','jumanji','rides',24,16,.05)
for dx in [-1,1]:sphere((xx+1+dx,yy-2.5,20.4),(.55,.3,.32),'rock_dark','jumanji','rides')
label('JUMANJI',775,1311,12.5,1.25,'jumanji')
# Food pavilion: curved continuous pitched roof following its real spine.
spine=smooth(pp([(695,936),(730,960),(769,986),(810,1008),(851,1003),(893,983),(941,976)]),8);rv=[];width=10.5
for i,p in enumerate(spine):
 t=(spine[min(i+1,len(spine)-1)]-spine[max(i-1,0)]).normalized();n=Vector((-t.y,t.x,0))
 rv.extend([tuple(p+n*width/2+Vector((0,0,3.5))),tuple(p+Vector((0,0,8.4))),tuple(p-n*width/2+Vector((0,0,3.5)))])
 if i%5==0:
  for sg in [-1,1]:
   q=p+n*width/2*sg;beam((q.x,q.y,0),(q.x,q.y,3.5),.16,'bamboo','food');beam((q.x,q.y,3.5),(p.x,p.y,8.4),.12,'bamboo','food')
 if i%4==0:
  cyl((p.x,p.y,.7),.65,.10,'wood','food');beam((p.x,p.y,0),(p.x,p.y,.7),.07,'wood','food')
add(rv,[(i*3,i*3+3,i*3+4,i*3+1) for i in range(len(spine)-1)]+[(i*3+1,i*3+4,i*3+5,i*3+2) for i in range(len(spine)-1)],'thatch','food')
feat('curved-pavilion','Curved Bamboo Food Pavilion','food',[(691,926),(760,972),(810,990),(846,987),(932,961),(947,989),(855,1019),(810,1027),(758,1003),(691,955)],'building')
# Surf's Up: twin sheets, correctly set below the food pavilion, with its separate bamboo spectator roof.
for lane in [-1,1]:
 def sheet(lane=lane):
  x=lane*3.7;v=[]
  for i in range(31):
   t=i/30
   for j in range(9):v.append((x-3.35+j*.8375,-8+t*16,.3+2.6*math.sin(t*math.pi/2)**3))
  add(v,[(i*9+j,i*9+j+1,(i+1)*9+j+1,(i+1)*9+j) for i in range(30) for j in range(8)],'water','surf','water')
  for dx in [-3.5,3.5]:pipe([(x+dx,-8,.45),(x+dx,0,1.1),(x+dx,8,3)],.18,'cream','surf','rides',8,8)
  for k in range(9):
   t=k/9;pipe([(x-3.2,-8+t*16,.32+2.6*math.sin(t*math.pi/2)**3),(x+3.2,-8+t*16,.32+2.6*math.sin(t*math.pi/2)**3)],.025,'foam','surf','water',5,1)
 placed(905,1080,-34,sheet)
building('surf-bar','Surf’s Up bamboo spectator bar',944,1090,52,33,-35,3.5,11,'surf','thatch',False)
feat('double-flowrider','Twin FlowRider sheets','surf',[(884,1053),(923,1073),(914,1108),(872,1083)],'surf simulator')
# Eastern guest buildings occupy their observed long footprints.
building('changing-hall','Lockers, changing rooms and toilets',1102,812,41,137,-15,4.1,7,'changing','wood')
building('arrival-hall','Arrival and ticketing hall',1080,1077,47,118,21,4.1,10,'entry','thatch')
# A-frame gateway faces the road from the actual arrival hall, rather than a detached oversized pavilion.
placed(1100,1062,-68,lambda:roof(0,0,15,11,3.6,13.5,'entry','thatch'))
xx,yy,_=P(1111,1062);text('AQUAVERSE',(xx,yy,6),1.4,'flume_white','entry',rot=(math.pi/2,0,math.pi/2))
building('welcome-office','Welcome centre and first aid',1043,1027,30,24,19,3.1,5,'entry','wood')
building('guest-store','Guest store and service counters',1056,991,69,16,-56,3,4.5,'entry','wood')
# Hollywood Square octagonal canopy and paved performance space.
poly([(961,1008),(1010,998),(1037,1026),(1020,1060),(975,1069),(949,1040)],-.42,'wet_deck','square')
def octacanopy():
 r=10;N=8;v=[(0,0,7)]+[(r*math.cos(i*math.tau/N),r*math.sin(i*math.tau/N),3.2) for i in range(N)];add(v,[(0,i+1,(i+1)%N+1) for i in range(N)],'fabric_white','square')
 for i in range(N):
  x,y=r*math.cos(i*math.tau/N),r*math.sin(i*math.tau/N);beam((x,y,0),(x,y,3.2),.08,'steel_white','square');beam((x,y,3.2),(0,0,7),.06,'steel_white','square')
placed(994,1033,22,octacanopy);feat('hollywood-square','Hollywood Square canopy','square',[(968,1010),(1020,1058)],'canopy')
# Bumper-car pavilion beside the family pool. Newer map confirms this side of the park.
def tensile(r=15,z='bumper'):
 N=48;v=[]
 for j in range(N):
  a=j*math.tau/N;rad=r*(1+.08*math.cos(a*8));v.append((rad*math.cos(a),rad*math.sin(a),4.2+.7*math.cos(a*8)))
 v.append((0,0,10));add(v,[(N,j,(j+1)%N) for j in range(N)],'fabric_white',z)
 for j in range(0,N,6):
  p=v[j];beam((p[0],p[1],0),p,.08,'steel_white',z);beam(p,(0,0,10),.055,'steel_white',z)
 box((0,0,-.25),(r*1.65,r*1.65,.25),'steel_dark',z)
placed(1153,936,0,tensile)
for i in range(6):
 x,y,_=P(1130+i%3*16,920+i//3*20);sphere((x,y,.5),(1.25,1.6,.55),['flume_white','flume_cyan','flume_green'][i%3],'bumper','rides');sphere((x,y,1),(.8,1,.45),'flume_black','bumper','rides')
feat('bumper-pavilion','Frozen Empire covered pavilion','bumper',[(1104,887),(1205,988)],'building','pavilion footprint observed; function reconciled with newer operator map')
# Road-side connected canopy has its real long, angled footprint, including the larger northern marquee.
placed(1080,1174,0,lambda:tensile(15,'carnival'))
canopyline=smooth(pp([(1082,1197),(1066,1254),(1038,1320),(1003,1393),(986,1435)]),8)
for i in range(0,len(canopyline)-1,2):
 A=canopyline[i];C=canopyline[min(i+2,len(canopyline)-1)];D=C-A;n=Vector((-D.y,D.x,0)).normalized();v=[tuple(A+n*9+Vector((0,0,3.4))),tuple(A-n*9+Vector((0,0,3.4))),tuple(C+n*9+Vector((0,0,3.4))),tuple(C-n*9+Vector((0,0,3.4))),tuple((A+C)*.5+Vector((0,0,7.5)))];add(v,[(0,1,4),(1,3,4),(3,2,4),(2,0,4)],'fabric_white','carnival')
 for sg in [-1,1]:
  q=A+n*sg*8.7;beam((q.x,q.y,0),(q.x,q.y,3.4),.07,'steel_white','carnival')
for i,p in enumerate(canopyline[::3]):
 box((p.x,p.y,1),(3.8,2.2,2),'flume_red' if i%3==0 else 'wood','carnival');box((p.x,p.y-.2,2.4),(3.8,.15,.45),'cream','carnival')
feat('frontage-canopy','Connected frontage canopy and stalls','carnival',[(1103,1163),(1088,1250),(1056,1334),(1007,1451),(943,1442),(1004,1308),(1046,1191)],'canopy')
# Onsen wing and service facilities at the western end of the developed footprint.
onsenpx=[(437,744),(468,731),(500,744),(505,774),(490,794),(489,816),(471,837),(448,829),(437,809),(441,788)]
pool('onsen-pool','Relaxation-pool wing',onsenpx,'onsen');xx,yy,_=P(478,742);polygon(oval(xx,yy,5,5),-.12,'water','onsen','water')
for px,py,r in [(475,741,4.7),(495,760,3.5),(485,779,3.0)]:
 x,y,_=P(px,py);pipe([(a,b,.0) for a,b in oval(x,y,r,r)],.24,'cream','onsen','paths',8,2)
building('spa-room','Spa and sauna pavilion',448,731,45,27,0,3,5.4,'onsen')
building('onsen-service','Relaxation-wing guest facilities',458,879,73,22,0,3,4.5,'onsen','wood')
for id,name,cx,cy,w,d,a,z in [('west-pump-left','West plant, green roof',632,1277,45,104,15,'backstage'),('west-pump-right','West service hall, blue roof',676,1289,45,104,15,'backstage'),('west-store','Western storage building',673,1233,57,34,15,'backstage'),('north-service','Northern service room',933,772,28,50,28,'backstage'),('kart-office','Kart track office',638,912,46,19,15,'kart'),('kart-pits','Kart pits and check-in',705,814,28,86,23,'kart')]:building(id,name,cx,cy,w,d,a,3.6,5.5,z,'steel_green' if id=='west-pump-left' else 'flume_blue' if id=='west-pump-right' else 'wood')
# Track: serpentine footprint and hairpins traced from the western wing.
trackpx=[(573,738),(555,749),(544,779),(554,818),(572,844),(603,859),(626,849),(636,834),(637,812),(622,791),(614,767),(621,744),(641,743),(659,758),(672,779),(668,801),(655,827),(638,863),(609,884),(586,881),(560,862),(543,840),(531,811),(530,780),(539,748),(555,729)]
pathpix(trackpx,7.2,'line',-.45,'kart',True);ribbon([P(*p)[:2] for p in trackpx],6.1,-.33,'asphalt','kart','rides',True)
for surface in json.loads((ROOT/'kart-surfaces86.json').read_text()):
 B[('kart',surface['layer'],surface['material'])]=[[],[],[]]
 add(surface['vertices'],surface['faces'],surface['material'],'kart',surface['layer'])
TP=smooth(pp(trackpx),6,True)
for i,p in enumerate(TP):
 if i%3:continue
 t=(TP[min(i+1,len(TP)-1)]-TP[max(i-1,0)]).normalized();n=Vector((-t.y,t.x,0))
 for sg in [-1,1]:q=p+n*3.5*sg;cyl((q.x,q.y,-.02),.27,.42,'flume_red' if i%2 else 'flume_white','kart','rides',N=10)
for i in range(6):
 p=TP[i*23%len(TP)];x,y=p.x,p.y;box((x,y,.2),(1.1,1.9,.22),'flume_red' if i%2 else 'flume_blue','kart','rides');box((x,y-.2,.55),(.65,.7,.6),'flume_black','kart','rides')
 for dx in [-.7,.7]:
  for dy in [-.65,.65]:sphere((x+dx,y+dy,.2),(.2,.3,.3),'flume_black','kart','rides',12,8)
feat('kart-circuit','Gran Turismo serpentine circuit','kart',trackpx,'circuit')
# Emoji golf retains the individual themed course; the previous plain 3x3 grid is removed.
greens=[[(620,968),(632,960),(652,968),(669,977),(663,988),(638,981)],[(637,985),(658,985),(674,996),(664,1006),(645,1001)],[(621,1001),(636,1005),(649,1015),(644,1029),(627,1024)],[(672,950),(687,952),(705,966),(697,980),(680,971)],[(680,981),(695,985),(710,997),(702,1013),(688,1005)],[(701,950),(721,948),(735,958),(729,972),(711,966)],[(717,980),(734,977),(753,990),(748,1004),(730,999)],[(700,1014),(720,1010),(737,1018),(729,1030),(711,1029)],[(663,1012),(682,1013),(690,1025),(678,1037),(662,1030)]]
for i,pts in enumerate(greens):
 f=poly(pts,-.2,'leaf_light','golf','rides');pipe([(x,y,-.08) for x,y in f],.12,'cream','golf','rides',6,2);cx,cy=center(pts);x,y,_=P(cx,cy);cyl((x+.5,y+.5,-.10),.12,.08,'flume_black','golf','rides');beam((x+.5,y+.5,0),(x+.5,y+.5,1),.022,'steel_white','golf','rides');feat('golf-hole-'+str(i+1),'Emoji Golf hole '+str(i+1),'golf',pts,'golf green')
 # cake, red candy tree, chocolate mound and real loop obstacles of the photographed course.
 if i in [0,3,7]:
  for k in range(3):cyl((x,y,.45+k*.7),1.7-k*.35,.7,'cream','golf','rides',N=28)
  for a in range(7):sphere((x+1.3*math.cos(a*math.tau/7),y+1.3*math.sin(a*math.tau/7),1.05),(.18,.18,.2),'flume_red','golf','rides')
 if i in [1,5]:
  beam((x,y,0),(x,y,4.3),.25,'flume_red','golf','rides')
  for k in range(3):sphere((x+(-1)**k*.8,y,2.3+k*1.1),(1.8,1.2,.4),'flume_red','golf','rides',20,12,.08)
 if i==2:
  for k in range(4):sphere((x+random.uniform(-1,1),y+random.uniform(-.8,.8),.5+k*.7),(1.3,1,1.1),'wood','golf','rides',16,10,.15)
 if i in [4,6]:pipe([(x,y+1.5*math.cos(a*math.tau/48),1.6+1.5*math.sin(a*math.tau/48)) for a in range(49)],.16,'flume_green','golf','rides',10,2)
 if i==8:
  sphere((x,y,1.3),(.8,.8,.8),'flume_yellow','golf','rides',24,16)
  for dx in [-.3,.3]:sphere((x+.73,y+dx,1.4),(.08,.16,.23),'flume_black','golf','rides')
# Themed landmarks missing from the earlier reconstruction.
# Stay Puft has stacked soft limbs, cap, collar and red tie; positioned beside the main slide entry.
x,y,_=P(988,1302)
for dx in [-.9,.9]:
 for h,r in [(1.0,.65),(1.8,.72)]:sphere((x+dx,y,h),(r,.7,.65),'flume_white','ghost','rides',22,14)
for h,r in [(2.5,1.5),(3.4,1.6),(4.3,1.45)]:sphere((x,y,h),(r,.9,.65),'flume_white','ghost','rides',24,16)
sphere((x,y,5.45),(1.35,1,1.15),'flume_white','ghost','rides',28,18)
for sg in [-1,1]:
 for k in range(3):sphere((x+sg*(1.5+k*.48),y,4.05+k*.32),(.55,.6,.55),'flume_white','ghost','rides',20,12)
 sphere((x+sg*.4,y-.93,5.65),(.16,.07,.17),'flume_black','ghost','rides')
cyl((x,y,6.5),1.25,.22,'flume_blue','ghost','rides',N=30);cyl((x,y,6.72),.85,.3,'flume_white','ghost','rides',N=30);pipe([(x-1.2,y-.7,4.7),(x,y-1,4.35),(x+1.2,y-.7,4.7)],.23,'flume_blue','ghost','rides',8,6);add([(x-.35,y-1,4.4),(x+.35,y-1,4.4),(x,y-1.02,3.5)],[(0,1,2)],'flume_red','ghost','rides');feat('stay-puft-statue','Stay Puft entrance landmark','ghost',[(982,1294),(997,1310)],'themed landmark','attraction photographs; local placement inferred within entry area')
# Zombie clown arch beside the racing runout, and Slimer beside the guest route.
x,y,_=P(951,1217);sphere((x,y,5),(2.2,.8,2.8),'cream','zombie','rides',28,18)
for sg in [-1,1]:
 sphere((x+sg*2,y,5.5),(.8,.9,1.5),'flume_red','zombie','rides');sphere((x+sg*.8,y-.8,5.9),(.55,.13,.6),'flume_white','zombie','rides');sphere((x+sg*.8,y-.96,5.9),(.2,.07,.28),'flume_black','zombie','rides')
sphere((x,y-1,5),(.5,.3,.5),'flume_red','zombie','rides');sphere((x,y-.8,3.5),(1.4,.3,1.1),'flume_black','zombie','rides')
for j in range(7):box((x-1.05+j*.35,y-1.1,4.0),(.25,.15,.5),'flume_white','zombie','rides')
x,y,_=P(1015,1140);sphere((x,y,2.5),(1.7,1.3,2.4),'flume_lime','ghost','rides',24,16,.06)
for sg in [-1,1]:sphere((x+sg*.6,y-1.1,3.2),(.4,.15,.5),'flume_white','ghost','rides');sphere((x+sg*.6,y-1.26,3.2),(.18,.07,.25),'flume_black','ghost','rides');sphere((x+sg*1.7,y,2),(.8,.5,.5),'flume_lime','ghost','rides')
sphere((x,y-1.2,2.2),(1,.16,.6),'flume_black','ghost','rides');feat('slimer-landmark','Slimer guest-route landmark','ghost',[(1009,1135),(1021,1145)],'themed landmark','attraction photograph; local placement inferred')

# PALMS: physically pinnate fronds and tapering fibrous trunks, linked mesh instances.
palm_start=set(B)
def make_palm():
 z='palm_asset';trunk=[(0,0,0),(.08,.03,2),(.15,.1,4),(.5,.15,6),(.8,.3,8.5)]
 for i in range(len(trunk)-1):beam(trunk[i],trunk[i+1],.22*(1-i*.08),'palm_bark',z,'landscape',12)
 for k in range(20):cyl((k*.025,k*.009,k*.42+.3),.24-k*.003,.065,'wood',z,'landscape',N=12)
 for f in range(12):
  a=f*math.tau/12;length=4.5+random.random();base=Vector((.8,.3,8.5));verts=[];faces=[]
  # each feather has paired tapering curved leaflets along its rachis
  rach=[]
  for j in range(25):
   t=j/24;pp=base+Vector((math.cos(a)*length*t,math.sin(a)*length*t,2.6*math.sin(t*math.pi*.85)-t*3.3));rach.append(tuple(pp))
  pipe(rach,.035,'leaf_light',z,'landscape',5,2)
  for j in range(2,24):
   t=j/24;pp=Vector(rach[j]);width=.9*math.sin(math.pi*t)**.7;side=Vector((-math.sin(a),math.cos(a),-.28));forward=Vector((math.cos(a),math.sin(a),-.6))
   for sg in [-1,1]:
    end=pp+side*sg*width+forward*.38;mid=(pp+end)*.5+Vector((0,0,.1));vv=[tuple(pp-forward*.04),tuple(mid-forward*.07),tuple(end),tuple(mid+forward*.07),tuple(pp+forward*.04)];add(vv,[(0,1,2,3,4)],'leaf' if (f+j)%3 else 'leaf_light',z,'landscape')
 for i in range(5):sphere((.75+random.uniform(-.3,.3),.3+random.uniform(-.3,.3),8.3),(0.2,.2,.3),'wood',z,'landscape',10,7)
make_palm()

def chair(x,y,angle=0,z='wave'):
 def pt(a,b,h):return(x+a*math.cos(angle)-b*math.sin(angle),y+a*math.sin(angle)+b*math.cos(angle),h)
 for side in [-.35,.35]:
  for p,q in [((side,-.9,.15),(side,.5,.5)),((side,.5,.5),(side,.95,1.12))]:beam(pt(*p),pt(*q),.035,'steel_white',z)
  for yy in [-.65,.45]:beam(pt(side,yy,.02),pt(side,yy,.45),.035,'steel_white',z)
 for i in range(10):
  yy=-.85+i*.15;beam(pt(-.37,yy,.45),pt(.37,yy,.45),.045,'fabric_white',z)
 for i in range(5):
  t=i/5;beam(pt(-.37,.5+t*.5,.5+t*.65),pt(.37,.5+t*.5,.5+t*.65),.05,'fabric_white',z)
def umbrella(x,y,z='wave',r=2):
 beam((x,y,0),(x,y,2.9),.035,'steel_white',z)
 # eight panels with alternating yellow and white stripes and scalloped corners
 for j in range(8):
  a=j*math.tau/8;b=(j+1)*math.tau/8;v=[(x,y,3.15),(x+r*math.cos(a),y+r*math.sin(a),2.55),(x+r*math.cos(b),y+r*math.sin(b),2.55)];add(v,[(0,1,2)],'fabric_yellow' if j%2 else 'fabric_white',z)
  beam((x,y,3.1),(x+r*math.cos(a),y+r*math.sin(a),2.52),.018,'steel_white',z)

# Furniture follows the actual cabana rows and deck edges. No generic grid is scattered over the park.
for px,py in [(711,803),(705,825),(700,846),(693,866),(687,884),(680,905),(839,802),(853,803),(867,807),(881,815),(895,823)]:
 x,y,_=P(px,py);roof(x,y,3.3,3.4,2.5,4.1,'wave','fabric_yellow');box((x,y,.45),(2.6,2.2,.6),'cushion','wave')
for px,py in [(782,973),(797,978),(813,983),(828,978),(844,978),(861,967),(876,963)]:
 x,y,_=P(px,py);umbrella(x,y,'wave',1.5);chair(x-1,y-1,math.pi/2);chair(x+1,y-1,math.pi/2)
for px,py in [(1059,931),(1050,943),(1041,953),(1034,968),(1068,919),(1076,906),(1075,884),(1022,784),(1003,779)]:
 x,y,_=P(px,py);umbrella(x,y,'hotel',1.65);chair(x-1,y-1,z='hotel');chair(x+1,y-1,z='hotel')
for px,py in [(711,1420),(734,1420),(965,750),(908,804)]:
 x,y,_=P(px,py);platform(x,y,1.6,1.6,2,'wave');roof(x,y,2.4,2.4,3.5,4,'wave','fabric_yellow')
for px,py,a in [(775,1089,0),(807,1239,-35),(752,1393,90)]:
 placed(px,py,a,lambda:(box((0,0,.45),(7,2.8,.3),'wood','river'),railing((-3.5,-1.4,.6),(3.5,-1.4,.6),.9,'river','bamboo'),railing((-3.5,1.4,.6),(3.5,1.4,.6),.9,'river','bamboo')))
 feat('bridge-'+str(px),'River pedestrian bridge','river',[(px-8,py-8),(px+8,py+8)],'bridge')
def inside(x,y,poly):
 odd=False;j=len(poly)-1
 for i,(a,b) in enumerate(poly):
  c,d=poly[j]
  if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:odd=not odd
  j=i
 return odd

# Park-size planting islands trace the pockets visible in the aerial. Roof, water and parking surfaces stay clear.
planting=[[(742,1085),(761,1105),(758,1163),(749,1215),(730,1269),(710,1292),(704,1270),(725,1214),(729,1156)],[(805,1122),(830,1140),(848,1175),(840,1193),(817,1180),(796,1156)],[(808,1224),(821,1240),(801,1273),(789,1314),(802,1351),(815,1384),(804,1391),(785,1355),(775,1307),(790,1261)],[(918,1174),(958,1207),(988,1216),(995,1253),(1011,1274),(1008,1291),(980,1288),(961,1253)],[(916,1401),(962,1393),(974,1423),(948,1441),(908,1435)],[(720,1367),(735,1378),(771,1387),(785,1404),(761,1412),(729,1403),(714,1384)],[(946,760),(979,771),(976,810),(949,830),(933,815)],[(869,787),(921,771),(944,786),(926,817),(904,832),(880,817)],[(1033,760),(1068,747),(1082,787),(1074,823),(1054,817)],[(646,944),(671,937),(703,947),(702,964),(669,977)],[(956,1061),(981,1074),(987,1094),(971,1106),(943,1109)],[(967,1307),(997,1299),(1002,1332),(985,1360),(977,1382),(961,1389)]]
for pts in planting:
 shape=patch(pts)
 minx,maxx=min(p[0] for p in pts),max(p[0] for p in pts);miny,maxy=min(p[1] for p in pts),max(p[1] for p in pts)
 for i in range(max(15,int((maxx-minx)*(maxy-miny)/40))):
  px=random.uniform(minx,maxx);py=random.uniform(miny,maxy);x,y,_=P(px,py)
  if not inside(x,y,shape):continue
  sphere((x,y,.15),(random.uniform(.35,.8),random.uniform(.35,.8),random.uniform(.35,.7)),'leaf_dark' if i%3 else 'leaf','landscape','landscape',10,6,.12)
# Palms: observed broad planting bands, deliberately not an imaginary forest around the whole site.
palm_positions=[]
for pts in planting:
 shape=[P(*p)[:2] for p in pts];xs=[p[0] for p in shape];ys=[p[1] for p in shape]
 for j in range(max(3,int((max(xs)-min(xs))*(max(ys)-min(ys))/45))):
  x=random.uniform(min(xs),max(xs));y=random.uniform(min(ys),max(ys))
  if inside(x,y,shape):palm_positions.append((x,y,random.uniform(.72,1.12),random.random()*math.tau))
for px,py in [(430,713),(505,713),(699,712),(685,757),(685,781),(677,805),(671,830),(662,860),(654,889),(1053,982),(1064,961),(1048,1009),(1038,1048),(1144,891),(1169,994),(1112,1016),(1097,1131),(1047,1313),(1019,1399),(750,1426),(866,1446),(997,1431),(704,1027),(721,1033),(902,1038)]:
 x,y,_=P(px,py);palm_positions.append((x,y,random.uniform(.8,1.05),random.random()*math.tau))
# Limited broadleaf canopy groups visible at the boundaries and attraction islands.
tree_positions=[]
for px,py in [(409,699),(481,696),(577,696),(693,696),(835,700),(935,715),(1085,741),(1070,851),(1134,1000),(1034,1125),(1008,1190),(974,1288),(959,1429),(871,1451),(703,1422),(679,1344),(699,1284),(729,1191),(739,1138),(760,1061),(835,1065),(893,1107),(1001,1087),(986,1090),(944,794),(950,775)]:
 x,y,_=P(px,py);tree_positions.append((x,y,random.uniform(.8,1.3),random.random()*math.tau))
# Individual-leaf broadleaf prototype.
beam((0,0,0),(.25,.1,5.8),.28,'palm_bark','tree_asset','landscape',10)
for j in range(12):
 a=j*2.4;tip=Vector((math.cos(a)*random.uniform(2,3.5),math.sin(a)*random.uniform(2,3.5),random.uniform(5.5,8)));start=Vector((.2,0,3+j*.15));beam(start,tip,.08,'wood','tree_asset','landscape',7)
 for k in range(95):
  q=tip+Vector((random.uniform(-1.6,1.6),random.uniform(-1.6,1.6),random.uniform(-1,1.5)));v=Vector((.18,0,random.uniform(-.06,.12)));w=Vector((0,.13,random.uniform(-.07,.1)));add([tuple(q-v),tuple(q+w),tuple(q+v),tuple(q-w)],[(0,1,2,3)],['leaf','leaf_dark','leaf_light'][(j+k)%3],'tree_asset','landscape')
# White pool rings stay strictly inside water boundaries.
for z,shape in [('wave',wavepoly),('hotel',hotelpoly)]:
 xs=[p[0] for p in shape];ys=[p[1] for p in shape]
 for i in range(60 if z=='wave' else 28):
  x=random.uniform(min(xs),max(xs));y=random.uniform(min(ys),max(ys))
  if not inside(x,y,shape):continue
  v=[];N=16;K=8
  for a in range(N):
   A=a*math.tau/N
   for b in range(K):q=b*math.tau/K;rr=.45+.12*math.cos(q);v.append((x+rr*math.cos(A),y+rr*math.sin(A),-.01+.12*math.sin(q)))
  add(v,[(a*K+b,a*K+(b+1)%K,((a+1)%N)*K+(b+1)%K,((a+1)%N)*K+b) for a in range(N) for b in range(K)],'fabric_white',z,'water')
# Geometry assembly; repeated foliage remains instanced in the portable model.
print('ASSEMBLING',len(B),'groups;',len(F),'mapped features',flush=True)
palm_meshes=[];tree_meshes=[]
for (zone_id,layer,material),(verts,faces,uv) in B.items():
 if not verts:continue
 mesh=bpy.data.meshes.new(zone_id+'_'+material);mesh.from_pydata(verts,[],faces);mesh.update();ob=bpy.data.objects.new(zone_id+' / '+material,mesh);bpy.context.collection.objects.link(ob);mesh.materials.append(M[material]);ob['zone']=zone_id;ob['layer']=layer
 for f in mesh.polygons:f.use_smooth=material not in ['concrete','wet_deck','cream','asphalt','line','screen','wood','thatch']
 uvdata=mesh.uv_layers.new(name='UVMap').data
 for loop in mesh.loops:uvdata[loop.index].uv=(uv[loop.vertex_index][0]*.5,uv[loop.vertex_index][1]*.5) if mesh.name.startswith('landscape_lawn') else uv[loop.vertex_index]
 if zone_id=='palm_asset':palm_meshes.append(ob)
 if zone_id=='tree_asset':tree_meshes.append(ob)
for name,positions,meshes in [('Palm',palm_positions,palm_meshes),('Tree',tree_positions,tree_meshes)]:
 for x,y,sc,a in positions:
  for base in meshes:
   ob=bpy.data.objects.new(name+' / '+base.name,base.data);bpy.context.collection.objects.link(ob);ob.location=(x,y,-.45);ob.scale=(sc,sc,sc);ob.rotation_euler.z=a;ob['zone']='landscape';ob['layer']='landscape'
 for base in meshes:bpy.data.objects.remove(base,do_unlink=True)
# Apply physically visible ground tint. Exported material multiplier is restored by fix-materials86.py.
m=M['lawn'];nt=m.node_tree;p=nt.nodes.get('Principled BSDF');old=p.inputs['Base Color'].links[0].from_socket;mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(.28,.72,.23,1);nt.links.new(old,mix.inputs[1]);nt.links.new(mix.outputs[0],p.inputs['Base Color'])
bpy.ops.object.select_all(action='DESELECT')
for ob in bpy.context.scene.objects:
 if ob.type=='FONT':ob.select_set(True)
if bpy.context.selected_objects:bpy.context.view_layer.objects.active=bpy.context.selected_objects[0];bpy.ops.object.convert(target='MESH')
# Preserve the accepted 8.5 lighting and material treatment.
world=bpy.data.worlds.new('Bang Saray daylight');world.use_nodes=True;bpy.context.scene.world=world;nt=world.node_tree;nt.nodes.clear();sky=nt.nodes.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_elevation=math.radians(43);sky.sun_rotation=math.radians(135);sky.altitude=25;sky.air_density=1.1;sky.dust_density=1.6;sky.ozone_density=1;bg=nt.nodes.new('ShaderNodeBackground');bg.inputs['Strength'].default_value=.06;out=nt.nodes.new('ShaderNodeOutputWorld');nt.links.new(sky.outputs[0],bg.inputs[0]);nt.links.new(bg.outputs[0],out.inputs[0])
bpy.ops.object.light_add(type='SUN',location=(-100,-100,200));sun=bpy.context.object;sun.name='Tropical afternoon sun';sun.data.energy=2.8;sun.data.angle=math.radians(2.2);sun.rotation_euler=(math.radians(28),math.radians(-28),math.radians(-35))
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.08;s.cycles.use_denoising=False;s.cycles.max_bounces=4;s.cycles.transmission_bounces=2;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95;s.view_settings.exposure=.1;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.film_transparent=False
bpy.ops.object.camera_add();c=bpy.context.object;c.name='ORBIT park camera';s.camera=c;c.data.lens=43;c.data.clip_end=3000
views=[('whole',(425,-145,300),(-35,10,0),43),('slides',(160,-185,125),(22,-77,8),48),('jumanji',(-80,-230,75),(-15,-96,5),48),('hotel',(180,105,83),(64,72,3),48),('wave',(100,165,100),(-8,83,1),43),('entrance',(213,-19,44),(92,4,5),48),('kart',(-145,175,73),(-81,100,0),48),('golf',(-122,-8,53),(-42,30,0),48),('overhead',(-22,10,620),(-22,10,0),42)]
c.location=views[0][1];c.rotation_euler=(Vector(views[0][2])-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=43
s['version']='8.6';s['accuracy']='Aerial-traced developed footprint; heights, covered routes and post-image changes approximate. Not surveyed or as-built.';s['imagery_date']='2025-03-23';s['imagery_source']='Esri World Imagery / Vantor Vivid Advanced (WV03); 0.31 m source pixels; stated geolocation accuracy 8.47 m.'
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'ORBIT_Aquaverse_Park_8.6.blend'),compress=True);print('MASTER_READY',flush=True)
bpy.ops.export_scene.gltf(filepath=str(ROOT/'ORBIT_Aquaverse_Park_8.6_uncompressed.glb'),export_format='GLB',export_cameras=False,export_lights=False,export_extras=True,export_apply=True,export_texcoords=True,export_normals=True,export_tangents=True,export_materials='EXPORT',export_image_format='JPEG',export_jpeg_quality=86)
meta=dict(version='8.6',title='Aquaverse aerial-traced park reconstruction',zones=Z,features=F,featureCount=len(F),accuracy=s['accuracy'],sourceDate='2025-03-23',sourceResolutionMetres=.31,sourceStatedGeolocationAccuracyMetres=8.47,traceTransform=dict(pixelOrigin=[X0,Y0],metresPerPixel=S,yAxis='image down; Blender north up'),views=[dict(id=n,position=[p[0],p[2],-p[1]],target=[t[0],t[2],-t[1]],lens=l,image='models/renders86/'+n+'.jpg') for n,p,t,l in views])
for feature in F:
 if feature['id'] in ['onsen-pool', 'spa-room', 'onsen-service', 'welcome-office', 'guest-store', 'changing-hall', 'arrival-hall', 'west-pump-left', 'west-pump-right', 'west-store', 'north-service', 'kart-office', 'kart-pits']:feature['basis']='Visible footprint traced; facility use reconciled or inferred from the park map; height approximate.'
(ROOT/'park86-meta.json').write_text(json.dumps(meta,separators=(',',':')))
(ROOT/'park86-inventory.json').write_text(json.dumps(dict(features=F,basis=s['accuracy'],sourceDate='2025-03-23'),indent=2))
print('EXPORTED',len(F),len(s.objects),flush=True)

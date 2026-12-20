import bpy,math,random,json,os,time
from pathlib import Path
from mathutils import Vector
random.seed(87)
ROOT=Path(__file__).resolve().parent;BASE=ROOT.parent;TEX=ROOT/'textures';OUT=ROOT/'renders87';OUT.mkdir(exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for x in list(bpy.data.materials):bpy.data.materials.remove(x)
M={};B={};Z=[]
def mat(name,color,rough=.45,metal=0,texture=None,normal=None,scale=1,trans=0):
 color=tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in color);m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;nt=m.node_tree;p=nt.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 if 'Coat Weight' in p.inputs:p.inputs['Coat Weight'].default_value=.35 if 'flume' in name else 0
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

mat('snake_scale',(.29,.34,.18),.48);mat('hippo_skin',(.12,.20,.26),.38);mat('mouth',(.46,.17,.20),.53);mat('fabric_red',(.70,.025,.045),.96);mat('fabric_blue',(.03,.31,.64),.9);mat('fabric_orange',(.95,.41,.12),.9);mat('terracotta',(.68,.34,.20),.95);mat('pool_dark',(.02,.25,.37),.25);mat('mummy',(.73,.64,.40),.9)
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
 f=poly(points,-depth,'pool_tiles',z,'water');poly(points,-.105,'water',z,'water');pipe([(x,y,-.06) for x,y in f],.15,'cream',z,'paths',7,2);feat(id,name,z,points,'pool');return f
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

# Transylvania's individual towers, colourful frames, stair flights, overhead tipping buckets and character finials.
playnodes=[(960,854,7.8),(980,840,8.5),(1001,853,9.1),(1013,880,7.6),(1001,908,6.6),(978,923,7.4),(956,902,6.4)]
column_colors=['flume_pink','flume_lime','flume_cyan','flume_orange','flume_green','flume_purple','flume_blue']
for i,(x,y,h) in enumerate(playnodes):
 def make(i=i,h=h):
  c=column_colors[i]
  for a in [-1.45,1.45]:
   for b in [-1.45,1.45]:beam((a,b,-.3),(a,b,h+1.8),.10,c,'hotel','rides')
  platform(0,0,3.25,3.25,h,'hotel')
  # Bright safety panels, mesh frames and little access ladders, instead of repeated pitched roofs.
  for sg in [-1,1]:
   box((sg*1.64,0,h+.55),(.08,2.6,.9),c,'hotel','rides')
   for yy in [-1.2,1.2]:beam((sg*1.6,yy,h+.05),(sg*1.6,yy,h+1.3),.045,'steel_white','hotel','rides')
  for k in range(12):beam((-.6,-2.1,h*k/12),(.6,-2.1,h*k/12),.045,c,'hotel','rides')
  for xx in [-.6,.6]:beam((xx,-2.1,0),(xx,-2.1,h),.055,c,'hotel','rides')
  if i in [1,5]:
   # Open green tipping bucket with black sunglasses/monster eyes, handle and dark hollow interior.
   cyl((0,0,h+2.5),1.05,1.8,'flume_lime','hotel','rides',rt=1.4,N=28)
   cyl((0,0,h+3.41),1.32,.04,'flume_black','hotel','rides',N=28)
   pipe([(-1.2,0,h+3.4),(-1.2,0,h+4.3),(0,0,h+4.7),(1.2,0,h+4.3),(1.2,0,h+3.4)],.10,'steel_dark','hotel','rides',8,8)
   beam((-1.7,0,h+2.7),(1.7,0,h+2.7),.09,'steel_blue','hotel','rides')
   for dx in [-.45,.45]:sphere((dx,-1.16,h+2.9),(.42,.12,.28),'flume_black','hotel','rides')
  else:
   # Distinct photo-visible character heads and crenellated mini panels.
   head=['flume_blue','flume_lime','flume_orange','flume_lime','flume_purple','flume_lime','flume_white'][i]
   sphere((0,0,h+2.5),(.85,.7,.85),head,'hotel','rides',22,14)
   for dx in [-.3,.3]:sphere((dx,-.65,h+2.65),(.25,.10,.27),'flume_white','hotel','rides');sphere((dx,-.74,h+2.66),(.11,.045,.14),'flume_black','hotel','rides')
   for sg in [-1,1]:beam((sg*.58,0,h+3),(sg*.9,.1,h+3.7),.10,head,'hotel','rides')
 placed(x,y,0,make)
for (ax,ay,ah),(bx,by,bh) in zip(playnodes,playnodes[1:]+playnodes[:1]):
 A=Vector(P(ax,ay,ah));C=Vector(P(bx,by,bh));n=(C-A).cross(Vector((0,0,1))).normalized()*.62;add([tuple(A+n),tuple(A-n),tuple(C-n),tuple(C+n)],[(0,1,2,3)],'steel_blue','hotel','rides')
 for sg in [-1,1]:railing(A+n*sg,C+n*sg,1,'hotel',column_colors[int(ax)%7])
 for j in range(1,12):
  aa=A+(C-A)*(j/12);beam(aa-n,aa+n,.045,'steel_white','hotel','rides')
# Pink open spiral: three descending levels with the extended runout in the photograph.
for i,(cx,cy,sx,sy,h,turns,colors,closed_) in enumerate([(1040,861,1002,854,9.1,1.35,['flume_cyan','flume_white'],False),(953,865,979,841,8.5,1.25,['flume_black','flume_white'],True),(967,937,978,921,9.4,2.85,['flume_pink','flume_purple'],False)]):
 pts=[(sx,sy,h)]
 for k in range(49):
  a=k*math.tau*turns/48;pts.append((cx+15*math.cos(a),cy+15*math.sin(a),h-(h-1)*k/48))
 pts.extend([(cx+22,cy+8,.7),(cx+28,cy+11,.5)])
 ride('hotel-helix-'+str(i+1),'Transylvania '+['cyan spiral','black-and-white enclosed spiral','three-level pink spiral'][i],pts,.63,colors,'hotel',closed_)
family=[[(1012,879,7.6),(1038,889,6),(1040,908,4.3),(1020,930,1.8),(997,944,.5)],[(1008,879,7.6),(1034,893,6),(1035,914,4),(1013,935,1.5),(990,947,.5)],[(1000,908,6.6),(1020,919,4.5),(1021,941,1.8),(1004,956,.5)],[(978,924,7.4),(982,941,4),(970,951,1),(951,950,.5)],[(958,902,6.4),(935,911,4.5),(941,929,1.5),(951,933,.5)],[(959,854,7.8),(937,848,4.5),(927,865,1.8),(931,887,.5)]]
for i,pts in enumerate(family):ride('hotel-family-'+str(i+1),'Transylvania family chute '+str(i+1),pts,.57,[['flume_cyan','flume_white'],['flume_cyan','flume_white'],['flume_orange','flume_yellow'],['flume_green'],['flume_pink'],['flume_blue','flume_cyan']][i],'hotel',i==3)
# Photo-visible water-play parts: arches, overhead pipes, squirters, wheels and tipping pails.
for i,(px,py) in enumerate([(938,875),(940,890),(948,916),(961,940),(986,955),(1012,940),(1039,916),(1050,890),(1048,863),(1023,833),(981,805),(951,833)]):
 x,y,_=P(px,py);c=column_colors[i%7]
 if i%3==0:
  pipe([(x-1.2,y,0),(x-1.2,y,2.7),(x,y,3.3),(x+1.2,y,2.7),(x+1.2,y,0)],.09,c,'hotel','rides',8,8)
  for k in range(5):beam((x-.8+k*.4,y,2.9),(x-.8+k*.4,y,2.55),.025,'steel_white','hotel','rides')
 elif i%3==1:
  beam((x,y,0),(x,y,1.1),.12,c,'hotel','rides');pipe([(x,y,1.1),(x+.3,y,1.6),(x+.8,y,1.5)],.12,c,'hotel','rides',8,6)
  cyl((x,y,1.5),.22,.1,'flume_red','hotel','rides',N=12)
 else:
  beam((x,y,0),(x,y,3.4),.085,c,'hotel','rides')
  for sg in [-1,1]:
   beam((x,y,3.1),(x+sg*.7,y,3.1),.07,c,'hotel','rides');cyl((x+sg*.7,y,2.9),.26,.55,'flume_yellow','hotel','rides',rt=.4,N=16)
 feat('hotel-water-play-'+str(i+1),'Water-play '+['arch','cannon','tipping pails'][i%3]+' '+str(i+1),'hotel',[(px,py)],'water-play fitting','Fitting type visible in the Transylvania photographs; individual position approximated within the visible play-pool edge.')
# Blue octopus gateway, pink suction-cup tentacles and the actual raised sign across the entry.
x,y,_=P(1017,975)
for sg in [-1,1]:
 sphere((x+sg*.9,y,4.5),(1.0,.65,1.65),'flume_blue','hotel','rides',28,18)
 sphere((x+sg*.9,y-.56,4.45),(.8,.18,1.12),'flume_white','hotel','rides',28,18);sphere((x+sg*.85,y-.75,4.27),(.35,.1,.5),'flume_black','hotel','rides',24,16)
 pipe([(x+sg*.8,y,3.6),(x+sg*2.5,y,3),(x+sg*3.8,y,1.7),(x+sg*3.3,y,.2)],.47,'flume_blue','hotel','rides',16,12)
 pipe([(x+sg*.85,y-.25,3.5),(x+sg*2.4,y-.3,2.8),(x+sg*3.6,y-.35,1.6),(x+sg*3.2,y-.35,.3)],.29,'flume_pink','hotel','rides',12,12)
 for k in range(7):sphere((x+sg*(1.6+k*.27),y-.64,3.1-k*.39),(.16,.08,.18),'flume_purple','hotel','rides',12,8)
box((x,y-.54,3.4),(7.5,.25,.68),'steel_dark','hotel','rides');text('HOTEL TRANSYLVANIA',(x,y-.72,3.25),.50,'sign_gold','hotel')
feat('hotel-octopus-gateway','Octopus gateway and raised Hotel Transylvania sign','hotel',[(1005,968),(1029,985)],'themed landmark','Gateway shape, blue outer skin, pink suckers and sign placement observed in the front-facing photograph.')
# Tinkles dog statue: open mouth, teeth, tongue, paws and muzzle, rather than an omitted entrance landmark.
def dog():
 sphere((0,0,1.3),(1.15,.9,1.35),'flume_black','hotel','rides',28,18)
 sphere((0,0,2.7),(1.4,.95,1.35),'flume_blue','hotel','rides',28,18)
 for sg in [-1,1]:
  sphere((sg*1.1,.1,2.6),(.45,.45,1.15),'flume_black','hotel','rides')
  sphere((sg*.7,-.74,3.3),(.5,.18,.45),'flume_white','hotel','rides');sphere((sg*.63,-.92,3.3),(.23,.08,.29),'flume_black','hotel','rides')
  sphere((sg*.85,-.2,.4),(.5,.7,.35),'flume_black','hotel','rides')
 sphere((0,-.82,2.1),(1.07,.3,1.0),'flume_pink','hotel','rides',28,18);sphere((0,-1.1,2.12),(.93,.14,.8),'flume_black','hotel','rides',28,18)
 for j in range(9):
  a=.15+j*math.pi/8.8;sphere((.8*math.cos(a),-1.24,2.2+.58*math.sin(a)),(.10,.07,.19),'flume_white','hotel','rides',12,8)
 sphere((0,-1.16,1.35),(.39,.17,.86),'flume_red','hotel','rides',24,16);sphere((0,-1.1,3.0),(.4,.3,.28),'flume_black','hotel','rides')
placed(1000,990,-20,dog);feat('tinkles-dog','Tinkles grinning dog and photo area','hotel',[(995,985),(1006,995)],'themed landmark','Visible dog statue at the photographed pool entrance; dimensions estimated from adjacent loungers.')
# Mummy and small character pedestals to the opposite side of the gateway.
x,y,_=P(1038,973)
for k in range(12):
 h=.3+k*.2;cyl((x,y,h),.55+.2*math.sin(k*math.pi/12),.23,'mummy','hotel','rides',N=20)
for sg in [-1,1]:
 beam((x+sg*.5,y,1.8),(x+sg*1.1,y,2.2),.18,'mummy','hotel','rides');sphere((x+sg*.22,y-.55,2.45),(.17,.1,.12),'flume_white','hotel','rides')
for px,py,c in [(1007,990,'flume_pink'),(1013,989,'flume_purple'),(1026,985,'flume_red')]:
 xx,yy,_=P(px,py);cyl((xx,yy,.15),.5,.25,'cream','hotel','rides',N=20);beam((xx,yy,.3),(xx,yy,1.2),.2,c,'hotel','rides');sphere((xx,yy,1.65),(.37,.3,.45),'cream','hotel','rides')
feat('hotel-character-plinths','Mummy and character photo plinths','hotel',[(1007,990),(1038,973)],'themed landmark','Group and plinth types observed in the pool-entry photograph; small figure likenesses simplified.')
feat('hotel-play-system','Seven linked play towers, nine chutes and water fittings','hotel',[(945,836),(1056,843),(1042,957),(940,947)],'play structure','Tower, slide and feature types checked in the front-facing photographs and aerial footprint; hidden fittings not asserted.')
# River trace follows the southern island; it does not surround an invented rectangular park.
riverpx=[(764,1084),(781,1066),(811,1075),(855,1103),(899,1133),(940,1170),(964,1197),(969,1215),(945,1210),(905,1175),(864,1142),(830,1119),(802,1104),(789,1122),(794,1153),(811,1179),(841,1203),(841,1223),(827,1251),(811,1278),(805,1304),(812,1336),(824,1367),(829,1390),(817,1410),(793,1418),(753,1406),(726,1397),(712,1381),(708,1357),(715,1323),(724,1290),(739,1250),(747,1214),(751,1173),(753,1130),(756,1105)]
pathpix(riverpx,6.8,'pool_coping',-.35,'river',True);ribbon([P(*q)[:2] for q in riverpx],5.2,-.14,'water','river','water',True);feat('lazy-river','Swallow Falls River centreline','river',riverpx,'channel','visible water corridor traced; covered portions inferred')

# Photographic slide plan, traced from the 1820 x 1024 overhead press photograph.
# Registration uses eight image/height controls and the satellite footprint. It is an approximate
# camera registration (RMS 13.2 source overview pixels), NOT a surveyed reconstruction.
# Preserve the photograph coordinates so future corrections edit observations rather than generated shapes.
DRONE=[[.0261806748,-.235042257],[.218430334,.0828931509],[1.11513333,1.42791479],[723.948706,1411.26443]]
def dp(x,y,h):
 return (DRONE[0][0]*x+DRONE[1][0]*y+DRONE[2][0]*h+DRONE[3][0],DRONE[0][1]*x+DRONE[1][1]*y+DRONE[2][1]*h+DRONE[3][1],h)
def photo_ride(id,name,points,r,colors,z,closed=True):
 pts=[dp(*q) for q in points];ride(id,name,pts,r,colors,z,closed)
 F[-1]['photoPixels']=[list(q) for q in points];F[-1]['reference']='overhead-slide-photograph';F[-1]['basis']='Visible route traced in overhead photograph and registered to the site; height profile reconstructed from oblique photographs.'
# Landing basins and drainage channels visible in the reference, including their separate walk edges.
pool('jumanji-landing','Jumanji three-chute landing basin',[(767,1231),(797,1231),(817,1252),(810,1298),(784,1306),(760,1281)],'jumanji')
pool('ghost-landing','Southern raft reception and channel',[(779,1384),(819,1387),(847,1402),(836,1421),(800,1423),(777,1407)],'ghost')
# All large rides share the central platform corridor; northern mat-race runouts have no invented launch tower.
for x,y,w,d,h in [(770,780,11,9,24),(815,743,10,9,23),(1025,655,9,8,22)]:
 px,py,_=dp(x,y,h);placed(px,py,-43,lambda w=w,d=d,h=h:tower(0,0,w,d,h,'ghost'))
launch_line=[dp(770,780,23),dp(815,743,23),dp(1025,655,22)]
for A,C in zip(launch_line,launch_line[1:]):
 ax,ay,ah=P(*A);cx,cy,ch=P(*C);D=Vector((cx-ax,cy-ay,ch-ah));n=Vector((-D.y,D.x,0)).normalized()*1.7;aa=Vector((ax,ay,ah));cc=Vector((cx,cy,ch));add([tuple(aa+n),tuple(aa-n),tuple(cc-n),tuple(cc+n)],[(0,1,2,3)],'steel_blue','ghost','rides')
 for sg in [-1,1]:railing(aa+n*sg,cc+n*sg,1.1,'ghost')
feat('ghost-launch','Connected multi-level launch decks and switchback stairs','ghost',[q[:2] for q in launch_line],'tower','Connected platform corridor matched to visible flume mouths; deck height profiles reconstructed from oblique photographs.')
# Distinct wide white/cyan/blue Proton Stream figure-eight route. Closed flume sections have bolted seams.
proton=[(770,780,24),(724,726,23),(681,644,22),(690,581,21),(723,553,20),(712,513,19.5),(664,488,19),(611,494,18.5),(568,537,18),(547,610,17),(529,689,16),(493,731,15),(446,736,14),(407,707,13),(397,657,12),(422,610,11),(473,593,10),(535,608,9),(600,611,8),(647,577,7.5),(670,526,7),(669,461,6.5),(637,400,6),(594,373,5.5),(542,375,5),(495,403,4.5),(462,452,4),(464,502,3.5),(486,538,3),(450,569,2.7),(389,607,2.6),(339,666,2.5),(312,718,2.4)]
photo_ride('proton-stream','Proton Stream wide figure-eight flume',proton,1.23,['flume_white','flume_white','flume_cyan','flume_white','flume_blue'],'ghost')
# Yellow raft channel: two observed teardrop hairpins, with translucent covered strips.
yellow=[(840,704,23),(858,645,22),(867,590,21),(855,545,20),(864,510,19),(895,487,18),(926,488,17),(953,515,16),(961,550,15),(945,585,14),(922,609,13),(911,638,12),(931,674,11),(972,701,10),(1013,702,9),(1040,682,8),(1045,651,7),(1018,624,6),(986,615,5),(955,631,4),(918,669,3),(890,694,1.2)]
photo_ride('yellow-raft','Yellow raft double hairpin',yellow,1.10,['flume_yellow'],'ghost',False)
# A three-pod water coaster with raised and descending runs; 8.7 omitted the northern pod and most of this corridor.
coaster=[(815,743,23),(745,767,22),(690,786,20),(657,767,18),(657,726,17),(686,692,16),(734,680,15),(782,686,14),(814,658,13),(831,612,12),(824,565,11),(796,541,10),(823,531,10),(861,561,12),(913,625,14),(984,712,16),(1030,790,11),(1080,850,8),(1060,912,5),(1021,965,4),(986,981,3.6),(961,953,3.3),(975,912,3),(1026,854,2.8),(1090,769,5),(1150,663,9),(1208,550,13),(1243,433,17),(1270,300,19),(1298,241,16),(1339,180,12),(1384,132,7),(1417,114,1)]
photo_ride('ghost-trap','Ghost Trap Adventure three-pod coaster',coaster,.78,['flume_white','flume_black','flume_white','flume_white','flume_yellow'],'ghost',False)
# Third pod and the separate visible approach behind the large tube.
photo_ride('ghost-trap-south-approach','Ghost Trap southern pod approach',[(815,744,23),(748,695,22),(677,650,20),(599,600,18),(540,538,17),(505,465,16),(500,400,15),(520,363,11),(560,348,8),(603,368,5),(642,416,3)],.77,['flume_white','flume_black','flume_white','flume_yellow'],'ghost',False)
def pod_at(px,py,h,angle=0):
 def pod():
  r=3.05;N=48;v=[]
  for xx in [-2.7,2.7]:
   for j in range(N):a=j*math.tau/N;v.append((xx,r*math.cos(a),r*math.sin(a)))
  add(v,[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)],'flume_red','ghost','rides')
  for a in [k*math.tau/12 for k in range(12)]:beam((-2.7,r*math.cos(a),r*math.sin(a)),(2.7,r*math.cos(a),r*math.sin(a)),.035,'steel_red','ghost','rides')
  for xx in [-2.73,2.73]:
   add([(xx,0,0)]+[(xx,r*.98*math.cos(j*math.tau/N),r*.98*math.sin(j*math.tau/N)) for j in range(N)],[tuple(range(N+1))],'flume_black','ghost','rides')
   pipe([(xx,1.9*math.cos(j*math.tau/48),1.9*math.sin(j*math.tau/48)) for j in range(49)],.23,'flume_red','ghost','rides',8,2)
   sg=1 if xx>0 else -1;sphere((xx+sg*.04,0,.45),(.10,.9,1.35),'flume_white','ghost','rides',24,14)
   for side in [-1,1]:sphere((xx+sg*.06,side*.85,-.3),(.1,.7,.35),'flume_white','ghost','rides')
   beam((xx+sg*.11,-1.4,-1.4),(xx+sg*.11,1.4,1.4),.25,'flume_red','ghost','rides')
 counts={k:len(v[0]) for k,v in B.items()};placed(px,py,angle,pod)
 for k,v in B.items():
  for j in range(counts.get(k,0),len(v[0])):x,y,z=v[0][j];v[0][j]=(x,y,z+h)
 xx,yy,_=P(px,py)
 for a in [-2,2]:beam((xx+a,yy,0),(xx+a,yy,h-2),.18,'steel_red','ghost','rides')
for i,(x,y,h) in enumerate([(1080,850,8),(1270,300,19),(500,400,15)]):
 px,py,_=dp(x,y,h);pod_at(px,py,h,-42);feat('ghost-trap-pod-'+str(i+1),'Ghost Trap portal '+str(i+1),'ghost',[(px-10,py-10),(px+10,py+10)],'ride pod','Individual red/black pod observed in the overhead and oblique photographs; height reconstructed.')
# Enclosed green water dome: a low spherical shell, exterior lattice, perimeter ring and flume throat.
dome_x,dome_y,_=dp(250,740,6);dx,dy,_=P(dome_x,dome_y);R=10.5;H=9.2
v=[];N=64;K=22
for k in range(K+1):
 t=k*math.pi/2/K
 for j in range(N+1):a=j*math.tau/N;v.append((dx+R*math.cos(t)*math.cos(a),dy+R*math.cos(t)*math.sin(a),.1+H*math.sin(t)))
add(v,[(k*(N+1)+j,k*(N+1)+j+1,(k+1)*(N+1)+j+1,(k+1)*(N+1)+j) for k in range(K) for j in range(N)],'flume_green','ghost','rides')
for i in range(20):
 a=i*math.tau/20;pipe([(dx+(R+.08)*math.cos(t)*math.cos(a),dy+(R+.08)*math.cos(t)*math.sin(a),.15+(H+.08)*math.sin(t)) for t in [k*math.pi/40 for k in range(21)]],.07,'steel_green','ghost','rides',6,2)
for k in range(1,6):
 t=k*math.pi/12;pipe([(dx+(R+.1)*math.cos(t)*math.cos(j*math.tau/64),dy+(R+.1)*math.cos(t)*math.sin(j*math.tau/64),.1+(H+.1)*math.sin(t)) for j in range(65)],.055,'steel_green','ghost','rides',6,2)
pipe([(dx+(R+.3)*math.cos(j*math.tau/64),dy+(R+.3)*math.sin(j*math.tau/64),.3) for j in range(65)],.16,'steel_green','ghost','rides',8,2)
photo_ride('dome-runout','Water-dome exit trough',[(170,780,1),(167,843,.8),(190,896,.6),(250,920,.5),(325,931,.3)],1.0,['flume_cyan','flume_white'],'ghost',False)
feat('proton-dome','Stay Puft water dome, lattice and exit','ghost',[(dome_x-29,dome_y-29),(dome_x+29,dome_y+29)],'ride dome','Shell and lattice shape visible in oblique and overhead photographs; registration and dome height approximate.')
# The six mat lanes run from the shared central launch to the northern runout, following the full observed corridor.
for i in range(6):
 off=(i-2.5)*9
 pts=[(1025+off,655,22),(1070+off,585,20),(1125+off,507,16),(1190+off,424,12),(1250+off,343,10),(1310+off,259,5),(1360+off,189,1.2),(1410+off,120,.6)]
 photo_ride('zombie-chase-'+str(i+1),'Zombie Chase lane '+str(i+1),pts,.49,['flume_cyan' if i%2==0 else 'flume_white'],'zombie',False)
# Two narrow descending routes with their real horizontal helices alongside the mat race.
for i,pts in enumerate([[(1030,665,24),(1050,594,23),(1075,528,21),(1096,465,20),(1080,412,19),(1040,399,18),(1004,416,17),(1007,459,16),(1040,485,15),(1091,475,14),(1150,441,12),(1207,381,9),(1285,284,5),(1395,140,.7)],[(1081,651,25),(1124,585,23),(1176,537,20),(1209,529,18),(1238,558,17),(1232,606,16),(1199,623,15),(1168,603,14),(1168,560,12),(1206,512,10),(1261,432,7),(1325,330,4),(1418,148,.7)]]):
 photo_ride('zombie-drop-'+str(i+1),'The Beast' if i==0 else 'Double Tap',pts,.51,['flume_white','flume_black','flume_white'] if i==0 else ['flume_green','flume_cyan','flume_white'],'zombie',True)
# Slimer's two green/blue enclosed race tubes follow the visible southern curls.
for lane in range(2):
 off=lane*11;pts=[(1305+off,1010,19),(1304+off,958,18),(1283+off,897,17),(1242+off,852,16),(1191+off,839,15),(1145+off,835,14),(1119+off,813,13),(1107+off,777,12),(1129+off,749,11),(1171+off,746,10),(1212+off,765,9),(1222+off,799,8),(1205+off,831,7),(1173+off,837,6),(1160+off,806,5),(1190+off,800,4),(1248+off,824,3),(1301+off,871,2),(1340+off,944,1),(1359+off,1009,.6)]
 photo_ride('slimer-racer-'+str(lane+1),'Slimer Speed Racer lane '+str(lane+1),pts,.57,['flume_lime','flume_green','flume_cyan','flume_blue'],'ghost',True)
# Slimer launch deck at the photographed crop edge, connected back to the main launch corridor.
slx,sly,_=dp(1305,1010,19)
placed(slx,sly,-35,lambda:tower(0,0,6.4,5.4,19,'ghost'))
A=Vector(P(*dp(815,743,22)));C=Vector(P(slx,sly,19));n=Vector((-(C-A).y,(C-A).x,0)).normalized()*.75
add([tuple(A+n),tuple(A-n),tuple(C-n),tuple(C+n)],[(0,1,2,3)],'steel_blue','ghost','rides')
for sg in [-1,1]:railing(A+n*sg,C+n*sg,1.05,'ghost')
# Jumanji: trace the actual upper-left cluster, including Viper's open bowl which 8.7 omitted.
jlaunch=dp(470,30,12);placed(jlaunch[0],jlaunch[1],45,lambda:(tower(0,0,7,6,12,'jumanji'),roof(0,0,9,8,13.2,15,'jumanji','wood')))
jungle=[(470,30,12),(449,62,11.7),(402,82,11.2),(345,70,10.8),(304,47,10.4),(269,49,10),(248,80,9.5),(265,111,9),(308,124,8.5),(349,143,8),(356,173,7.5),(328,198,7),(290,198,6.5),(266,174,6),(273,141,5.5),(311,118,5),(356,111,4.5),(398,131,4),(420,171,3.5),(462,208,3),(516,230,2),(590,225,1.5),(673,206,1),(732,189,.7)]
photo_ride('jungle-stampede','Jungle Stampede intertwined green flume',jungle,.93,['flume_green','flume_green','flume_lime'],'jumanji')
viper=[(487,27,12),(512,58,11.5),(519,107,11),(506,154,10.5),(471,184,10),(438,181,9.5),(419,150,9),(434,116,8.5),(475,102,8),(520,84,7.5),(546,45,7),(580,31,6.7),(619,48,6.4),(645,79,6.1),(639,108,5.8),(616,128,5.5)]
photo_ride('viper','Viper green flume and bowl approach',viper,.94,['flume_green','flume_green','flume_lime'],'jumanji')
bx,by,bh=dp(614,161,5.1);cx,cy,_=P(bx,by);v=[];N=64;K=10
for k in range(K+1):
 t=k/K;rr=.65+(4.6-.65)*t
 for j in range(N+1):a=j*math.tau/N;v.append((cx+rr*math.cos(a),cy+rr*math.sin(a),1.8+3.7*t*t))
add(v,[(k*(N+1)+j,k*(N+1)+j+1,(k+1)*(N+1)+j+1,(k+1)*(N+1)+j) for k in range(K) for j in range(N)],'flume_green','jumanji','rides')
pipe([(cx+4.65*math.cos(j*math.tau/64),cy+4.65*math.sin(j*math.tau/64),5.6) for j in range(65)],.12,'flume_green','jumanji','rides',8,2)
photo_ride('viper-exit','Viper bowl exit to landing basin',[(615,161,1.9),(643,170,1.5),(683,172,1),(727,165,.5)],.9,['flume_green'],'jumanji',False)
feat('viper-bowl','Viper open circular bowl','jumanji',[(bx-12,by-12),(bx+12,by+12)],'ride bowl','Visible open bowl, central drain and coping traced from the overhead photograph.')
# Jaguar Mountain has a connected green approach, yellow curved ramp, high themed backdrop and landing trough.
def ramp(px,py,qx,qy,w,h,z,m):
 A=Vector(P(px,py));C=Vector(P(qx,qy));D=C-A;n=Vector((-D.y,D.x,0)).normalized();v=[];N=40;K=20
 for i in range(N+1):
  t=i/N
  for j in range(K+1):
   x=j/K*2-1;q=A+D*t+n*x*w*.5*(1+.10*t);q.z=.6+h*t**2.65+.7*abs(x)**5;v.append(tuple(q))
 add(v,[(i*(K+1)+j,i*(K+1)+j+1,(i+1)*(K+1)+j+1,(i+1)*(K+1)+j) for i in range(N) for j in range(K)],m,z,'rides')
 for j in [0,K]:pipe([v[i*(K+1)+j] for i in range(0,N+1,2)],.08,m,z,'rides',7,2)
 for i in range(4,N+1,5):
  for j in [0,K]:q=v[i*(K+1)+j];beam((q[0],q[1],0),q,.13,'steel_dark',z,'rides')
ramp(750,1351,731,1363,6.6,17,'jumanji','flume_yellow');ride('jaguar-approach','Jaguar Mountain approach',[(774,1323,12),(764,1331,10),(752,1339,6),(747,1350,.8)],1.0,['flume_green','flume_lime'],'jumanji',False)
feat('jaguar-ramp','Jaguar Mountain curved yellow ramp','jumanji',[(722,1351),(738,1373),(760,1356),(744,1343)],'ramp','Ramp shape and yellow/green junction checked against aerial and oblique Jumanji photographs; backdrop height approximate.')
xx,yy,_=P(730,1365)
for i in range(10):sphere((xx+1.8*math.sin(i*2.4),yy+.8*math.cos(i*2.4),12+i*.6),(2.2,1.8,2),'rock','jumanji','rides',20,13,.06)
sphere((xx,yy-1,19.5),(2.5,1.5,2),'rock','jumanji','rides',24,16,.03)
for sg in [-1,1]:sphere((xx+sg*.8,yy-2.2,19.6),(.45,.22,.3),'rock_dark','jumanji','rides');sphere((xx+sg*1.8,yy,20.7),(.8,.45,.9),'rock','jumanji','rides')
label('JUMANJI',775,1311,12.5,1.25,'jumanji')

# Food pavilion: curved continuous pitched roof following its real spine.
spine=smooth(pp([(695,936),(730,960),(769,986),(810,1008),(851,1003),(893,983),(941,976)]),8);rv=[];width=10.5
for i,p in enumerate(spine):
 t=(spine[min(i+1,len(spine)-1)]-spine[max(i-1,0)]).normalized();n=Vector((-t.y,t.x,0))
 rv.extend([tuple(p+n*width/2+Vector((0,0,3.5))),tuple(p+Vector((0,0,6.5))),tuple(p-n*width/2+Vector((0,0,3.5)))])
 if i%5==0:
  for sg in [-1,1]:
   q=p+n*width/2*sg;beam((q.x,q.y,0),(q.x,q.y,3.5),.16,'bamboo','food');beam((q.x,q.y,3.5),(p.x,p.y,6.5),.12,'bamboo','food')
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
# Detailed low-eave A-frame and signs are built in the final guest-area pass.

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
pathpix(trackpx,4.8,'line',-.45,'kart',True);ribbon([P(*p)[:2] for p in trackpx],4.2,-.33,'asphalt','kart','rides',True)
for surface in json.loads((ROOT/'kart-surfaces87.json').read_text()):
 B[('kart',surface['layer'],surface['material'])]=[[],[],[]]
 add(surface['vertices'],surface['faces'],surface['material'],'kart',surface['layer'])
TP=smooth(pp(trackpx),6,True)
for i,p in enumerate(TP):
 if i%3:continue
 t=(TP[min(i+1,len(TP)-1)]-TP[max(i-1,0)]).normalized();n=Vector((-t.y,t.x,0))
 for sg in [-1,1]:q=p+n*2.5*sg;cyl((q.x,q.y,-.02),.27,.42,'flume_red' if i%2 else 'flume_white','kart','rides',N=10)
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
# Zombie clown arch beside the racing runout, and Slimer beside the guest route.
x,y,_=P(918,1262);sphere((x,y,5),(2.2,.8,2.8),'cream','zombie','rides',28,18)
for sg in [-1,1]:
 sphere((x+sg*2,y,5.5),(.8,.9,1.5),'flume_red','zombie','rides');sphere((x+sg*.8,y-.8,5.9),(.55,.13,.6),'flume_white','zombie','rides');sphere((x+sg*.8,y-.96,5.9),(.2,.07,.28),'flume_black','zombie','rides')
sphere((x,y-1,5),(.5,.3,.5),'flume_red','zombie','rides');sphere((x,y-.8,3.5),(1.4,.3,1.1),'flume_black','zombie','rides')
for j in range(7):box((x-1.05+j*.35,y-1.1,4.0),(.25,.15,.5),'flume_white','zombie','rides')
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
# Explicit palm centres read from the slide aerial, registered at ground level.
for px,py in [(95,50),(70,170),(100,295),(170,284),(220,140),(817,55),(885,80),(955,80),(1020,85),(970,240),(860,260),(825,385),(755,390),(830,410),(1010,340),(1100,380),(1310,540),(1340,480),(1510,560),(1510,730),(1440,350),(1530,370),(1660,180),(1710,300),(1690,450),(1590,650),(1470,750),(1400,870),(1340,980),(1270,920),(1020,870),(905,930),(785,950),(640,900),(530,930),(450,860),(390,880),(230,940)]:
 qx,qy,_=dp(px,py,0);x,y,_=P(qx,qy);palm_positions.append((x,y,1.0,0))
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
# Pool water stays clear: random decorative rings from 8.7 removed.


# Snake and hippo exits, confirmed in the published close photograph and operator Jumanji poster.
def mouth_ring(rx,rz,cy,cz,thick,material,z='jumanji'):
 v=[];N=48;K=12
 for j in range(N+1):
  a=j*math.tau/N
  for k in range(K+1):
   b=k*math.tau/K;v.append(((rx+thick*math.cos(b))*math.cos(a),cy+thick*math.sin(b),cz+(rz+thick*math.cos(b))*math.sin(a)))
 add(v,[(j*(K+1)+k,j*(K+1)+k+1,(j+1)*(K+1)+k+1,(j+1)*(K+1)+k) for j in range(N) for k in range(K)],material,z,'rides')
def animal_exit(snake=True):
 skin='snake_scale' if snake else 'hippo_skin';mouth_ring(1.35,1.4,-.1,1.75,.42,skin);mouth_ring(1.15,1.25,-.43,1.75,.19,'mouth')
 # Long three-dimensional cheek/forehead shell, open through to the green flume.
 for sg in [-1,1]:
  sphere((sg*1.3,.5,1.7),(.6,1.15,1.6),skin,'jumanji','rides',28,18)
  sphere((sg*.98,-.05,3.03),(.58,.5,.48),skin,'jumanji','rides',24,16)
  sphere((sg*1.12,-.46,3.12),(.25,.10,.22),'flume_orange' if snake else 'flume_black','jumanji','rides',20,12)
  sphere((sg*1.12,-.56,3.12),(.07,.035,.17),'flume_black','jumanji','rides',12,8)
  if not snake:sphere((sg*1.17,.7,3.58),(.30,.25,.38),skin,'jumanji','rides',20,12)
 sphere((0,.25,3.28),(1.13,1.03,.42),skin,'jumanji','rides',28,18)
 if snake:
  # Overlapping scales on the outer cheeks and top; pointed curved fangs and small teeth.
  for sg in [-1,1]:
   for j in range(6):
    for k in range(5):sphere((sg*(1.48+.08*math.sin(k)),.05+j*.24,.7+k*.43),(.14,.20,.26),'snake_scale','jumanji','rides',10,6)
   pipe([(sg*.8,-.55,2.92),(sg*.79,-.7,2.6),(sg*.61,-.79,2.19)],.14,'cream','jumanji','rides',10,8)
  for j in range(11):
   xx=-.95+j*.19;zz=2.75+.28*math.sin(j*math.pi/10);cyl((xx,-.55,zz),0,.33,'cream','jumanji','rides',rt=.10,N=10)
 else:
  for sg in [-1,1]:
   sphere((sg*.55,-.46,3.15),(.56,.30,.35),skin,'jumanji','rides',20,12);sphere((sg*.55,-.74,3.2),(.14,.07,.09),'flume_black','jumanji','rides',12,8)
   cyl((sg*.75,-.49,.85),.20,.85,'cream','jumanji','rides',rt=.06,N=14);cyl((sg*.94,-.51,2.65),.16,.65,'cream','jumanji','rides',rt=.04,N=14)
 # Shallow green runout with moulded side walls projects through the mouth, so it is visibly a slide exit.
 flume('animal exit',[(0,1.6,.55),(0,.25,.46),(0,-1.5,.33),(0,-3.6,.16)],.91,['flume_green'],'jumanji',False,support=False)
for id,name,px,py,snake in [('jumanji-snake','Jumanji snake exit sculpture',781,1254,True),('jumanji-hippo','Jumanji hippo exit sculpture',785,1269,False)]:
 placed(px,py,-90,lambda snake=snake:animal_exit(snake));feat(id,name,'jumanji',[(px-4,py-4),(px+4,py+4)],'themed runout','Snake scales/fangs and hippo eyes/tusks checked against the exit close photograph; sculpture likeness and dimensions reconstructed.')
# Jaguar landing trough, below the main flumes and leading to the same Jumanji receiving area.
ride('jaguar-runout','Jaguar Mountain low green runout',[(748,1348,.5),(742,1324,.5),(749,1296,.45),(765,1271,.35),(778,1261,.2)],.9,['flume_green','flume_lime'],'jumanji',False)
# 8.7 guest-area detail pass. Placements are explicit observations/rows, never a random park-wide furniture scatter.
def piramid_roof(x,y,w,d,h,peak,z,m='fabric_white'):
 v=[(x-w/2,y-d/2,h),(x+w/2,y-d/2,h),(x+w/2,y+d/2,h),(x-w/2,y+d/2,h),(x,y,peak)]
 add(v,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],m,z)
 for q in v[:4]:beam((q[0],q[1],.05),q,.055,'steel_white',z)
def cabana(px,py,angle,z,kind='cream'):
 def make():
  x=y=0;w=3.4;d=3.3;col='fabric_blue' if kind=='blue' else 'fabric_orange' if kind=='orange' else 'fabric_white'
  box((0,0,-.1),(w+.25,d+.25,.18),'wood',z)
  piramid_roof(0,0,w,d,2.55,3.4,z,col)
  # Valances, tied curtains and sofa, matching the blue/white and orange/white cabana photographs.
  for sg in [-1,1]:
   box((sg*w/2,0,2.43),(.08,d,.2),'fabric_white',z);box((0,sg*d/2,2.43),(w,.08,.2),'fabric_white',z)
   for sy in [-1,1]:
    box((sg*(w/2-.05),sy*(d/2-.05),1.28),(.18,.23,2.42),col,z);box((sg*(w/2-.05),sy*(d/2-.05),.95),(.22,.26,.16),'fabric_white',z)
  box((0,.8,.45),(2.8,.8,.55),'cushion',z);box((0,1.13,.9),(2.8,.17,.6),'wood',z)
  box((0,-.1,.48),(1.2,.85,.10),'wood',z)
  chair(-.75,-2.8,math.pi,z);chair(.75,-2.8,math.pi,z)
 placed(px,py,angle,make)
# West wave pool double row, plus the photographed families' blue cabanas on the family-pool side.
for i,(px,py,a) in enumerate([(722,817,8),(714,837,8),(707,857,8),(699,877,8),(691,897,8),(681,919,8),(671,941,8),(692,811,8),(685,831,8),(678,851,8),(670,871,8),(662,891,8),(655,912,8)]):
 cabana(px,py,a,'wave');feat('wave-cabana-'+str(i+1),'West pool cabana '+str(i+1),'wave',[(px,py)],'cabana','Row centres and spacing follow visible cream shade roofs in the aerial; frame/furniture from close cabana photos.')
for i,(px,py,a) in enumerate([(1080,850,14),(1080,875,14),(1073,899,14),(1066,923,14),(1051,949,14),(1038,967,14),(1024,986,14)]):
 cabana(px,py,a,'hotel','blue');feat('family-cabana-'+str(i+1),'Blue family-pool cabana '+str(i+1),'hotel',[(px,py)],'cabana','Blue frames, white trim, tied curtains and loungers observed in the cabana photograph; row footprint follows the aerial.')
for i,(px,py) in enumerate([(847,802),(866,807),(883,815),(900,825)]):cabana(px,py,-10,'wave','orange')
# Wave-pool restaurant terrace: actual yellow/white furniture groups and counters, not a vacant strip.
for i,(px,py,a) in enumerate([(785,964,0),(804,970,0),(822,971,0),(839,966,-10),(857,961,-10),(875,953,-10),(893,944,-10)]):
 def table(a=a):
  w=1.45;box((0,0,.74),(w,w,.10),'fabric_yellow','food');beam((0,0,0),(0,0,.7),.09,'steel_dark','food')
  for dx,dy in [(-1.15,0),(1.15,0),(0,-1.15),(0,1.15)]:
   box((dx,dy,.42),(.55,.6,.12),'flume_orange','food');box((dx,dy+.25,.78),(.55,.10,.60),'flume_orange','food')
   for qx in [-.2,.2]:beam((dx+qx,dy-.2,0),(dx+qx,dy+.2,.4),.03,'steel_dark','food')
 placed(px,py,a,table)
feat('wave-dining-terrace','Pool-front dining tables, chairs and service counters','food',[(778,955),(897,976)],'dining terrace','Table groups and bright chair/counter strip visible between the curved pavilion and the pool.')
for i,(px,py) in enumerate([(774,987),(799,1005),(825,1008),(851,999),(880,990)]):
 def stall(i=i):
  box((0,0,.95),(3.5,1.25,1.8),'wood','food');box((0,-.66,1.0),(3.15,.05,1.4),'flume_red' if i%2 else 'flume_orange','food');box((0,0,1.9),(3.7,1.5,.14),'cream','food')
  for j in [-1,0,1]:cyl((j*.8,-.2,2.05),.12,.18,'steel_white','food',N=12)
 placed(px,py,-18,stall)
# Surf's Up: wide blue sheets, full retaining walls, screen pavilion, raised bamboo viewing gallery and registration counter.
x,y,_=P(905,1080)
for c in [k for k in B if k[0]=='surf']:B[c]=[[],[],[]]
def surf_complex():
 for side in [-1,1]:
  xx=side*3.5;v=[]
  for i in range(41):
   t=i/40
   for j in range(13):v.append((xx-3.35+j*6.7/12,-7.8+t*15.6,.25+2.7*math.sin(t*math.pi/2)**3))
  add(v,[(i*13+j,i*13+j+1,(i+1)*13+j+1,(i+1)*13+j) for i in range(40) for j in range(12)],'flume_blue','surf','water')
  for k in range(18):
   t=k/18;zz=.28+2.7*math.sin(t*math.pi/2)**3;beam((xx-3.2,-7.8+t*15.6,zz),(xx+3.2,-7.8+t*15.6,zz),.016,'foam','surf','water',5)
 for xx in [-7.1,0,7.1]:box((xx,.2,1.35),(.3,16.7,2.7),'cream','surf','rides')
 box((0,8.3,2.8),(15,.5,3),'flume_blue','surf','rides')
 roof(0,10.5,16,6,4.5,12,'surf','thatch')
 box((0,8.0,6.35),(12,.4,6),'steel_dark','surf');box((0,7.76,6.35),(11.6,.10,5.65),'flume_cyan','surf');text("SURF'S UP!",(0,7.65,6.8),1.25,'flume_yellow','surf')
 for side in [-1,1]:
  roof(side*10,0,5,20,4.8,8.6,'surf','thatch');platform(side*10,0,4.7,19,2.7,'surf')
  box((side*10,-5,1.1),(4,.9,2),'flume_yellow','surf');text('REGISTRATION',(side*10,-5.5,1.7),.31,'flume_white','surf')
  for yy in [-7,-1,5]:piramid_roof(side*10,yy,2.4,3.2,7.7,9.3,'surf','thatch')
 for xx in [-7.1,7.1]:railing((xx,-8.5,0),(xx,-8.5,2.2),.9,'surf','steel_white')
 railing((-7,-9.1,0),(7,-9.1,0),.9,'surf','steel_white')
placed(905,1080,-34,surf_complex)
feat('surf-viewing-gallery','Surf’s Up screen, bamboo galleries and registration','surf',[(864,1040),(944,1118)],'building','Wide wave sheets, raised timber galleries, screen roof, registration and wall types observed in the frontal Surf’s Up photograph.')
# Two small Stay Puft statues flank the photographed Ghostbusters entrance.
def small_puft():
 for dx in [-.4,.4]:
  sphere((dx,0,.35),(.33,.34,.33),'flume_white','ghost','rides');sphere((dx,0,.7),(.35,.35,.33),'flume_white','ghost','rides')
 for h,r in [(1.0,.62),(1.4,.67),(1.75,.6)]:sphere((0,0,h),(r,.43,.32),'flume_white','ghost','rides',22,14)
 sphere((0,0,2.27),(.58,.47,.52),'flume_white','ghost','rides',28,18)
 for sg in [-1,1]:
  for k in range(3):sphere((sg*(.63+k*.21),0,1.7+k*.13),(.24,.27,.25),'flume_white','ghost','rides')
  sphere((sg*.19,-.44,2.39),(.07,.035,.08),'flume_black','ghost','rides')
 cyl((0,0,2.77),.55,.1,'flume_blue','ghost','rides',N=30);cyl((0,0,2.88),.38,.18,'flume_white','ghost','rides',N=30)
 pipe([(-.52,-.25,1.94),(0,-.48,1.8),(.52,-.25,1.94)],.11,'flume_blue','ghost','rides',8,6)
 add([(-.14,-.49,1.85),(.14,-.49,1.85),(0,-.49,1.45)],[(0,1,2)],'flume_red','ghost','rides')
for i,(px,py) in enumerate([(944,1152),(959,1139)]):
 placed(px,py,-35,small_puft);feat('stay-puft-statue-'+str(i+1),'Stay Puft entrance statue '+str(i+1),'ghost',[(px,py)],'themed landmark','Two small marshmallow statues flank the Ghostbusters entrance in the photographic reference; soft sculpture surfaces reconstructed.')
# The photographed Slimer entrance canopy has broad dripping green fingers over a black/yellow hazard deck.
for k in [k for k in B if k[0]=='ghost' and False]:pass
sx,sy,_=P(930,1121)
# Remove the small misplaced 8.6 Slimer landmark record; this feature replaces it at its visible entrance location.
F[:]=[f for f in F if f['id']!='slimer-landmark']
def slimer_gate():
 for j in range(9):box((-6.4+j*1.6,0,-.04),(1.6,12,.14),'flume_black' if j%2 else 'flume_yellow','ghost')
 sphere((0,4,3.6),(4.4,2.9,3.8),'flume_lime','ghost','rides',32,20,.015)
 for sg in [-1,1]:
  sphere((sg*1.6,1.7,4.8),(1.0,.4,1.15),'flume_white','ghost','rides',24,16);sphere((sg*1.6,1.32,4.7),(.40,.13,.65),'flume_black','ghost','rides',24,16)
 sphere((0,1.4,3.0),(2,.5,.95),'flume_black','ghost','rides',28,16)
 for j in range(9):
  xx=-4+j;ll=3+1.2*math.sin(j);pipe([(xx,3,5),(xx,1,4.5),(xx,-1,3.4),(xx,-ll,1.0)],.28,'flume_lime','ghost','rides',10,10)
 for sg in [-1,1]:
  box((sg*6.9,0,2),(2.7,.25,3.4),'steel_dark','ghost');text('GHOSTBUSTERS',(sg*6.9,-.17,2.1),.30,'flume_white','ghost')
placed(930,1121,-35,slimer_gate);feat('slimer-gateway','Large Slimer canopy, hazard stripes and side signs','ghost',[(906,1095),(954,1147)],'themed landmark','Large green dripping entrance, black/yellow deck and side screens visible in overhead photograph; fine sculpture surface simplified.')
# Cloudy with a Chance of Meatballs: the giant strawberry and little foodimal route sculptures visible beside the river.
x,y,_=P(821,1057);sphere((x,y,2.8),(1.6,1.5,2.0),'flume_red','river','rides',32,20)
for j in range(16):
 a=j*2.4;h=1.4+(j%5)*.5;sphere((x+1.5*math.cos(a),y+1.4*math.sin(a),h),(.08,.06,.12),'flume_yellow','river','rides',8,6)
for sg in [-1,1]:sphere((x+sg*.5,y-1.35,3.2),(.4,.15,.5),'flume_white','river','rides');sphere((x+sg*.48,y-1.49,3.15),(.17,.06,.24),'flume_black','river','rides')
for j in range(7):a=j*math.tau/7;add([(x,y,4.5),(x+1.2*math.cos(a),y+1.2*math.sin(a),4.15),(x+.45*math.cos(a+.4),y+.45*math.sin(a+.4),4.75)],[(0,1,2)],'leaf','river','rides')
feat('cloudy-strawberry','Foodimal strawberry at the river approach','river',[(815,1050),(827,1066)],'themed landmark','Red fruit character and green crown visible beside the river in the aerial/illustrated reference; fine surface reconstructed.')
# Pool ladders, step recesses and safety equipment at photo-visible access points.
for i,(px,py,a,z) in enumerate([(749,854,0,'wave'),(897,875,0,'wave'),(859,937,90,'wave'),(937,891,0,'hotel'),(1003,969,90,'hotel'),(1058,885,0,'hotel'),(788,1116,0,'river'),(718,1358,0,'river'),(798,1405,90,'river')]):
 def ladder():
  for sg in [-1,1]:pipe([(sg*.38,-.7,-.9),(sg*.38,-.7,.6),(sg*.38,0,1),(sg*.38,.5,.8),(sg*.38,.5,0)],.045,'steel_white',z,'amenities',8,8)
  for k in range(4):beam((-.38,-.7,-.8+k*.3),(.38,-.7,-.8+k*.3),.04,'steel_white',z)
 placed(px,py,a,ladder);feat('pool-access-'+str(i+1),'Pool access ladder '+str(i+1),z,[(px,py)],'pool access','Access fitting type visible in pool and river photographs; exact small fixture coordinates reconstructed at photographed pool edge.')
# Additional pedestrian bridge visible at the northern river mouth, with individual planks and rails.
placed(789,1104,-35,lambda:(box((0,0,.35),(7,3.2,.25),'wood','river'),railing((-3.5,-1.6,.5),(3.5,-1.6,.5),1.0,'river','bamboo'),railing((-3.5,1.6,.5),(3.5,1.6,.5),1.0,'river','bamboo')))
feat('river-north-bridge','Northern river crossing and rails','river',[(781,1097),(797,1110)],'bridge','Crossing observed in river corridor aerial; handrail construction from oblique river photograph.')
# Path paving bands, pool-side deck and joints. Their narrow shapes preserve guest circulation rather than filling gaps with lawns.
for points,w in [([(684,946),(736,980),(791,1018),(849,1025),(921,1000)],1.2), ([(971,1073),(992,1109),(1014,1158)],1.5), ([(827,1198),(842,1235),(859,1273),(874,1311)],1.1)]:pathpix(points,w,'terracotta',-.30,'site')
# Perimeter lights, waste bins and explicit queue rails seen along the main route.
for i,(px,py) in enumerate([(717,798),(699,857),(681,915),(763,966),(845,950),(894,925),(1066,842),(1069,903),(1037,980),(1008,1032),(973,1086),(956,1152),(976,1250),(953,1348),(882,1409),(749,1377),(749,1240),(778,1153)]):
 x,y,_=P(px,py);beam((x,y,0),(x,y,4.0),.045,'steel_dark','site');sphere((x,y,4.1),(.17,.17,.25),'fabric_white','site','amenities',12,8)
 if i%2==0:cyl((x+.7,y,.48),.25,.9,'steel_green','site',N=16);cyl((x+.7,y,.98),.3,.10,'steel_dark','site',N=16)
for px,py,a in [(914,1290,-43),(924,1255,-43),(790,1311,45),(1052,1014,20)]:
 def queue():
  for xx in [-2.4,0,2.4]:
   railing((xx,-4,0),(xx,4,0),1.05,'site','steel_white')
  for sg in [-1,1]:railing((-2.4,sg*4,0),(2.4,sg*4,0),1.05,'site','steel_white')
 placed(px,py,a,queue)
feat('queue-rails','Queue switchbacks and guest route barriers','site',[(790,1311),(914,1290),(1052,1014)],'queue fittings','Barrier types visible at launch and guest-access areas; small post spacing reconstructed.')
# Roadside parking bay markings and parked vehicles in the narrow frontage strip, avoiding fictional operational labels.
for i in range(19):
 py=1007+i*19;px=1213-(py-1007)*.41
 A=P(px,py,.02);C=P(px+22,py+9,.02);beam(A,C,.035,'line','parking','paths',5)
 if i%3!=1:
  def car(i=i):
   color=['cream','flume_white','steel_dark','flume_blue','flume_black'][i%5];box((0,0,.55),(1.75,3.9,.6),color,'parking');box((0,.1,1.08),(1.45,1.9,.65),color,'parking');box((0,-.93,1.17),(1.35,.10,.45),'glass','parking')
   for xx in [-.86,.86]:
    for yy in [-1.2,1.2]:sphere((xx,yy,.30),(.12,.34,.34),'flume_black','parking','amenities',12,8)
  placed(px+10,py+4,-66,car)
feat('frontage-parking','Frontage parking bays and access strip','parking',[(1221,1012),(1049,1424)],'parking','Narrow angled frontage parking strip follows aerial; vehicles are illustrative static geometry.')
# Onsen courtyard is a pale paved/gravel enclosure, with planting beds and individually modelled hot tubs.
poly([(416,722),(438,718),(515,728),(534,761),(527,834),(515,888),(421,891)],-.48,'cream','onsen','paths',False)
for px,py,r in [(500,740,1.9),(514,756,1.6),(499,777,1.5)]:
 xx,yy,_=P(px,py);cyl((xx,yy,.1),r,.45,'cream','onsen',N=40);cyl((xx,yy,.35),r-.18,.03,'water','onsen','water',N=40)
feat('onsen-courtyard','Onsen pale courtyard, round tubs and guest path','onsen',[(416,722),(534,891)],'pool courtyard','Pale courtyard and round water features visible in north-west aerial footprint; edge fittings simplified.')
# Tile seams and service doors on the long eastern locker hall, which was an undetailed box in 8.6.
for i in range(14):
 def locker(i=i):
  for j in range(4):
   box((j*.34,0,.85),(.32,.10,1.65),'flume_cyan' if j%2 else 'flume_blue','changing');sphere((j*.34+.09,-.07,.85),(.018,.015,.025),'steel_dark','changing','amenities',8,6)
 placed(1078+i*.65,768+i*8.0,-15,locker)
feat('locker-rows','Locker/service hall front and locker banks','changing',[(1077,767),(1090,883)],'guest facility','Long hall footprint from aerial and locker service from operator listing; individual locker fronts are representative, not a surveyed interior.')

# Frontal entrance reference: ground-reaching bamboo A-frame, triangular Columbia sign and the gold display figures.
def entry_gateway():
 roof(0,0,12,9,.3,11.3,'entry','thatch')
 for yy in [-4.7,4.7]:
  for xx in [-6,6]:beam((xx,yy,.2),(0,yy,11.35),.13,'bamboo','entry')
 for j in range(34):
  xx=-5.7+j*11.4/33;zz=11.3*(1-abs(xx)/6)
  beam((xx,-4.72,3.35 if abs(xx)<3.9 else .32),(xx,-4.72,zz),.043,'bamboo','entry')
 # Upper triangular panel; leave the guest passage below the sign open.
 add([(-3.9,-4.78,3.3),(3.9,-4.78,3.3),(0,-4.78,10.3)],[(0,1,2)],'steel_dark','entry')
 for A,C in [((-3.9,-4.82,3.3),(3.9,-4.82,3.3)),((-3.9,-4.82,3.3),(0,-4.82,10.3)),((3.9,-4.82,3.3),(0,-4.82,10.3))]:beam(A,C,.10,'bamboo','entry')
 text('COLUMBIA PICTURES',(0,-4.89,4.7),.34,'flume_white','entry');text('AQUAVERSE',(0,-4.91,4.05),.75,'flume_white','entry');text('MOVIE THEME PARK THAILAND',(0,-4.90,3.6),.20,'flume_white','entry')
 # Stylised torch figure within the sign, with a small raised torch rather than an invented new attraction.
 add([(-.42,-4.84,5.2),(.42,-4.84,5.2),(.18,-4.84,7.15),(-.1,-4.84,7.15)],[(0,1,2,3)],'sign_gold','entry');sphere((0,-4.86,7.45),(.22,.06,.29),'cream','entry','amenities',16,10)
 beam((.12,-4.86,7.04),(.53,-4.86,8.1),.07,'cream','entry');beam((.55,-4.86,8.05),(.55,-4.86,8.6),.06,'sign_gold','entry');sphere((.55,-4.86,8.76),(.15,.06,.23),'flume_yellow','entry','amenities',16,10)
 box((0,-8.0,-.02),(3.5,7,.07),'fabric_red','entry');box((0,-8.0,-.06),(3.9,7.3,.05),'fabric_yellow','entry')
 for sg in [-1,1]:
  box((sg*5.4,-4.7,.5),(1.05,1.05,1),'steel_dark','entry')
  cyl((sg*5.4,-4.7,1.68),.34,1.4,'sign_gold','entry',rt=.19,N=20);sphere((sg*5.4,-4.7,2.58),(.23,.23,.3),'sign_gold','entry','amenities',20,12)
  beam((sg*5.4,-4.7,2.2),(sg*5.4+.42,-4.7,2.93),.08,'sign_gold','entry');beam((sg*5.4+.42,-4.7,2.93),(sg*5.4+.42,-4.7,3.32),.06,'sign_gold','entry');sphere((sg*5.4+.42,-4.7,3.42),(.13,.13,.18),'sign_gold','entry','amenities',16,10)
placed(1112,1062,-68,entry_gateway);feat('bamboo-entry-gateway','Bamboo A-frame gateway, triangular sign and gold figures','entry',[(1080,1045),(1120,1080)],'gateway','Frontal gateway photograph checked for low eaves, layered bamboo, triangular Columbia sign, red carpet and paired display figures; sign painting and sculpture detail simplified.')
# Photo-visible entry displays: two small Stay Pufts and a blue tentacled character in the central opening.
for px,py in [(1108,1050),(1122,1076)]:placed(px,py,-68,small_puft)
def entry_monster():
 sphere((0,0,1.6),(.65,.6,1.3),'flume_blue','entry','amenities',26,18);sphere((0,-.51,2.0),(.48,.18,.65),'flume_black','entry','amenities',24,16)
 for sg in [-1,1]:
  sphere((sg*.25,-.5,2.7),(.21,.12,.25),'flume_white','entry','amenities',18,12);sphere((sg*.25,-.61,2.7),(.09,.04,.14),'flume_black','entry','amenities',12,8)
  for k in range(2):pipe([(sg*.5,0,.75),(sg*(1+k*.4),-.2,.4),(sg*(1.7+k*.3),-.9,.1),(sg*(1.9+k*.3),-1.7,.2)],.19,'flume_cyan','entry','amenities',12,9)
placed(1116,1064,-68,entry_monster)
# Explicit inventory reference records for details that were absent from 8.6.
feat('sun-lounger-rows','White loungers with blue slings and cabana decks','hotel',[(1038,967),(1080,850)],'pool furniture','Lounger type and cabana relationship observed in the close blue-cabana photograph.')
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
# The arrival hall is a solid shell in the batched mesh. Cut the real guest passage through its side wall.
entry_wall=next(ob for ob in bpy.context.scene.objects if ob.type=='MESH' and ob.get('zone')=='entry' and ob.data.materials and ob.data.materials[0].name=='cream')
bpy.ops.mesh.primitive_cube_add(size=1,location=P(1112,1062,2.0));door=bpy.context.object;door.name='Temporary entrance opening';door.dimensions=(5.6,27,4.8);door.rotation_euler.z=math.radians(68);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
mod=entry_wall.modifiers.new('Open guest passage','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=door;bpy.context.view_layer.objects.active=entry_wall;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(door,do_unlink=True)
# Apply physically visible ground tint. Exported material multiplier is restored by fix-materials87.py.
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
views=[('whole',(425,-145,300),(-35,10,0),43),('slides',(160,-185,125),(22,-77,8),48),('jumanji',(-80,-230,75),(-15,-96,5),48),('hotel',(180,105,83),(64,72,3),48),('wave',(100,165,100),(-8,83,1),43),('entrance',(213,-19,44),(92,4,5),48),('kart',(-145,175,73),(-81,100,0),48),('golf',(-122,-8,53),(-42,30,0),48),('surf',(115,12,51),(31,-2,3),48),('river',(-100,-130,90),(-12,-65,1),46),('overhead',(-22,10,620),(-22,10,0),42)]
c.location=views[0][1];c.rotation_euler=(Vector(views[0][2])-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=43
s['version']='8.7';s['accuracy']='Reference-matched reconstruction: satellite footprints and photographic visible routes/details. Heights, occluded connections, small sculpture surfaces and later changes remain approximate. Not surveyed or as-built.';s['imagery_date']='2025-03-23';s['imagery_source']='Esri World Imagery / Vantor Vivid Advanced (WV03); 0.31 m source pixels; stated geolocation accuracy 8.47 m.'
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'ORBIT_Aquaverse_Park_8.7.blend'),compress=True);print('MASTER_READY',flush=True)
bpy.ops.export_scene.gltf(filepath=str(ROOT/'ORBIT_Aquaverse_Park_8.7_uncompressed.glb'),export_format='GLB',export_cameras=False,export_lights=False,export_extras=True,export_apply=True,export_texcoords=True,export_normals=True,export_tangents=True,export_materials='EXPORT',export_image_format='JPEG',export_jpeg_quality=86)
meta=dict(version='8.7',title='Aquaverse reference-matched park reconstruction',zones=Z,features=F,featureCount=len(F),accuracy=s['accuracy'],sourceDate='2025-03-23',sourceResolutionMetres=.31,sourceStatedGeolocationAccuracyMetres=8.47,traceTransform=dict(pixelOrigin=[X0,Y0],metresPerPixel=S,yAxis='image down; Blender north up'),views=[dict(id=n,position=[p[0],p[2],-p[1]],target=[t[0],t[2],-t[1]],lens=l,image='models/renders87/'+n+'.jpg') for n,p,t,l in views])
for feature in F:
 if feature['id'] in ['onsen-pool', 'spa-room', 'onsen-service', 'welcome-office', 'guest-store', 'changing-hall', 'arrival-hall', 'west-pump-left', 'west-pump-right', 'west-store', 'north-service', 'kart-office', 'kart-pits']:feature['basis']='Visible footprint traced; facility use reconciled or inferred from the park map; height approximate.'
(ROOT/'park87-meta.json').write_text(json.dumps(meta,separators=(',',':')))
(ROOT/'park87-inventory.json').write_text(json.dumps(dict(features=F,basis=s['accuracy'],sourceDate='2025-03-23'),indent=2))
print('EXPORTED',len(F),len(s.objects),flush=True)

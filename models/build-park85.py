import bpy,math,random,json,os,time
from pathlib import Path
from mathutils import Vector
random.seed(85)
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
# SITE: no miniature plinth. Full-size continuous ground and real paths.
box((0,0,-1.8),(1800,1800,2),'lawn','landscape','landscape')
polygon([(-147,-121),(145,-121),(145,155),(-147,155)],-.7,'concrete')
box((0,-136,-.65),(600,13,.3),'asphalt','parking','paths');box((0,-120,-.62),(290,18,.2),'asphalt','parking','paths')
for i in range(56):box((-139+i*5,-120,-.48),(.1,16,.03),'line','parking','paths')
for x,y,w,d in [(-145,10,1,270),(145,10,1,270),(0,155,290,1)]:box((x,y,.15),(w,d,1.7),'cream')
zone('entry','Bamboo entrance',102,-105,'Steep bamboo entrance pavilion and the frontage guest-service buildings, reconstructed from photographs.')
zone('ghost','Ghostbusters slide complex',-86,-5,'Striped enclosed flumes, two red ride pods, green dome, access towers and closely spaced steel supports.')
zone('zombie','Zombieland',-62,-57,'Racing flumes, drop loop and broad green halfpipe within the connected main slide complex.')
zone('jumanji','Jumanji',-96,63,'Intertwined green flumes, yellow halfpipe and Jumanji launch platform traced from the overhead photograph.')
zone('river','Swallow Falls River',-39,40,'A landscaped winding river with pool coping, bridges and floating rings.')
zone('wave','Mega Wave Pool',76,44,'Curved wave-pool shoreline and the red three-screen stage, with striped parasols and cabanas.')
zone('hotel','Hotel Transylvania',85,-25,'Steel-framed interactive water playground with nine slide routes, tipping buckets, bridges and themed entry.')
zone('surf',"Surf’s Up",18,-19,'Double FlowRider sheet-wave surface with sloping side walls and viewing deck.')
zone('golf','Emoji Golf',-2,53,'Nine individual mini golf holes, landscaped paths and emoji markers.')
zone('kart','Gran Turismo Race Club',73,132,'Kart circuit with kerbs, tyre barriers, pits and small detailed karts. Track shape remains approximate.')
zone('food','Bamboo dining & guest facilities',34,-91,'Thatched bamboo halls, ticket counters, first aid, lockers, changing rooms and concessions.')
zone('bumper','Ghostbusters bumper cars',15,105,'Covered bumper-car attraction. The building location is inferred from public material.')
zone('onsen','Onsen & wellness',126,86,'Wellness facilities and small bathing pools; placement is inferred.')
zone('parking','Arrival & parking',54,-122,'Frontage road, parking bays and pedestrian entry.')
zone('backstage','Service buildings',-134,112,'Generic service-building exterior massing; hidden infrastructure is not represented.')
# MAIN STEEL STRUCTURE AND CONNECTED SLIDES
for x,y,h in [(-102,12,24),(-84,12,23),(-102,-10,24),(-84,-10,23)]:tower(x,y,10,9,h,'ghost')
platform(-93,13,31,11,24,'ghost');platform(-93,-10,31,10,23,'ghost')
for y in [-16,-4,7,19]:
 for x in [-110,-94,-78]:
  if y not in [-16,19] and x==-94:continue
  for k in range(15):cyl((x,y,k*1.5+.75),.21,1.5,'steel_yellow' if k%2 else 'steel_dark','ghost','rides')
 for x in [-110,-94]:
  for lev in [7,14,21]:beam((x,y,lev),(x+16,y,lev+7),.07,'steel_yellow','ghost','rides');beam((x+16,y,lev),(x,y,lev+7),.07,'steel_dark','ghost','rides')
flume('Proton Stream',[(-94,21,24),(-79,28,23),(-64,23,21),(-63,8,19),(-83,4,17),(-107,15,15),(-122,28,13),(-124,40,10)],1.55,['flume_white','flume_blue','flume_white','flume_cyan'],'ghost')
flume('Ghost Trap white black tube',[(-104,7,23),(-117,-7,22),(-110,-29,20),(-85,-36,18),(-63,-27,16),(-41,-24,13),(-22,-41,10)],1.15,['flume_white','flume_white','flume_black','flume_white','flume_yellow'],'ghost')
flume('Ghost Trap return',[(-22,-48,8),(-14,-57,6),(-26,-67,4),(-44,-66,1.7)],1.3,['flume_blue','flume_cyan','flume_white'],'ghost',False)
# large yellow double loop, a hollow raft channel with moulded rim
flume('Yellow raft spiral',[(-82,14,23),(-63,17,22),(-54,3,20),(-58,-10,18),(-75,-13,16),(-91,-2,14),(-83,12,12),(-68,12,10),(-60,0,8),(-66,-19,6),(-79,-28,2)],1.8,['flume_yellow'],'ghost',False)
# clear twin racing helices with close parallel paths
for lane in [0,1]:
 pts=[(-101+lane*2.6,-9,23),(-89+lane*2.6,-23,21)]
 for i in range(31):
  a=i*math.tau*2.2/30;rr=10+lane*2.5;pts.append((-55+rr*math.cos(a),-43+rr*math.sin(a),19-i*.48))
 pts+=[(-33+lane*2.8,-51,3),(-30+lane*2.8,-66,1.6)]
 flume('Slimer racing helix '+str(lane),pts,.72,['flume_cyan','flume_white','flume_cyan'],'ghost')
# red circular ride pods, open faces, custom logo silhouettes
for x,y,q in [(-80,-8,16.5),(-22,-42,10)]:
 v=[];N=48
 for yy in [y-4.5,y+4.5]:
  for j in range(N):a=j*math.tau/N;v.append((x+6*math.cos(a),yy,q+6*math.sin(a)))
 add(v,[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)],'flume_red','ghost','rides')
 add([(x,y-4.52,q)]+[(x+5.85*math.cos(j*math.tau/N),y-4.52,q+5.85*math.sin(j*math.tau/N)) for j in range(N)],[tuple(range(N+1))],'flume_black','ghost','rides')
 for ang in [i*math.pi/6 for i in range(12)]:beam((x+6.05*math.cos(ang),y-4.5,q+6.05*math.sin(ang)),(x+6.05*math.cos(ang),y+4.5,q+6.05*math.sin(ang)),.055,'steel_red','ghost','rides')
 # recognizable no-ghost roundel, all actual mesh
 ring=[(x+3.2*math.cos(j*math.tau/48),y-4.64,q+3.2*math.sin(j*math.tau/48)) for j in range(49)];pipe(ring,.38,'flume_red','ghost','rides',8,2)
 sphere((x,y-4.75,q+.7),(1.65,.12,2.4),'flume_white','ghost','rides',24,14)
 sphere((x-1.6,y-4.75,q-.6),(1.2,.12,.6),'flume_white','ghost','rides')
 sphere((x+1.6,y-4.75,q-.4),(1.1,.12,.65),'flume_white','ghost','rides')
 for dx in [-.55,.55]:sphere((x+dx,y-4.92,q+1.5),(.22,.07,.45),'flume_black','ghost','rides',12,8)
 beam((x-2.3,y-5,q-2.3),(x+2.3,y-5,q+2.3),.39,'flume_red','ghost','rides',10)
 for xx in [-4,4]:beam((x+xx,y,.1),(x+xx,y,q-4.7),.23,'steel_red','ghost','rides');beam((x+xx,y-3,.2),(x,y,q-4.7),.13,'steel_white','ghost','rides')
# green faceted ride dome, with architectural ribs instead of a toy sphere
sphere((-124,40,5),(14,14,14),'flume_green','ghost','rides',48,20)
for j in range(18):
 a=j*math.tau/18;pts=[(-124+14.1*math.cos(t)*math.cos(a),40+14.1*math.cos(t)*math.sin(a),5+14.1*math.sin(t)) for t in [k*math.pi/36 for k in range(19)]];pipe(pts,.075,'steel_green','ghost','rides',6,2)
for h in [5,9,13,16]:
 r=math.sqrt(max(0,14*14-(h-5)**2));pipe([(-124+r*math.cos(j*math.tau/50),40+r*math.sin(j*math.tau/50),h) for j in range(51)],.06,'steel_green','ghost','rides',6,2)
# ZOMBIELAND six-lane racing chute and drop-loop
for j in range(6):
 off=j*1.22
 flume('Zombie Chase lane '+str(j+1),[(-78+off,-10,22),(-73+off,-18,19),(-66+off,-26,12),(-59+off,-34,10),(-51+off,-42,3),(-43+off,-49,1.3)],.56,['flume_cyan' if j%2 else 'flume_white'],'zombie',False,support=j%2==0)
# broad green S-curve which feeds the high halfpipe
for j in [0,1]:
 pts=[(-92+j*3,-15,22),(-107+j*3,-26,21),(-111+j*3,-48,19),(-100+j*3,-61,18),(-84+j*3,-65,16),(-75+j*3,-52,14),(-80+j*3,-41,12),(-96+j*3,-42,10),(-105+j*3,-57,8),(-94+j*3,-73,6),(-64+j*3,-78,3)]
 flume('The Beast approach '+str(j),pts,1.35,['flume_green','flume_lime','flume_blue','flume_lime'],'zombie')
# wide surface halfpipe with a real curved ramp and raised lips

def halfpipe(x,y,w,length,height,z,base='flume_green',rotate=0):
 v=[];f=[];N=45;U=24
 for i in range(N+1):
  t=i/N
  for j in range(U+1):
   u=j/U*2-1;xx=u*w/2*(1+.1*t);yy=t*length;hh=1+height*t**2.7+1.3*abs(u)**5;v.append((x+xx*math.cos(rotate)-yy*math.sin(rotate),y+xx*math.sin(rotate)+yy*math.cos(rotate),hh))
 for i in range(N):
  for j in range(U):
   ids=(i*(U+1)+j,i*(U+1)+j+1,(i+1)*(U+1)+j+1,(i+1)*(U+1)+j)
   # actual black/yellow graphic streaks near the upper ramp
   color='flume_black' if i>27 and j%5==0 else 'flume_yellow' if i>27 and j%5==1 else base
   add([v[k] for k in ids],[(0,1,2,3)],color,z,'rides')
 for j in [0,U]:pipe([v[i*(U+1)+j] for i in range(0,N+1,2)],.09,'flume_lime' if base=='flume_green' else base,z,'rides',6,2)
 for i in range(5,N+1,5):
  for j in [0,U//2,U]:p=v[i*(U+1)+j];beam((p[0],p[1],.1),p,.16,'steel_dark',z,'rides')
halfpipe(-40,-82,24,24,20,'zombie',rotate=-math.pi/2)
# Double Tap narrow vertical loop
pts=[(-94,-9,29),(-94,-22,27),(-94,-32,12)]
for j in range(25):
 a=-math.pi/2+j*math.tau/24;pts.append((-94+6.5*math.cos(a),-35+j*.30,10+8*math.sin(a)))
pts += [(-92,-45,2.2),(-90,-63,1.4)]
flume('Double Tap',pts,.56,['flume_green','flume_white'],'zombie')
# JUMANJI: paths traced in the overhead operator image, no imaginary mountain.
tower(-91,68,12,9,12,'jumanji');roof(-91,68,15,11,14,16,'jumanji','wood');text('JUMANJI',(-91,62.3,13.1),2.1,'sign_gold','jumanji')
def jp(px,py,h):return (-91+(px-630)*.067,68-(py-280)*.067,h)
A=[(620,280,11.7),(570,350,11),(400,354,10.5),(270,375,10),(240,444,9),(330,483,8.5),(442,480,8),(507,430,7.4),(505,527,6.8),(405,579,6),(268,548,5.2),(216,455,4.7),(248,344,4.1),(354,311,3.5),(487,348,2.8),(826,338,1.2)]
C=[(673,281,11.7),(695,384,11),(694,510,10),(784,558,9.5),(889,499,8.5),(910,393,8),(994,315,7),(1012,220,6.2),(953,171,5.6),(841,157,5),(791,220,4.5),(845,282,4),(941,298,3.3),(980,348,1.2)]
flume('Jungle Stampede',[jp(*q) for q in A],1.05,['flume_green','flume_lime','flume_green','flume_cyan'],'jumanji')
flume('Viper',[jp(*q) for q in C],1.05,['flume_green','flume_green','flume_lime','flume_cyan'],'jumanji')
halfpipe(-91,73,13,26,18,'jumanji','flume_yellow',rotate=math.pi/2)
for i in range(7):sphere((-122+random.uniform(-2,2),72+random.uniform(-4,4),16+random.uniform(-2,4)),(3.5,3,4.2),'rock','jumanji','rides',20,13,.12)
# small sculpted face above the yellow ramp, actual facial volumes rather than a mountain blob
sphere((-123,69,22),(3.3,2.8,3.5),'rock','jumanji','rides',24,16,.06)
sphere((-123,66.7,21.6),(2,1,1.8),'rock_dark','jumanji','rides')
for dx in [-1.15,1.15]:sphere((-123+dx,66.6,23),(.8,.5,.45),'rock_dark','jumanji','rides')
# POOLS AND RIVER
wave_outline=[(28,15),(32,0),(46,-5),(67,-4),(89,-3),(110,5),(120,20),(121,40),(115,59),(105,74),(99,90),(54,90),(49,77),(40,66),(29,51),(25,34)]
wave=smooth([(x,y,0) for x,y in wave_outline],8,True);wave2=[(p.x,p.y) for p in wave]
polygon([(75+(x-75)*1.13,43+(y-43)*1.13) for x,y in wave2],-.44,'wet_deck','wave')
polygon(wave2,-.72,'pool_tiles','wave','water');polygon(wave2,-.13,'water','wave','water');pipe([(x,y,-.08) for x,y in wave2],.32,'cream','wave','paths',8,2)
# shallow-edge waves, each a tapered broken strip rather than a flat painted line
for k in range(5):
 pts=[(33+83*j/60,9+k*4+math.sin(j/60*math.pi)*4,-.08+.018*math.sin(j)) for j in range(61)]
 pipe(pts,.025+(.004*k),'foam','wave','water',5,1)
# red movie stage with three real screen apertures and roof trusses
box((76,96,3),(58,13,7),'flume_red','wave')
for x,w,label,rect in [(54,14,'left',(.327,.55,.405,.66)),(76,22,'centre',(.414,.55,.561,.665)),(98,14,'right',(.572,.55,.646,.66))]:
 box((x,88.8,8),(w,1,12),'steel_dark','wave');box((x,88.15,8),(w-1,.1,9.5),'screen','wave')
 u1,v1,u2,v2=rect;add([(x-w/2+.5,88.06,3.25),(x+w/2-.5,88.06,3.25),(x+w/2-.5,88.06,12.75),(x-w/2+.5,88.06,12.75)],[(0,1,2,3)],'screen_'+label,'wave','amenities',[(u1,v1),(u2,v1),(u2,v2),(u1,v2)])
 for xx in [x-w/2,x+w/2]:beam((xx,88,1),(xx,88,16),.10,'steel_white','wave')
 for zz in [2,6,10,14]:
  u1,v1,u2,v2=rect;add([(x-w/2+.5,88.06,3.25),(x+w/2-.5,88.06,3.25),(x+w/2-.5,88.06,12.75),(x-w/2+.5,88.06,12.75)],[(0,1,2,3)],'screen_'+label,'wave','amenities',[(u1,v1),(u2,v1),(u2,v2),(u1,v2)])
 for xx in [x-w/2,x+w/2]:beam((xx-.5,88,zz),(xx+.5,88,zz+3),.04,'steel_white','wave')
box((76,90,16),(66,3,.7),'flume_red','wave');text('COLUMBIA PICTURES',(76,88.2,15.4),1.5,'flume_white','wave');text('AQUAVERSE',(76,87.9,1.3),3.8,'flume_white','wave')
# marquee stars (mesh) at both corners and small star frieze

def star(x,y,z,r,m,zone):
 pts=[(x+(r if j%2==0 else r*.42)*math.cos(math.pi/2+j*math.pi/5),y,z+(r if j%2==0 else r*.42)*math.sin(math.pi/2+j*math.pi/5)) for j in range(10)];add(pts,[tuple(range(10))],m,zone)
for x in [41,111]:star(x,88,16,3.6,'sign_gold','wave')
# main river is a properly flat, bounded channel around the ride complex
river=[(-130,-64),(-139,-35),(-137,4),(-139,45),(-134,82),(-108,99),(-76,99),(-52,85),(-40,61),(-36,30),(-35,7),(-15,-14),(-20,-51),(-40,-69),(-70,-74),(-105,-74)]
ribbon(river,8.8,-.35,'pool_coping','river');ribbon(river,6.5,-.16,'water','river','water');
for off in [-1,1]:
 P=smooth([(x,y,0) for x,y in river],8,True);bank=[]
 for i,p in enumerate(P):
  t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();u=Vector((-t.y,t.x,0));q=p+u*3.4*off;bank.append((q.x,q.y,-.05))
 pipe(bank,.12,'cream','river','paths',6,2)
# little Jumanji runout and Hotel pool with actual water-play scaffold
polygon([(-83,72),(-56,72),(-56,52),(-68,48),(-81,53)],-.2,'water','jumanji','water')
hotel_outline=[(51,-14),(50,-34),(59,-49),(80,-55),(106,-51),(126,-39),(130,-20),(121,-4),(104,3),(82,3),(64,-3)]
P=smooth([(x,y,0) for x,y in hotel_outline],8,True);hp=[(v.x,v.y) for v in P];polygon(hp,-.7,'pool_tiles','hotel','water');polygon(hp,-.16,'water','hotel','water');pipe([(x,y,-.04) for x,y in hp],.28,'cream','hotel','paths',8,2)
# The play structure is a network of open frames and decks, not a castle.
for i,(x,y,h) in enumerate([(65,-25,8),(76,-33,10),(87,-20,11),(98,-31,9),(111,-21,8),(89,-41,7)]):
 for a in [-2.5,2.5]:
  for b in [-2.5,2.5]:beam((x+a,y+b,-.3),(x+a,y+b,h+2),.14,['flume_pink','flume_lime','flume_cyan','flume_orange'][i%4],'hotel','rides')
 platform(x,y,5.5,5.5,h,'hotel');roof(x,y,6,6,h+2,h+4,'hotel','flume_purple')
 # sculptural tipping bucket / creature at the top
 cyl((x,y,h+4.4),1.65,2.4,'flume_lime','hotel','rides',rt=2.0,N=20)
 for dx in [-.6,.6]:sphere((x+dx,y-1.8,h+4.8),(.4,.2,.45),'flume_white','hotel','rides');sphere((x+dx,y-2,h+4.8),(.2,.1,.25),'flume_black','hotel','rides')
for x1,y1,x2,y2,h in [(65,-25,76,-33,8),(76,-33,89,-41,7),(76,-33,87,-20,9),(87,-20,98,-31,9),(98,-31,111,-21,8)]:
 A=Vector((x1,y1,h));C=Vector((x2,y2,h));d=C-A;n=d.cross(Vector((0,0,1))).normalized()
 add([tuple(A+n),tuple(A-n),tuple(C-n),tuple(C+n)],[(0,1,2,3)],'steel_blue','hotel','rides')
 for sign in [-1,1]:railing(A+n*sign,C+n*sign,1,'hotel','flume_cyan')
for i in range(9):
 a=i*math.tau/9;x=88+31*math.cos(a);y=-27+19*math.sin(a);sx=88+14*math.cos(a);sy=-27+8*math.sin(a)
 pts=[(sx,sy,8+i%3),(88+21*math.cos(a+.6),-27+13*math.sin(a+.6),6),(88+28*math.cos(a+.3),-27+18*math.sin(a+.3),3),(x,y,.6)]
 flume('Transylvania slide '+str(i+1),pts,.63,['flume_pink','flume_purple'] if i%3==0 else ['flume_orange','flume_yellow'] if i%3==1 else ['flume_cyan','flume_white'],'hotel',closed=i%3==0)
# blue octopus entry arch: tentacles and actual eyes
sphere((85,-54,5.5),(2.8,1.4,2.8),'flume_blue','hotel','rides',28,18)
for dx in [-1.1,1.1]:sphere((85+dx,-55.25,5.9),(1,.28,1.5),'flume_white','hotel','rides');sphere((85+dx,-55.55,5.6),(.4,.13,.7),'flume_black','hotel','rides')
for sign in [-1,1]:
 pipe([(85+sign*1.5,-54,4.8),(85+sign*4,-55,3),(85+sign*5,-56,1),(85+sign*4.5,-57,.1)],.65,'flume_blue','hotel','rides',14,12)
 for k in range(9):sphere((85+sign*(2.4+k*.28),-55.8,4.2-k*.44),(.21,.09,.21),'flume_pink','hotel','rides',10,6)
text('HOTEL TRANSYLVANIA',(85,-55.8,4.4),.95,'sign_gold','hotel')
# FLOWRIDER: a broad contiguous curved sheet with side rails and gutters
for lane in [-1,1]:
 x=19+lane*6.4;v=[]
 for i in range(31):
  t=i/30;y=-36+t*26;h=.3+4*math.sin(t*math.pi/2)**3
  for j in range(9):v.append((x-5.8+j*1.45,y,h))
 add(v,[(i*9+j,i*9+j+1,(i+1)*9+j+1,(i+1)*9+j) for i in range(30) for j in range(8)],'water','surf','water')
 for dx in [-6,6]:pipe([(x+dx,-36,.6),(x+dx,-20,1.7),(x+dx,-10,4.6)],.3,'cream','surf','rides',8,10)
 for k in range(9):pipe([(x-5.5,-35+k*2.8,.32+4*math.sin(k/9*math.pi/2)**3),(x+5.5,-35+k*2.8,.32+4*math.sin(k/9*math.pi/2)**3)],.018,'foam','surf','water',4,1)
box((19,-8,4.4),(28,3,1.5),'flume_blue','surf');text("SURF'S UP",(19,-9.7,5),2,'flume_yellow','surf')
platform(19,-4,30,6,3.8,'surf')
# BAMBOO ENTRANCE AND FRONTAGE
roof(106,-103,23,25,4.2,19,'entry')
# dense slim bamboo screen strips and open entrance, with a steep triangular sign
for side in [-1,1]:
 for i in range(25):
  t=.14+i*.034;x=106+side*11.4*t;h=19-(19-4.2)*t
  beam((x,-115.7,1),(x,-115.7,h),.055,'bamboo','entry')
add([(99,-116,7),(113,-116,7),(106,-116,16)],[(0,1,2)],'steel_dark','entry')
text('COLUMBIA PICTURES',(106,-116.15,10.6),.65,'flume_white','entry');text('AQUAVERSE',(106,-116.2,9.1),1.36,'flume_white','entry');text('MOVIE THEME PARK THAILAND',(106,-116.2,8.1),.40,'flume_white','entry')
for x in [96,116]:
 cyl((x,-116,1.2),.75,2.4,'steel_green','entry');sphere((x,-116,4),(0.42,.38,1.4),'sign_gold','entry');sphere((x,-116,5.6),(.42,.4,.46),'sign_gold','entry');beam((x,-116,4.5),(x+.6,-116,6.6),.14,'sign_gold','entry')
# long thatched dining hall immediately inside frontage
roof(34,-96,77,17,3.8,10.4,'food')
for xx in range(-3,74,4):beam((xx,-104.5,.1),(xx,-104.5,3.8),.10,'bamboo','food')
text('COLUMBIA PICTURES AQUAVERSE',(34,-104.8,4),1.4,'flume_white','food')
# tensile frontage canopies, not flat cuboids
for x in [-105,-90,-75,-60,-45,-30,-15,0,15,30,45,60,75]:
 v=[]
 for j in range(15):
  a=j/14*2-1
  for k in range(12):
   b=k/11*2-1;v.append((x+a*7.5,-109+b*5,3.2+3.6*(1-abs(a))*(1-abs(b))))
 add(v,[(j*12+k,j*12+k+1,(j+1)*12+k+1,(j+1)*12+k) for j in range(14) for k in range(11)],'fabric_white','food')
 for dx in [-7.4,7.4]:beam((x+dx,-113.8,.1),(x+dx,-113.8,3.3),.055,'steel_white','food')
 box((x,-107.8,1),(11,2.5,2),'wood','food')
# changing/lockers and service halls with pitched roofs and visible door/window rhythm
for x,y,w,d,h,z,n in [(128,-76,27,23,4.5,'entry','LOCKERS & CHANGING'),(123,-100,15,12,3.2,'entry','GUEST SERVICES'),(6,-73,20,11,4,'food','FIREHOUSE GRILL'),(127,32,17,12,4,'food','TIKI BAR'),(-134,116,19,32,4,'backstage','SERVICE')]:
 box((x,y,h/2-.3),(w,d,h),'cream',z);roof(x,y,w+1,d+1,h, h+3,z,'wood')
 for i in range(max(1,int(w/4))):
  xx=x-w/2+2+i*4;box((xx,y-d/2-.03,1.8),(2,.08,2.4),'glass',z)
 text(n,(x,y-d/2-.15,h-.5),.65,'flume_white',z)
# EMOJI GOLF: nine different curved greens and kerbs
for i in range(9):
 x=-13+(i%3)*10;y=36+(i//3)*11;pts=[(x-3,y-4),(x+2,y-5),(x+3,y-2),(x+2,y+4),(x-3,y+4),(x-4,y)]
 P=smooth([(a,b,0) for a,b in pts],5,True);polygon([(p.x,p.y) for p in P],-.2,'leaf','golf','rides');pipe([(p.x,p.y,-.08) for p in P],.14,'cream','golf','rides',6,2)
 sphere((x, y,1.25),(1.0,1.0,1.0),'flume_yellow','golf','rides',22,15)
 for dx in [-.32,.32]:sphere((x+dx,y-.91,1.4),(.14,.07,.2),'flume_black','golf','rides',10,6)
 pipe([(x-.4,y-.91,.95),(x,y-1.01,.79),(x+.4,y-.91,.95)],.05,'flume_black','golf','rides',6,4)
 cyl((x,y+2.4,-.1),.14,.1,'flume_black','golf','rides');beam((x,y+2.4,.1),(x,y+2.4,1.1),.025,'steel_white','golf','rides')
# KART TRACK rear: asphalt flat mesh, striped kerbs and tyre barriers
track=[(24,132),(28,144),(45,147),(57,138),(71,142),(96,145),(122,140),(128,128),(119,115),(96,116),(86,127),(72,128),(58,117),(43,119),(35,127)]
ribbon(track,8,-.45,'line','kart','paths');ribbon(track,6.7,-.38,'asphalt','kart','rides')
TP=smooth([(x,y,0) for x,y in track],8,True)
for i,p in enumerate(TP):
 if i%4==0:
  t=(TP[min(i+1,len(TP)-1)]-TP[max(i-1,0)]).normalized();n=Vector((-t.y,t.x,0))
  for side in [-1,1]:
   q=p+n*4.1*side;cyl((q.x,q.y,-.05),.42,.52,'flume_red' if (i//4)%2 else 'flume_white','kart','rides',N=10)
roof(74,109,33,9,3.4,5.5,'kart','steel_green');text('GRAN TURISMO',(74,104.3,3.9),1.2,'flume_white','kart')
# detailed compact karts with four tyres and visible seat / steering wheel
for i in range(7):
 p=TP[i*14%len(TP)];x,y=p.x,p.y
 box((x,y,.15),(1.1,2,.25),'flume_red' if i%2 else 'flume_yellow','kart','rides');box((x,y-.2,.55),(.65,.8,.6),'flume_black','kart','rides')
 for xx in [-.7,.7]:
  for yy in [-.65,.65]:sphere((x+xx,y+yy,.15),(.22,.3,.3),'flume_black','kart','rides',12,8)
 pipe([(x+.22*math.cos(j*math.tau/12),y+.45,.8+.22*math.sin(j*math.tau/12)) for j in range(13)],.035,'steel_dark','kart','rides',5,1)
# bumper cars and wellness, spatial positions explicitly inferred
roof(9,107,31,22,4.5,8.5,'bumper','steel_blue');box((9,107,-.2),(31,22,.3),'steel_dark','bumper')
for x,y in [(-1,102),(9,109),(17,101),(3,115),(20,114)]:
 sphere((x,y,.4),(1.4,1.8,.65),'flume_cyan','bumper','rides');sphere((x,y,1),(0.8,1.1,.5),'flume_black','bumper','rides');beam((x,y,.7),(x,y,4.2),.025,'steel_white','bumper','rides')
roof(130,85,23,19,3.6,7,'onsen');
for x,y in [(122,69),(134,69)]:polygon(oval(x,y,4.3,3.4),-.12,'water','onsen','water');pipe([(a,b,-.05) for a,b in oval(x,y,4.5,3.6)],.32,'rock','onsen')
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
# layered planting beds, palms and shrubs in space not occupied by pools/rides
palm_positions=[]
for side in [-1,1]:
 for i in range(32):palm_positions.append((side*(139+random.uniform(-2,2)),-104+i*7.8,random.uniform(.8,1.3),random.random()*math.tau))
for i in range(30):palm_positions.append((-135+i*9.1,-101+random.uniform(-3,2),random.uniform(.8,1.25),random.random()*math.tau))
for i in range(58):
 x,y=random.choice([(-119,-48),(-42,-61),(-22,15),(7,11),(25,70),(127,0),(-52,101),(-126,93),(109,-72),(47,-59)])
 palm_positions.append((x+random.uniform(-6,6),y+random.uniform(-5,5),random.uniform(.75,1.2),random.random()*math.tau))
for i in range(70):
 x,y=random.choice([(-124,-18),(-33,-61),(-27,19),(4,18),(25,75),(131,7),(-52,100),(-127,91),(112,-70),(43,-59)]);x+=random.uniform(-8,8);y+=random.uniform(-6,6)
 sphere((x,y,random.uniform(.2,.7)),(random.uniform(.7,1.8),random.uniform(.7,1.8),random.uniform(.5,1.4)),'leaf_dark' if i%2 else 'leaf','landscape','landscape',12,8,.15)
# Pool furniture: moulded lounge chairs, folded fabric, striped square parasols and framed cabanas.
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
for y in range(11,83,7):
 for x in [20,128]:
  umbrella(x,y);chair(x-1.2,y-1.8,math.pi/2 if x<50 else -math.pi/2);chair(x+1,y-1.8,math.pi/2 if x<50 else -math.pi/2)
for x in range(43,120,6):
 for y in [-9,-16]:umbrella(x,y);chair(x-1,y-2);chair(x+1,y-2)
for y in [-63,-70,-77]:
 for x in range(61,127,4):chair(x,y)
for x,y in [(30,87),(38,95),(20,76),(129,52),(129,62),(129,75),(51,-62),(42,-67)]:
 roof(x,y,5,5,2.7,4.8,'wave','fabric_yellow');box((x,y,.5),(4,3,.65),'cushion','wave')
# cafe tables and service poles
for x in range(1,73,8):
 for y in [-84,-91]:
  umbrella(x,y,'food',1.7);cyl((x,y,.72),.8,.08,'wood','food');beam((x,y,.1),(x,y,.7),.06,'steel_dark','food')
# lifeguard chairs and bridge details, not a safety-control system
for x,y in [(42,91),(109,90),(24,20),(125,20)]:
 platform(x,y,2,2,2.2,'wave');roof(x,y,3,3,4,4.5,'wave','fabric_yellow')
for x,y in [(-30,-61),(-36,29),(-130,95)]:
 box((x,y,.45),(4,11,.35),'wood','river');railing((x-2,y-5,.7),(x-2,y+5,.7),1,'river','bamboo');railing((x+2,y-5,.7),(x+2,y+5,.7),1,'river','bamboo')
# floating rings: torus-like real meshes, scattered only inside pool boundary
from mathutils.geometry import tessellate_polygon
from mathutils.bvhtree import BVHTree
def inside(x,y,poly):
 odd=False;j=len(poly)-1
 for i,(a,b) in enumerate(poly):
  c,d=poly[j]
  if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:odd=not odd
  j=i
 return odd
for i in range(70):
 x=random.uniform(30,116);y=random.uniform(3,84)
 if not inside(x,y,wave2):continue
 N=16;K=8;v=[]
 for a in range(N):
  A=a*math.tau/N
  for b in range(K):
   q=b*math.tau/K;rr=.56+.15*math.cos(q);v.append((x+rr*math.cos(A),y+rr*math.sin(A),.04+.15*math.sin(q)))
 add(v,[(a*K+b,a*K+(b+1)%K,((a+1)%N)*K+(b+1)%K,((a+1)%N)*K+b) for a in range(N) for b in range(K)],'fabric_white' if i%3 else 'flume_blue','wave','water')
# Build smooth meshes with UVs; repeated palms share their mesh datablocks.
# Photographic-scale planting beds interrupt the paving and conceal ground-level service frames.
for x,y,a,b in [(-122,15,8,23),(-113,-45,10,15),(-51,-54,7,9),(-72,-3,10,12),(-17,31,8,13),(10,31,6,13),(18,72,5,12),(-58,119,55,18),(5,132,12,16),(1,-79,12,5),(49,-61,7,4),(132,-63,5,12)]:
 polygon(oval(x,y,a,b,40),-.43,'soil','landscape','landscape')
 for i in range(max(10,int(a*b/5))):
  ang=random.random()*math.tau;rr=math.sqrt(random.random());xx=x+math.cos(ang)*a*rr;yy=y+math.sin(ang)*b*rr
  sphere((xx,yy,.1),(random.uniform(.5,1.3),random.uniform(.6,1.4),random.uniform(.4,1.1)),'leaf_dark' if i%3 else 'leaf','landscape','landscape',12,7,.2)
# A broadleaf prototype contains individually modelled leaves on branching wood.
tree_meshes=[];tree_positions=[]
for j in range(85):
 x=random.uniform(-215,210);y=random.choice([-165,180])+random.uniform(-20,20);tree_positions.append((x,y,random.uniform(.8,1.6),random.random()*math.tau))
for j in range(45):
 x=random.choice([-162,163])+random.uniform(-10,10);y=random.uniform(-130,166);tree_positions.append((x,y,random.uniform(.9,1.5),random.random()*math.tau))
for p in [(-16,110),(-25,124),(-5,111),(-55,121),(-71,117),(17,95),(-132,121),(-42,6),(16,70),(137,8),(133,-82)]:tree_positions.append((*p,random.uniform(.7,1),random.random()*math.tau))
beam((0,0,0),(.4,.1,6),.32,'palm_bark','tree_asset','landscape',10)
for j in range(14):
 a=j*2.4;rr=random.uniform(2.4,4.8);tip=Vector((math.cos(a)*rr,math.sin(a)*rr,random.uniform(6,10)));start=Vector((.3,0,3+j*.15));beam(start,tip,.11,'wood','tree_asset','landscape',7)
 for k in range(130):
  d=Vector((random.uniform(-2,2),random.uniform(-2,2),random.uniform(-1,1.8)));P=tip+d;v=Vector((random.uniform(.12,.23),0,random.uniform(-.06,.12)));w=Vector((0,random.uniform(.08,.18),random.uniform(-.07,.1)));add([tuple(P-v),tuple(P+w),tuple(P+v),tuple(P-w)],[(0,1,2,3)],['leaf','leaf_dark','leaf_light'][(j+k)%3],'tree_asset','landscape')

print('ASSEMBLING',len(B),'material groups',flush=True)
palm_meshes=[]
for (zone_id,layer,material),(verts,faces,uv) in B.items():
 if not verts:continue
 mesh=bpy.data.meshes.new(zone_id+'_'+material);mesh.from_pydata(verts,[],faces);mesh.update();ob=bpy.data.objects.new(zone_id+' / '+material,mesh);bpy.context.collection.objects.link(ob);mesh.materials.append(M[material]);ob['zone']=zone_id;ob['layer']=layer
 # Avoid flat faceting on round tubing, leaves and palms. Auto-smooth by geometric face angle is unnecessary on separate material groups.
 for f in mesh.polygons:f.use_smooth=material not in ['concrete','wet_deck','cream','asphalt','line','screen','wood','thatch']
 uvdata=mesh.uv_layers.new(name='UVMap').data
 for loop in mesh.loops:uvdata[loop.index].uv=uv[loop.vertex_index]
 if zone_id=='palm_asset':palm_meshes.append(ob)
 if zone_id=='tree_asset':tree_meshes.append(ob)
for x,y,s,a in palm_positions:
 for base in palm_meshes:
  ob=bpy.data.objects.new('Palm / '+base.name,base.data);bpy.context.collection.objects.link(ob);ob.location=(x,y,-.45);ob.scale=(s,s,s);ob.rotation_euler.z=a;ob['zone']='landscape';ob['layer']='landscape'
for base in palm_meshes:bpy.data.objects.remove(base,do_unlink=True)
for x,y,s,a in tree_positions:
 for base in tree_meshes:
  ob=bpy.data.objects.new('Tree / '+base.name,base.data);bpy.context.collection.objects.link(ob);ob.location=(x,y,-.45);ob.scale=(s,s,s);ob.rotation_euler.z=a;ob['zone']='landscape';ob['layer']='landscape'
for base in tree_meshes:bpy.data.objects.remove(base,do_unlink=True)
# Surrounding tree line: dense mature canopies around the perimeter, with irregular layered crowns.
# Local site models remain inspectable without inventing distant buildings.
# Final landscape refinement
# Correct landscape scale and colour; photographic texture is measured in broad ground patches.
m=bpy.data.materials['lawn'];nt=m.node_tree;p=nt.nodes.get('Principled BSDF');old=p.inputs['Base Color'].links[0].from_socket;mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(.28,.72,.23,1);nt.links.new(old,mix.inputs[1]);nt.links.new(mix.outputs[0],p.inputs['Base Color'])
for mesh in bpy.data.meshes:
 if mesh.name.startswith('landscape_lawn') and mesh.uv_layers.active:
  for uv in mesh.uv_layers.active.data:uv.uv*=.075
# Dense staggered tree belt, using shared leaf/branch geometry.
random.seed(185)
for ob in list(bpy.context.scene.objects):
 if ob.name.startswith('Tree /'):
  new=ob.copy();new.data=ob.data;bpy.context.collection.objects.link(new);new.location.x+=random.uniform(-8,8);new.location.y+=random.uniform(-8,8);new.rotation_euler.z+=random.uniform(-1,1);new.scale*=random.uniform(.85,1.3)

# Export text curves to actual mesh for portable GLB geometry.
bpy.ops.object.select_all(action='DESELECT')
for ob in bpy.context.scene.objects:
 if ob.type=='FONT':ob.select_set(True)
if bpy.context.selected_objects:
 bpy.context.view_layer.objects.active=bpy.context.selected_objects[0];bpy.ops.object.convert(target='MESH')
# Physical daylight with a proper sky and soft sun shadows.
world=bpy.data.worlds.new('Bang Saray daylight');world.use_nodes=True;bpy.context.scene.world=world;nt=world.node_tree;nt.nodes.clear();sky=nt.nodes.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_elevation=math.radians(43);sky.sun_rotation=math.radians(135);sky.altitude=25;sky.air_density=1.1;sky.dust_density=1.6;sky.ozone_density=1;bg=nt.nodes.new('ShaderNodeBackground');bg.inputs['Strength'].default_value=.06;out=nt.nodes.new('ShaderNodeOutputWorld');nt.links.new(sky.outputs[0],bg.inputs[0]);nt.links.new(bg.outputs[0],out.inputs[0])
bpy.ops.object.light_add(type='SUN',location=(-100,-100,200));sun=bpy.context.object;sun.name='Tropical afternoon sun';sun.data.energy=2.8;sun.data.angle=math.radians(2.2);sun.rotation_euler=(math.radians(28),math.radians(-28),math.radians(-35))
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=40;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.055;scene.cycles.use_denoising=False;scene.cycles.max_bounces=5;scene.cycles.transparent_max_bounces=5;scene.cycles.transmission_bounces=3;scene.render.resolution_x=1600;scene.render.resolution_y=1050;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=90;scene.view_settings.exposure=.1;scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.render.film_transparent=False
bpy.ops.object.camera_add();camera=bpy.context.object;camera.name='ORBIT park camera';scene.camera=camera;camera.data.type='PERSP';camera.data.lens=42;camera.data.clip_end=3000

def camera_at(pos,target,lens=42):camera.location=pos;camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.lens=lens
camera_at((300,-420,315),(0,10,1),43)
# All textures packed; keep both an editable master and a portable material-textured mesh.
bpy.ops.file.pack_all();scene['accuracy']='Photo-based visual reconstruction. Dimensions and unseen geometry remain approximate; not surveyed or as-built.';scene['version']='8.5';scene['sources']='Official park map; Tourism Authority photograph; operator Jumanji overhead; current attraction photographs; Poly Haven CC0 concrete and palm-bark materials.'
blend=ROOT/'ORBIT_Aquaverse_Park_8.5.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)
print('SAVED_BLEND',blend.stat().st_size,flush=True)
bpy.ops.export_scene.gltf(filepath=str(ROOT/'ORBIT_Aquaverse_Park_8.5.glb'),export_format='GLB',export_cameras=False,export_lights=False,export_extras=True,export_apply=True,export_texcoords=True,export_normals=True,export_tangents=True,export_materials='EXPORT',export_image_format='JPEG',export_jpeg_quality=82)
metadata={'version':'8.5','title':'Aquaverse photo-based park reconstruction','zones':Z,'accuracy':'Visual reconstruction from public references. Dimensions and unobserved geometry are approximate.','palmInstances':len(palm_positions),'sceneObjects':len(bpy.context.scene.objects),'sourcePhotos':['../media/aerial-reference.jpeg','../media/park-map-reference.webp'],'views':[]}
views=[('whole',(300,-420,315),(0,10,1),43),('slides',(-210,-240,145),(-74,-5,10),50),('jumanji',(-178,-5,91),(-94,64,8),50),('hotel',(175,-155,75),(88,-25,5),52),('wave',(188,-52,72),(76,48,1),48),('entrance',(151,-193,51),(98,-100,7),55),('overhead',(0,-10,480),(0,10,0),42)]
(ROOT/'park85-meta.json').write_text(json.dumps(metadata,ensure_ascii=False,separators=(',',':')))
print('Master exported. Run render-park85.py for the saved views.',flush=True)

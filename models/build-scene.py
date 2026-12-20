import json,math,random
from pathlib import Path
random.seed(82)
root=Path(__file__).parent
O=[];Z=[]
def zone(id,name,x,z,desc):Z.append(dict(id=id,name=name,position=[x,8,z],description=desc))
def obj(t,n,p,c,zone='site',layer='amenities',**kw):
 O.append(dict(type=t,name=n,position=p,color=c,zone=zone,layer=layer,**kw))
def box(n,p,s,c,z='site',l='amenities',rot=0):obj('box',n,p,c,z,l,size=s,rotation=rot)
def cyl(n,p,r,h,c,z='site',l='amenities',r2=None):obj('cylinder',n,p,c,z,l,radius=r,radiusTop=r if r2 is None else r2,height=h)
def ball(n,p,s,c,z='site',l='landscape'):obj('sphere',n,p,c,z,l,size=s)
def path(n,pts,r,c,z='site',l='rides',closed=False):obj('tube',n,[0,0,0],c,z,l,points=pts,radius=r,closed=closed)
def poly(n,pts,h,c,z='site',l='water',e=.1):obj('polygon',n,[0,h,0],c,z,l,points=pts,depth=e)
def ellipse(cx,cz,rx,rz,n=48):return [[cx+rx*math.cos(i*2*math.pi/n),cz+rz*math.sin(i*2*math.pi/n)] for i in range(n)]
def rectpool(n,x,z,w,d,group):
 poly(n+' coping',ellipse(x,z,w/2+1.6,d/2+1.6),.45,'#e8e6d7',group,'paths',.4)
 poly(n,ellipse(x,z,w/2,d/2),.66,'#42bfd2',group)
def building(n,x,z,w,d,h,c='#ece0c5',group='site'):
 box(n,[x,h/2+.3,z],[w,h,d],c,group);box(n+' roof',[x,h+.65,z],[w+1.2,.75,d+1.2],'#667e89',group)
def slide(n,pts,c,group,r=1.25):
 path(n,pts,r,c,group)
 # pale inner line gives the open flume a visible channel
 path(n+' channel',[[x,y+.52,z] for x,y,z in pts],r*.61,'#d3ecdf' if c=='#26a65b' else '#edf4e4',group)
 for i,p in enumerate(pts):
  if i%2==0 and p[1]>4:cyl(n+' support',[p[0],p[1]/2,p[2]],.26,p[1],'#9aa8b0',group)
def tower(n,x,z,h,group):
 for a in [-3.5,3.5]:
  for b in [-3.5,3.5]:box(n+' column',[x+a,h/2,z+b],[.5,h,.5],'#aab7bc',group,'rides')
 for level in range(4,int(h),4):
  box(n+' landing',[x,level,z],[8,.45,8],'#d3b88b',group,'rides')
  for k in [-3.5,3.5]:path(n+' cross brace',[[x-3.5,level,z+k],[x+3.5,level+3.6,z+k]],.15,'#879ba5',group)
 box(n+' top deck',[x,h,z],[10,.6,10],'#e5d8b5',group,'rides');box(n+' shade',[x,h+3,z],[12,.3,12],'#eee5d0',group,'rides')
 # staircase zigzags inside tower
 for j in range(int(h/3)):
  path(n+' stair',[[x-3 if j%2==0 else x+3,j*3,z-2.5],[x+3 if j%2==0 else x-3,j*3+3,z+2.5]],.65,'#99a6a7',group)
def palm(x,z,h=9):
 path('Palm trunk',[[x,0,z],[x+.2,h*.6,z],[x+.7,h,z+.2]],.32,'#9a7952','landscape','landscape')
 for j in range(5):
  a=j*math.tau/5;path('Palm frond',[[x+.7,h,z+.2],[x+math.cos(a)*2,h+1,z+math.sin(a)*2],[x+math.cos(a)*4,h-.5,z+math.sin(a)*4]],.48,'#43855a','landscape','landscape')
def umbrella(x,z,group='site'):
 cyl('Parasol pole',[x,1.6,z],.09,3.2,'#b6b8aa',group);cyl('Parasol canopy',[x,3.3,z],2.2,.65,random.choice(['#e2be83','#d9cbb4','#b4d9cc']),group,r2=.15)
def cabana(x,z,group='wave'):
 for a in [-2,2]:
  for b in [-2,2]:box('Cabana post',[x+a,1.8,z+b],[.17,3.6,.17],'#a78757',group)
 cyl('Cabana roof',[x,4,z],3.7,1.7,'#a68e65',group,r2=.1)
 box('Cabana day bed',[x,.65,z],[3.5,.55,3],'#ebe5cf',group)
# base / roads / edges
box('Presentation plinth',[0,-2.4,7],[325,4,416],'#9db6a4','site','landscape')
box('Park lawn',[0,-.25,-12],[299,.5,349],'#89b58c','site','landscape')
box('Entry forecourt',[33,.06,142],[235,.15,38],'#e4d5b7','entry','paths')
box('Arrival road',[0,.03,188],[325,.12,14],'#647678','parking','paths')
box('Parking asphalt',[0,.05,165],[290,.12,27],'#84918a','parking','paths')
for x in range(-135,136,9):
 box('Parking bay line',[x,.15,165],[.16,.05,23],'#e7e8d7','parking','paths')
 if random.random()>.22:
  box('Parked car',[x+3.5,1,random.choice([159,172])],[3.6,1.8,6.2],random.choice(['#e9e8e1','#496c83','#bfa48a','#596a6a']),'parking');box('Car glass',[x+3.5,2,random.choice([159,172])],[2.8,.35,2.5],'#314652','parking')
for x,z,w,d in [(-150,-10,2,350),(150,-10,2,350),(0,-187,300,2)]:box('Perimeter wall',[x,1.2,z],[w,2.4,d],'#c0b89c','site','amenities')
# paths
for name,pts,r in [('Main promenade',[[103,.2,137],[90,.2,112],[42,.2,97],[8,.2,65],[-25,.2,15],[-30,.2,-68],[30,.2,-110],[94,.2,-100]],5),('West walk',[[-112,.2,120],[-135,.2,70],[-131,.2,-30],[-120,.2,-105],[-60,.2,-123],[20,.2,-127]],4),('East walk',[[103,.2,120],[130,.2,85],[134,.2,12],[126,.2,-62],[105,.2,-119],[55,.2,-130]],4),('Midway', [[-127,.2,104],[-75,.2,107],[-40,.2,76],[20,.2,65],[98,.2,70]],4)]:path(name,pts,r,'#dfd4b7','site','paths')
# entrance and facilities
zone('entry','Entrance & guest services',90,128,'Entrance, ticketing, welcome centre, lockers, changing, first aid and Aquaverse store.')
building('Welcome centre / Aquaverse store',100,124,43,20,5.8,'#ded4b7','entry')
for x in [84,100,116]:cyl('Entrance pavilion roof',[x,9,124],12,5,'#9e7448','entry',r2=0)
for x in [-40,-24,-8,8,24,40,56]:
 box('Frontage canopy',[x,4.5,133],[15,.5,14],'#f4f0dc','entry');box('Food and ticket counter',[x,1.5,137],[12,3,5],'#c8b69b','entry')
building('Ticket counters',71,144,20,8,3.4,group='entry');building('First aid',72,108,15,10,4,group='entry')
box('First aid cross',[72,4.3,108],[6,.35,1.3],'#ce625b','entry');box('First aid cross',[72,4.4,108],[1.3,.35,6],'#ce625b','entry')
building('Changing rooms and toilets',126,89,27,23,5,group='entry');building('Lockers',108,100,16,11,4,group='entry')
# Ghostbusters
zone('ghost','Ghostbusters',-91,76,'Proton Stream, Ghost Trap Adventure and Slimer Speed Racer; conceptual dome and slide geometry.')
rectpool('Ghostbusters splash pool',-93,92,65,35,'ghost');tower('Ghostbusters tower',-111,44,23,'ghost')
ball('Ghost Trap dome',[-104,2,83],[18,14,18],'#57a83e','ghost','rides')
# ribs on dome
for k in range(8):
 a=k*math.tau/8;pts=[]
 for i in range(13):
  t=i*math.pi/24;pts.append([-104+18*math.cos(t)*math.cos(a),2+14*math.sin(t),83+18*math.cos(t)*math.sin(a)])
 path('Dome rib',pts,.18,'#c2d69b','ghost')
slide('Ghost Trap Adventure',[[-111,23,44],[-127,21,49],[-130,17,65],[-118,13,78],[-105,9,82]],'#26a65b','ghost',1.8)
slide('Proton Stream',[[-109,23,44],[-90,20,45],[-76,17,55],[-82,13,73],[-67,8,83],[-73,2,100]],'#4086c6','ghost')
slide('Slimer Speed Racer',[[-106,23,44],[-99,21,57],[-86,16,62],[-98,11,75],[-84,6,84],[-87,2,99]],'#ba514e','ghost')
# Zombieland
zone('zombie','Zombieland',-53,15,'Zombie Chase, Double Tap and The Beast; illustrative towers, racing flumes, bowl and halfpipe.')
tower('Zombieland tower',-64,-10,28,'zombie');rectpool('Zombieland run-outs',-48,40,49,25,'zombie')
for i in range(3):slide('Zombie Chase lane '+str(i+1),[[-66+i*2,28,-9],[-66+i*2,25,0],[-66+i*2,17,13],[-66+i*2,14,19],[-66+i*2,3,39]],['#e6a544','#d6bf54','#7e9e54'][i],'zombie',.75)
slide('Double Tap',[[-61,28,-10],[-45,25,-6],[-31,20,2],[-30,13,19],[-42,6,32]],'#9c6b9f','zombie',1.45)
cyl('Double Tap bowl',[-30,12,18],9,1.6,'#c9a252','zombie','rides',r2=12)
slide('The Beast',[[-63,28,-10],[-76,23,-12],[-83,17,4],[-75,4,17],[-83,15,26],[-75,3,30]],'#d4b444','zombie',2.1)
# Jumanji
zone('jumanji','Jumanji',-94,-60,'Jaguar Mountain, Jungle Stampede and Viper. Terrain and ride paths reconstructed visually.')
for i in range(13):
 x=-107+random.uniform(-13,13);z=-77+random.uniform(-12,12);ball('Jaguar Mountain rock',[x,random.uniform(8,13),z],[random.uniform(7,13),random.uniform(12,19),random.uniform(6,11)],random.choice(['#8f9378','#a49a75','#78846f']),'jumanji','rides')
tower('Jumanji access tower',-117,-81,29,'jumanji');rectpool('Jumanji landing pool',-100,-24,45,21,'jumanji')
slide('Jaguar Mountain',[[-111,29,-75],[-96,26,-74],[-85,19,-64],[-96,3,-50],[-84,18,-43],[-95,3,-30]],'#e3c247','jumanji',2.4)
pts=[[-114,29,-81],[-130,25,-75],[-135,22,-60],[-121,18,-48],[-113,15,-61],[-127,12,-67],[-132,8,-43],[-111,2,-25]]
slide('Jungle Stampede',pts,'#26a65b','jumanji',1.6)
slide('Viper',[[-109,28,-81],[-91,25,-86],[-78,21,-73],[-80,18,-55],[-99,15,-56],[-108,11,-47],[-85,6,-38],[-86,2,-26]],'#5e8748','jumanji',1.5)
# river closed water tube flattened in viewer, paths parallel bank
zone('river','Swallow Falls River',-11,84,'Lazy river winding between the attractions, inspired by the operator park illustration.')
river=[[-32,.35,92],[-47,.35,74],[-35,.35,48],[-20,.35,20],[-17,.35,-18],[-38,.35,-45],[-48,.35,-78],[-21,.35,-102],[8,.35,-94],[18,.35,-76],[7,.35,-42],[8,.35,-2],[27,.35,26],[23,.35,57],[9,.35,87]]
path('River banks',river,5.4,'#e0dcc5','river','paths',True);obj('river','Swallow Falls River',[0,.65,0],'#59c4c7','river','water',points=river,radius=3.6,closed=True)
# wave pool outline asymmetric
zone('wave','Mega Wave Pool',63,-50,'Wave pool, stage, screens, cabanas and poolside seating. No live operational status.')
pool=[[11,-6],[35,7],[69,10],[96,-1],[107,-26],[105,-66],[90,-91],[29,-91],[15,-69],[9,-39]]
poly('Wave pool deck',[[x+(x-58)*.12,z+(z+40)*.12] for x,z in pool],.4,'#e6dfc6','wave','paths',.35)
poly('Mega Wave Pool',pool,.7,'#3fb9d0','wave','water',.22)
# decorative bands across wave pool
for j in range(9):box('Pool floor lane',[57,.74,-79+j*8],[70,.015,.12],'#79d4d8','wave','water')
building('Wave stage',59,-105,73,17,8,'#4d6d73','wave')
for x in [34,59,84]:box('Wave stage screen',[x,12,-95.8],[21,11,.5],'#253e51','wave');box('Screen glow',[x,12,-95.4],[18,8,.12],'#558eac','wave')
for z in [-80,-65,-50,-35,-20]:cabana(121,z);cabana(-2,z)
for x in [27,39,51,63,75,87]:
 for z in [20,27]:
  box('Pool lounger',[x,.45,z],[2.1,.5,4.4],'#f4eddb','wave');umbrella(x+2,z+1,'wave')
# Hotel Transylvania water playground
zone('hotel','Hotel Transylvania',93,60,'Family splash area and nine illustrative small slides around a castle play tower.')
rectpool('Hotel Transylvania splash lagoon',92,59,62,47,'hotel')
building('Transylvania play castle',90,58,14,13,8,'#b88f89','hotel')
for x,z,h in [(83,53,12),(97,53,11),(83,63,10),(98,63,12)]:
 cyl('Castle turret',[x,h/2,z],2,h,'#b1a5be','hotel','rides');cyl('Castle conical roof',[x,h+1.6,z],3,3.2,'#657d95','hotel','rides',r2=0)
for i in range(9):
 a=i*math.tau/9;x=90+math.cos(a)*21;z=59+math.sin(a)*17
 slide('Transylvania slide '+str(i+1),[[90+math.cos(a)*6,7+(i%3),59+math.sin(a)*5],[90+math.cos(a+.45)*14,5,59+math.sin(a+.45)*11],[x,1.6,z]],['#d9bb4d','#8db747','#58b6b9','#bd739d'][i%4],'hotel',.7)
for x,z in [(73,52),(109,53),(101,74)]:path('Water spray',[[x,.7,z],[x,4,z],[x+2,3,z]],.12,'#b1eced','hotel','water')
# FlowRider
zone('surf',"Surf’s Up",29,63,'Double surf simulator, viewing deck and Chicken Joe food counter.')
box('Surf arena base',[29,.8,63],[30,1.6,26],'#d8cbb1','surf','rides')
for x in [22,36]:
 path('FlowRider slope',[[x,1,74],[x,1.5,67],[x,4.5,57],[x,5,53]],5.4,'#2caebf','surf','water');box('FlowRider edge',[x-6,3,63],[.5,4,24],'#f0e8d2','surf','rides')
building('Chicken Joe counter',32,88,23,10,4.2,group='surf')
# golf nine holes
zone('golf','Emoji Golf',-5,6,'Nine distinct mini golf holes within the central garden.')
for i in range(9):
 x=-6+(i%3)*8;z=-6+(i//3)*11
 box('Mini golf hole '+str(i+1),[x,.35,z],[5,.5,8],'#467f5a','golf','rides',rot=(-.15 if i%2 else .15));ball('Golf obstacle',[x,1.3,z],[1,1.2,1],'#e5c653','golf','rides');cyl('Golf cup',[x,.64,z+2.5],.28,.04,'#273d40','golf','rides')
# track behind park
zone('kart','Gran Turismo Race Club',45,-155,'Kart circuit, barriers, pit lane and service pavilion. Circuit layout is approximate.')
track=[[-20,.3,-161],[-9,.3,-178],[24,.3,-177],[36,.3,-166],[53,.3,-174],[94,.3,-173],[108,.3,-157],[94,.3,-143],[66,.3,-146],[59,.3,-155],[41,.3,-146],[17,.3,-149],[4,.3,-138],[-16,.3,-144]]
path('Kart circuit edge',track,6.6,'#e8dfc8','kart','paths',True);path('Kart circuit',[[x,.5,z] for x,y,z in track],5.4,'#4d6064','kart','rides',True)
path('Kart circuit centre',[[x,.56,z] for x,y,z in track],.12,'#d4d5b9','kart','rides',True)
building('Race club pit pavilion',45,-130,39,10,5.6,group='kart')
for x,z in [(-16,-160),(25,-175),(80,-171),(96,-149),(40,-148)]:
 box('Go kart',[x,1,z],[2.5,1,3.8],'#c5a04d','kart','rides');box('Kart seat',[x,1.7,z],[1.2,.8,1.3],'#253c45','kart','rides')
# new attractions identity from current operator brochure; position inferred
zone('bumper','Ghostbusters Frozen Empire Bumper Cars',-41,-110,'Current attraction; building location is inferred because the older map predates it.')
building('Bumper car pavilion',-43,-110,32,24,6.8,'#a9babc','bumper')
for x in [-52,-43,-34]:
 for z in [-115,-106]:box('Bumper car',[x,1,z],[3,1.4,4],random.choice(['#7e9baf','#b5d0d5','#be8f75']),'bumper','rides')
# roof layer optional
zone('onsen','Onsen, sauna & steam',120,-119,'Current facilities; locations and building arrangement are inferred from public references.')
building('Sauna and steam building',125,-119,25,17,5,group='onsen')
for x in [113,128]:rectpool('Onsen pool',x,-99,10,8,'onsen')
# F&B and services
zone('food','Food, drinks & park amenities',-17,111,'Hollywood Square, Firehouse Grill, Tiki Bar, concessions, toilets and seating.')
building('Firehouse Grill',-35,111,23,12,5,'#c08063','food');building('Tiki Bar',110,-7,14,10,4,'#c4ab78','food')
for x,z in [(52,109),(-111,113),(125,28),(-32,-88)]:
 building('Toilets and service room',x,z,10,8,3.8,group='food')
for x in range(-58,63,12):
 for z in [115,122]:umbrella(x,z,'food');cyl('Cafe table',[x,.8,z],1.1,.15,'#b3a184','food')
zone('backstage','Back of house',-139,-90,'Generic service massing only. Restricted infrastructure is not a surveyed representation.')
for x,z in [(-139,-98),(-138,-119),(-137,-142)]:building('Service building',x,z,15,16,5,'#9baca5','backstage')
zone('parking','Parking & arrival',50,168,'Frontage parking, arrival road and pedestrian approach.')
# dense landscaping restricted to available perimeter / empty clusters
for i in range(165):
 side=i%5
 if side==0:x=random.uniform(-145,145);z=random.uniform(143,151)
 elif side==1:x=random.uniform(-147,-139);z=random.uniform(-177,128)
 elif side==2:x=random.uniform(141,148);z=random.uniform(-175,130)
 elif side==3:x=random.uniform(-40,110);z=random.uniform(-126,-116)
 else:x,z=random.choice([(-12,43),(45,37),(-75,111),(-124,5),(121,37),(4,-110),(-58,-92)]);x+=random.uniform(-5,5);z+=random.uniform(-7,7)
 palm(x,z,random.uniform(6.5,11))
for i in range(60):
 x=random.uniform(-142,140);z=random.choice([139,-184])+random.uniform(-2,2);ball('Garden shrub',[x,1,z],[2.1,1.4,1.8],'#5c9666')
for o in O:
 if o['name']=='Kart circuit':o.update(flat=True,position=[0,.4,0])
 if o['name']=='Kart circuit centre':o.update(flat=True,position=[0,.95,0])
scene=dict(title='Columbia Pictures Aquaverse · whole-park visual model',version='8.4',units='Illustrative local units; not surveyed metres',disclaimer='Approximate visual reconstruction from the operator park map, attraction listings and public aerial imagery. Ride geometry, dimensions and newer facility positions are inferred. Not for engineering, evacuation planning or operational release.',zones=Z,objects=O,sources=[dict(title='Official attraction directory',url='https://columbiapicturesaquaverse.com/en/'),dict(title='Operator Jumanji attraction page',url='https://www.aquaversepark.com/attractions/jumanji-zone'),dict(title='Operator printed park map (reference image)',url='../media/park-map-reference.webp'),dict(title='Tourism Authority of Thailand aerial',url='https://www.tourismthailand.org/Entertainment/columbia-pictures-aquaverse')])
(root/'park-scene.json').write_text(json.dumps(scene,separators=(',',':')))
print(len(O),'objects',len(Z),'zones')

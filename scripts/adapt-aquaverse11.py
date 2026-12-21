"""Reproducible fictional Aquaverse operating records for the 11.0 presentation."""
from pathlib import Path
import json, math, datetime
ROOT=Path(__file__).resolve().parents[1]
raw=ROOT/'restoration/original-registry.json'
r=json.loads(raw.read_text())
D=[
 ('management','Management','Park direction, decisions and cross-team priorities.',2,'Park director','Management office','whole',['employees','budgets','compliance']),
 ('operations','Park Operations','Attraction readiness, queues and a coordinated park day.',12,'Operations supervisor','Jumanji','slides',['attractions','ridechecks','queues']),
 ('lifeguards','Lifeguards & Water Safety','Assigned posts, coverage, briefings and required reviews.',12,'Water safety supervisor','Mega Wave Pool','wave',['lifeguards','ridechecks','waterquality']),
 ('admissions','Admissions & Ticketing','Entries, ticket channels and arriving groups.',8,'Admissions supervisor','Main entrance','entrance',['tickets','visitors','vouchers','ecommerce']),
 ('guest','Guest Services','Guest requests, lost property, lockers and cabanas.',8,'Guest services supervisor','Guest services','river',['service','inbox','surveys','lostproperty']),
 ('engineering','Engineering & Maintenance','Assets, repairs, preventive work and parts.',10,'Engineering supervisor','Pump plant','slides',['equipment','maintenance','purchases']),
 ('water','Water Quality & Utilities','Recorded readings, review status and resource use.',5,'Water systems supervisor','Pump plant','wave',['waterquality','utilities','equipment']),
 ('services','Park Services','Clean public areas, changing facilities and grounds.',8,'Park services supervisor','Guest facilities','hotel',['cleaning','inventory','maintenance']),
 ('security','Security','Patrols, public-area cameras and incident follow-up.',7,'Security supervisor','Main entrance','entrance',['incidents','patrols','cameras']),
 ('food','Food & Beverage','Outlets, best sellers, preparation and stock.',10,'F&B supervisor','Bamboo Food Pavilion','whole',['pos','menus','inventory']),
 ('retail','Retail & Photography','Shop sales, products, replenishment and guest orders.',5,'Retail supervisor','Main shop','entrance',['pos','products','inventory']),
 ('sales','Sales & Partnerships','Leads, quotations, group visits and agent follow-up.',5,'Sales supervisor','Sales office','whole',['leads','quotations','bookings']),
 ('marketing','Marketing','Campaign results, content, channels and promotions.',5,'Marketing supervisor','Marketing office','jumanji',['campaigns','contentplan','social']),
 ('events','Events & Entertainment','Venue readiness, run sheets and coordinated crews.',4,'Events supervisor','Hollywood Square','whole',['events','runsheets','bookings']),
 ('people','HR & Training','People, shifts, attendance, learning and support.',5,'HR supervisor','Administration','entrance',['employees','attendance','leave','recruitment','payroll','training']),
 ('finance','Finance','Reconciliation, costs, budgets, projections and cash.',5,'Finance supervisor','Administration','whole',['ledger','invoices','budgets']),
 ('purchasing','Purchasing & Inventory','Requisitions, deliveries, suppliers and stock.',5,'Purchasing supervisor','Central store','whole',['inventory','purchases','suppliers']),
 ('it','IT & Systems','Ticketing, POS, access and support continuity.',4,'IT supervisor','Systems office','entrance',['systems','support','access'])
]
roles={
 'management':['Park director','Duty manager'], 'operations':['Operations supervisor','Attraction operator','Queue coordinator','Zone coordinator'],
 'lifeguards':['Water safety supervisor','Lifeguard','Lifeguard','Water safety coordinator'], 'admissions':['Admissions supervisor','Ticketing officer','Group arrivals coordinator'],
 'guest':['Guest services supervisor','Guest service officer','Lost property coordinator','Cabana & locker attendant'], 'engineering':['Engineering supervisor','Maintenance technician','Electrical technician','Mechanical technician'],
 'water':['Water systems supervisor','Water quality technician','Utilities technician'], 'services':['Park services supervisor','Public-area attendant','Grounds attendant'],
 'security':['Security supervisor','Security officer','Patrol officer'], 'food':['F&B supervisor','Chef','Kitchen assistant','Outlet cashier','Service attendant'],
 'retail':['Retail supervisor','Shop associate','Photographer'], 'sales':['Sales supervisor','Corporate sales executive','Schools sales executive','Partnerships executive'],
 'marketing':['Marketing supervisor','Content creator','Digital marketing executive','Campaign coordinator'], 'events':['Events supervisor','Event coordinator','Entertainment coordinator'],
 'people':['HR supervisor','HR officer','Training coordinator'], 'finance':['Finance supervisor','Accountant','Accounts payable officer'],
 'purchasing':['Purchasing supervisor','Procurement officer','Storekeeper'], 'it':['IT supervisor','IT support technician','Systems administrator']}
names=[p['name'] for p in r['employees']['rows']]
staff=[];i=0;deptconfig=[]
for code,label,purpose,count,lead,location,art,modules in D:
 leadid=f'EMP-{i+1:03}'
 for n in range(count):
  i+=1
  staff.append({'id':f'EMP-{i:03}','name':names[i-1],'department':label,'departmentId':code,'role':roles[code][n%len(roles[code])] if n==0 or n%len(roles[code]) else roles[code][1], 'status':['On duty','On duty','On duty','Scheduled later','Off duty'][n%5], 'shift':'09:00–18:00','salary':38000 if n==0 else 19000+(i%7)*1500,'joined':f'{2022+i%4}-03-01','email':f'employee{i:03}@aquaverse.example','contract':'Full-time','training':'Sample record','managerId':'mgr' if n==0 else leadid,'location':location})
 deptconfig.append({'id':code,'name':label,'short':label.split(' & ')[0],'purpose':purpose,'image':f'models/renders87/{art}.jpg','leadRole':lead,'leadId':leadid,'location':location,'modules':modules})
r['employees']['rows']=staff
r['employees']['fields'][2]['options']=[d['name'] for d in deptconfig]
for k in ['managerId','location']:
 if not any(f['key']==k for f in r['employees']['fields']):r['employees']['fields'].append({'key':k,'label':'Reports to' if k=='managerId' else 'Work location','type':'text'})
lookup={p['id']:p for p in staff}
for key in ['attendance','payroll','leave','recruitment']:
 for row in r[key]['rows']:
  owner=row.get('employee') or row.get('employeeId')
  if owner in lookup:
   row['department']=lookup[owner]['department']
def F(k,label,t='text',options=None):
 d={'key':k,'label':label,'type':t}
 if options:d['options']=options
 return d
def module(key,title,desc,fields,rows):r[key]={'title':title,'desc':desc,'fields':fields,'rows':rows,'icon':'▤'}
def lead(code):return next(d['leadId'] for d in deptconfig if d['id']==code)
def date(d):return (datetime.date(2026,12,21)+datetime.timedelta(days=d)).isoformat()
common=[F('id','Record ID'),F('name','Record'),F('location','Location'),F('owner','Responsible person'),F('date','Date','date'),F('status','Status','select',['Open','In progress','Awaiting review','Completed']),F('notes','Notes','textarea')]
module('cleaning','Public-area care','Cleaning and grounds work across guest facilities. All records are fictional.',common,[{'id':f'CLN-{i+1:03}','name':n,'location':loc,'owner':lead('services'),'date':date(0),'status':['Open','In progress','Completed'][i%3],'notes':'Record the check and any follow-up using the approved cleaning procedure.'}for i,(n,loc) in enumerate([('Inspect changing facilities','Changing facilities'),('Clean and check guest lockers','Locker building'),('Review food-court floor report','Bamboo Food Pavilion'),('Complete public toilet check','Jumanji facilities'),('Clear waste and replenish supplies','Guest facilities'),('Inspect guest walkways','Swallow Falls River'),('Check shaded seating areas','Mega Wave Pool'),('Complete closing-area handover','Main entrance')])])
module('lostproperty','Lost property','Log items and verify claims through the approved guest-service process.',common,[{'id':f'LP-{i+1:03}','name':n,'location':loc,'owner':lead('guest'),'date':date(-i),'status':'Open','notes':'Fictional item. Store claim details in the approved restricted process; do not expose identity documents.'} for i,(n,loc) in enumerate([('Blue water bottle','Mega Wave Pool'),('Child’s sunhat','Hotel Transylvania'),('Black sunglasses','Bamboo Food Pavilion'),('Locker key tag','Guest services')])])
module('patrols','Security patrols','Assigned public-area checks and follow-up.',common,[{'id':f'PAT-{i+1:03}','name':'Public-area patrol','location':loc,'owner':lead('security'),'date':date(0),'status':['Completed','Open','In progress'][i%3],'notes':'Record observations and escalate through the approved site process.'}for i,loc in enumerate(['Main entrance','Parking area','Hollywood Square','Jumanji','Swallow Falls River','Service access'])])
module('cameras','Public-area cameras','Registered positions. No live camera is connected.',[F('id','Camera ID'),F('name','Camera'),F('location','Public area'),F('status','Connection status'),F('owner','Responsible person'),F('notes','Source notes','textarea')],[{'id':f'CAM-{i+1:02}','name':n,'location':n,'status':'Awaiting authorized source','owner':lead('security'),'notes':'Public-area position only. Live CCTV is not connected in this demonstration.'}for i,n in enumerate(['Main entrance','Food pavilion','Guest walkway','Jumanji queue','Service access','Parking approach'])])
menus=[('Chicken rice bowl',185,86,'Bamboo Food Pavilion','food'),('Pad Thai',165,78,'Bamboo Food Pavilion','food'),('Margherita pizza',285,52,'Pizza outlet','food'),('Mango smoothie',110,74,'Wave pool kiosk','food'),('Chicken burger',195,62,'Burger outlet','food'),('Fresh coconut',95,61,'Wave pool kiosk','food')]
module('menus','F&B best sellers','Sample item sales and costs; this is not the live park menu.',[F('id','Item ID'),F('name','Item'),F('outlet','Outlet'),F('price','Unit price · THB','number'),F('sold','Units sold','number'),F('unitCost','Sample unit cost · THB','number'),F('status','Availability')],[{'id':f'MENU-{i+1:03}','name':n,'outlet':outlet,'price':p,'sold':sold,'unitCost':round(p*.34),'status':'Available','departmentId':dep}for i,(n,p,sold,outlet,dep) in enumerate(menus)])
module('products','Retail catalog','Illustrative products, stock and sales.',[F('id','Product ID'),F('name','Product'),F('price','Unit price · THB','number'),F('stock','Stock on hand','number'),F('sold','Units sold','number'),F('status','Stock status')],[{'id':f'PROD-{i+1:03}','name':n,'price':p,'stock':stock,'sold':sold,'status':'Reorder' if stock<10 else 'In stock','departmentId':'retail'}for i,(n,p,stock,sold) in enumerate([('Waterproof phone pouch',249,35,28),('Park cap',350,9,19),('Beach towel',490,24,16),('Photo package',390,0,37),('Swim goggles',290,17,12),('Reusable bottle',320,41,15)])])
module('quotations','Group quotations','Draft and approved sample offers. External sending is not connected.',[F('id','Quote ID'),F('name','Group / event'),F('leadId','Linked lead'),F('visitors','Visitors','number'),F('ticketPrice','Net ticket price · THB','number'),F('foodPrice','Catering per visitor · THB','number'),F('extras','Other services · THB','number'),F('total','Quote total · THB','number'),F('visitDate','Visit date','date'),F('owner','Sales owner'),F('status','Status','select',['Draft','Under review','Approved sample','Accepted sample','Declined'])],[{'id':f'Q-{i+1:03}','name':n,'leadId':f'LEAD-{i+1:03}','visitors':v,'ticketPrice':p,'foodPrice':f,'extras':ex,'total':v*(p+f)+ex,'visitDate':date(i+3),'owner':lead('sales'),'status':st}for i,(n,v,p,f,ex,st) in enumerate([('Eastern Coast School',160,590,150,0,'Draft'),('Harbour Team Outing',85,690,250,8500,'Under review'),('Family Club Visit',48,690,0,4800,'Accepted sample')])])
module('bookings','Group & event calendar','Visit planning is distinct from admissions already redeemed.',[F('id','Booking ID'),F('name','Group / event'),F('date','Visit date','date'),F('time','Arrival time'),F('visitors','Visitors','number'),F('venue','Venue / meeting point'),F('owner','Responsible person'),F('status','Status','select',['Tentative','Confirmed','Completed','Cancelled']),F('notes','Handover','textarea')],[{'id':f'BOOK-{i+1:03}','name':n,'date':date(i+1),'time':tm,'visitors':v,'venue':ven,'owner':lead('sales') if i%2==0 else lead('events'),'status':st,'notes':'Confirm the manifest, catering and operational handover before the visit.'}for i,(n,tm,v,ven,st) in enumerate([('Eastern Coast School','09:30',160,'Main entrance','Tentative'),('Harbour Team Outing','10:00',85,'Hollywood Square','Confirmed'),('Family Club Visit','09:15',48,'Main entrance','Confirmed'),('Partner Familiarisation','11:00',25,'Bamboo Food Pavilion','Tentative'),('Corporate Celebration','16:00',120,'Mega Wave Pool','Confirmed')])])
module('runsheets','Event run sheets','Time, responsibility and dependencies for planned events.',[F('id','Step ID'),F('name','Activity'),F('bookingId','Booking'),F('time','Time'),F('owner','Responsible person'),F('status','Status','select',['Not started','In progress','Ready for review','Complete']),F('notes','Dependency / next action','textarea')],[{'id':f'RUN-{i+1:03}','name':n,'bookingId':'BOOK-005','time':tm,'owner':lead(dep),'status':'Not started','notes':note}for i,(tm,n,dep,note) in enumerate([('14:00','Venue setup','events','Confirm agreed layout and access.'),('14:30','Catering readiness','food','Check the confirmed catering order.'),('15:00','Guest arrival briefing','admissions','Receive the confirmed manifest.'),('15:30','Operations handover','operations','Complete required site checks and approvals.'),('16:00','Guest welcome','events','Confirm each responsible team is ready.'),('18:00','Closing handover','services','Record outstanding work for the next shift.')])])
module('social','Social account performance','Illustrative channel metrics; attributed conversions are not recognised revenue.',[F('id','Account ID'),F('name','Channel'),F('followers','Followers','number'),F('reach','Reach','number'),F('impressions','Impressions','number'),F('clicks','Link clicks','number'),F('engagements','Engagements','number'),F('period','Period')],[{'id':f'SOC-{i+1:02}','name':n,'followers':fo,'reach':reach,'impressions':round(reach*1.54),'clicks':clicks,'engagements':round(reach*.027),'period':'1–20 Dec 2026 · illustrative'}for i,(n,fo,reach,clicks) in enumerate([('Facebook',82400,195000,8450),('Instagram',36800,82000,1560),('TikTok',61200,265000,9350),('LINE OA',18300,12500,990),('Google',0,67000,3900)])])
module('training','Training records','Sample learning records. Actual certification requires approved verification.',[F('id','Record ID'),F('name','Learning / qualification'),F('employee','Employee'),F('due','Review date','date'),F('status','Status','select',['Assigned','In progress','Evidence submitted','Verified in sample only']),F('notes','Verification notes','textarea')],[{'id':f'TRN-{i+1:03}','name':n,'employee':lead(dep),'due':date(i+1),'status':'Assigned','notes':'Use approved resources. This demonstration does not certify an employee.'}for i,(dep,n) in enumerate([('lifeguards','Required role qualification review'),('admissions','Group arrival reconciliation'),('guest','Guest recovery and escalation'),('engineering','Maintenance evidence and handover'),('services','Public-area inspection records'),('sales','Quotation accuracy'),('marketing','Clear first-three-second video opening'),('food','Stock and expiry records')])])
module('systems','Systems & connections','Connection ownership and source status.',[F('id','System ID'),F('name','System'),F('department','Responsible team'),F('owner','Owner'),F('status','Connection status'),F('notes','Next step','textarea')],[{'id':f'SYS-{i+1:02}','name':n,'department':next(d['name'] for d in deptconfig if d['id']==dep),'owner':lead('it'),'status':'Awaiting connection','notes':'Confirm approved source access, field mapping and a reconciled sample before connecting.'}for i,(n,dep) in enumerate([('Ticketing and entry scans','admissions'),('F&B and retail POS','food'),('CRM and quotations','sales'),('Accounting and settlements','finance'),('HR and attendance','people'),('Advertising and marketplaces','marketing'),('Meter gateway','water'),('Public-area CCTV','security'),('Private AI service','it')])])
module('support','IT support','Service issues and next actions.',common,[{'id':f'IT-{i+1:03}','name':n,'location':loc,'owner':lead('it'),'date':date(0),'status':'Open','notes':'Fictional support request. Record findings and approved changes.'}for i,(n,loc) in enumerate([('Review ticket-scanner connection','Main entrance'),('Check POS receipt printer','Bamboo Food Pavilion'),('Prepare access for new staff','Administration')])])
daily=[]
for i in range(45):
 day=datetime.date(2026,12,20)-datetime.timedelta(days=44-i)
 opened=day.weekday()!=2
 attendance=round((710+160*math.sin(i*.57)+(490 if day.weekday()>=5 else 0))*opened)
 complimentary=round(attendance*.035);paid=attendance-complimentary
 revenues={'admissionsRevenue':paid*(645+(i%5)*12),'foodRevenue':attendance*(176+(i%4)*8),'retailRevenue':attendance*(61+(i%3)*4),'cabanaRevenue':attendance*21,'lockerRevenue':attendance*19,'eventRevenue':(65000+(i%4)*17000) if opened and i%6==0 else 0,'otherRevenue':attendance*8}
 costs={'staff':118000,'utilities':26500+attendance*17,'maintenance':18000+(i%4)*1400,'marketing':14500,'consumables':round((revenues['foodRevenue']+revenues['retailRevenue'])*.36),'other':16000}
 daily.append({'date':day.isoformat(),'paidAttendance':paid,'complimentaryAttendance':complimentary,'attendance':attendance,'entries':attendance,'exits':attendance,'open':opened,**revenues,'revenue':sum(revenues.values()),'operatingCosts':sum(costs.values()),'costBreakdown':costs,'electricityKwh':round(1380+attendance*4.7),'waterM3':round(64+attendance*.16,1)})
(ROOT/'work/daily-operations11.json').write_text(json.dumps(daily,indent=2))
# Reconcile the visible accounting register directly to the same daily series.
costdept={'staff':'HR & Training','utilities':'Water Quality & Utilities','maintenance':'Engineering & Maintenance','marketing':'Marketing','consumables':'Purchasing & Inventory','other':'Finance'}
revlabels={'admissionsRevenue':'Admissions','foodRevenue':'Food & beverage','retailRevenue':'Retail & photography','cabanaRevenue':'Cabanas','lockerRevenue':'Lockers','eventRevenue':'Events','otherRevenue':'Other visitor services'}
ledger=[]
for day in daily:
 for k,label in revlabels.items():
  if day[k]:ledger.append({'id':f'ACT-{len(ledger)+1:04}','date':day['date'],'name':label+' daily close','type':'Income','category':label,'department':{'admissionsRevenue':'Admissions & Ticketing','foodRevenue':'Food & Beverage','retailRevenue':'Retail & Photography','eventRevenue':'Events & Entertainment'}.get(k,'Guest Services'),'amount':day[k],'status':'Reconciled sample'})
 for k,v in day['costBreakdown'].items():ledger.append({'id':f'ACT-{len(ledger)+1:04}','date':day['date'],'name':k.title()+' daily allocation','type':'Expense','category':k.title(),'department':costdept[k],'amount':v,'status':'Reconciled sample'})
r['ledger']['rows']=ledger;r['ledger']['desc']='Illustrative daily close, reconciled to the Overview and Finance actuals. These allocations are not real financial statements.'
r['ledger']['fields'][-1]['options']=['Reconciled sample','Unreconciled']
module('utilities','Electricity & water readings','Fictional daily consumption, shared with the operating overview.',[F('id','Reading ID'),F('date','Date','date'),F('name','Meter'),F('value','Consumption','number'),F('unit','Unit'),F('status','Data status')],[{'id':f'UT-{i:03}-{u}','date':d['date'],'name':'Park electricity' if u=='E' else 'Park water','value':d[k],'unit':unit,'status':'Illustrative closed day'}for i,d in enumerate(daily) for u,k,unit in [('E','electricityKwh','kWh'),('W','waterM3','m³')]])
# Current operating snapshot stays separate from closed financial days.
for i,a in enumerate(r['attractions']['rows']):
 a.update(owner=lead('operations'),date=date(0),status='Maintenance hold' if i==5 else 'Awaiting opening review' if i==14 else 'Operating sample',value=0,notes='Illustrative operating snapshot. The model is a visual reconstruction, not a live operating map. Task acceptance does not reopen an attraction.')
r['attractions']['fields'][6]={'key':'value','label':'Recorded downtime · minutes','type':'number'}
r['attractions']['fields'][7]['options']=['Operating sample','Maintenance hold','Awaiting opening review','Closed sample']
for k,dep in [('tickets','admissions'),('visitors','admissions'),('vouchers','admissions'),('service','guest'),('events','events'),('waterquality','water'),('lifeguards','lifeguards'),('ridechecks','operations'),('queues','operations'),('ecommerce','admissions')]:
 for i,row in enumerate(r[k]['rows']):
  row['owner']=lead(dep)
  if k not in ['tickets','visitors','vouchers','ecommerce']:row['date']=date(0 if i<8 else -(i%7))
  if k in ['tickets','visitors','vouchers','ecommerce']:row['location']='Main entrance'
  if row.get('status')=='Checked in':row['status']='Entered park'
  if row.get('status')=='Checked out':row['status']='Exited park'
 for f in r[k]['fields']:
  if f.get('options'):f['options']=[v.replace('Checked in','Entered park').replace('Checked out','Exited park') for v in f['options']]
for i,row in enumerate(r['leads']['rows']):
 row.update(name=['Eastern Coast School','Harbour Team Outing','Family Club Visit','City Travel Partners','Regional Corporate Group','Youth Sports Club'][i%6]+(' · '+str(i//6+1) if i>=6 else ''),owner=lead('sales'),next=date(i%7),status=['New','Qualified','Proposal','Negotiation','Won','Lost'][i%6],channel=['School','Corporate','Community','Travel agent'][i%4])
for f in r['leads']['fields']:
 if f['key']=='status':f['options']=['New','Qualified','Proposal','Negotiation','Won','Lost']
if not any(f['key']=='channel' for f in r['leads']['fields']):r['leads']['fields'].append(F('channel','Source'))
for i,p in enumerate(r['pos']['rows']):
 p['departmentId']='food' if i%4 else 'retail';p['location']='Bamboo Food Pavilion' if i%4 else 'Main shop';p['name']=menus[i%len(menus)][0] if i%4 else ['Waterproof phone pouch','Park cap','Photo package'][i%3]
for i,wo in enumerate(r['maintenance']['rows']):
 wo['owner']=lead('engineering');wo['due']=date(i%6-2)
for i,row in enumerate(r['inventory']['rows']):
 row['expiry']=date(i-2) if i<8 else '';row['departmentId']='food' if i<8 else 'purchasing'
 if i<8:row['name']=['Chicken portions','Fresh milk','Burger buns','Mixed vegetables','Mango puree','Cooking oil','Rice','Pizza cheese'][i];row['category']='F&B ingredients';row['location']='Bamboo Food Pavilion';row['unit']='packs';row['status']='Review stock hold' if i<2 else row['status']
if not any(f['key']=='expiry' for f in r['inventory']['fields']):r['inventory']['fields'].append(F('expiry','Expiry / review date','date'))
for i,row in enumerate(r['contentplan']['rows']):
 if 'date' in row:row['date']=date(i)
for row in r['budgets']['rows']:
 row['status']='Historical sample target'
raw.write_text(json.dumps(r,indent=2,ensure_ascii=False))
(ROOT/'work/departments11.json').write_text(json.dumps(deptconfig,indent=2,ensure_ascii=False))
print('Prepared',len(staff),'sample employees,',len(deptconfig),'departments,',len(r),'registers and',len(daily),'reconciled daily records.')

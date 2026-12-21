"""Keep role-preview people and record counts consistent with the shared work engine."""
from pathlib import Path
import json,datetime
root=Path(__file__).resolve().parents[1]
p=root/'restoration/original-registry.json'; r=json.loads(p.read_text())
departments=json.loads((root/'work/departments11.json').read_text()); ds={d['id']:d for d in departments}
legacy=[('mgr','Narin','management','Park manager'),('mali','Mali','marketing','Content creator'),('chai','Chai','engineering','Maintenance technician'),('ploy','Ploy','lifeguards','Pool supervisor'),('som','Som','guest','Guest service specialist'),('night','Krit','engineering','Night technician')]
for id,name,dept,role in legacy:
 if not any(x['id']==id for x in r['employees']['rows']):
  r['employees']['rows'].append({'id':id,'name':name,'department':ds[dept]['name'],'departmentId':dept,'role':role,'status':'On duty' if id!='night' else 'Scheduled later','shift':'22:00–06:00' if id=='night' else '09:00–18:00','salary':38000 if id=='mgr' else 24000,'joined':'2024-01-01','email':id+'@aquaverse.example','contract':'Full-time','training':'Sample record','managerId':'mgr','location':'Pump plant' if dept=='engineering' else ds[dept]['location']})
for key,status in [('inventory','Review stock hold'),('budgets','Historical sample target')]:
 field=next(f for f in r[key]['fields'] if f['key']=='status')
 if status not in field['options']:field['options'].append(status)
f=next(f for f in r['employees']['fields'] if f['key']=='training')
if 'Sample record' not in f['options']:f['options'].append('Sample record')
for row in r['bookings']['rows']:
 day=datetime.date.fromisoformat(row['date'])
 if day.weekday()==2: row['date']=(day+datetime.timedelta(days=1)).isoformat()
p.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
print(len(r['employees']['rows']),'consistent employee profiles')

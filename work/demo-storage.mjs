import {seed,execute,visible,resolveActor,uid,iso} from './model.mjs';
import {getRegistry,departmentFor,DEPARTMENTS,TEAM_TASKS} from './domain11.mjs';
const OWNER='public-demo-owner';
export function migrate(s){
 const directory=getRegistry(),rows=directory.employees.rows;let changed=false;
 const today=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Bangkok',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
 for(const r of rows){
  let p=s.people.find(p=>p.id===r.id);
  if(!p){p={id:r.id,name:r.name,nameTh:r.name,department:r.department,departmentId:r.departmentId,role:r.role,roleTh:r.role,level:/supervisor|director|duty manager/i.test(r.role)?'supervisor':'employee',managerId:r.managerId||'mgr',active:r.status!=='Inactive',qualifications:[],initials:r.name.split(' ').map(n=>n[0]).slice(0,2).join(''),color:'#285d4c'};s.people.push(p);changed=true;}
  else {const next={name:r.name,role:r.role,level:r.id==='mgr'?'manager':/supervisor|director|duty manager/i.test(r.role)?'supervisor':'employee',department:r.department,departmentId:departmentFor(r.department).id,managerId:r.managerId||'mgr',active:r.status!=='Inactive'};if(Object.entries(next).some(([key,value])=>p[key]!==value)){Object.assign(p,next);changed=true;}}
  if(r.id!=='mgr'&&!s.shifts.some(sh=>sh.employeeId===r.id&&sh.workDate===today)){changed=true;s.shifts.push({id:'shift-'+r.id+'-'+today,employeeId:r.id,workDate:today,start:today+'T02:00:00.000Z',end:today+'T11:00:00.000Z',location:r.location||r.department,supervisorId:p.managerId});}
 }
 for(const p of s.people){const d=departmentFor(p.id==='ploy'?'lifeguards':p);p.department=d.name;p.departmentId=d.id;}
 for(const p of s.people.filter(p=>p.id!=='mgr'&&!s.tasks.some(t=>t.employeeId===p.id))){
   const d=departmentFor(p),sh=s.shifts.find(x=>x.employeeId===p.id&&x.workDate===today),entries=TEAM_TASKS[d.id]||TEAM_TASKS.management;
   if(!sh)continue;
   for(const [j,[title,done,learning]]of entries.entries()){
    const safety=['lifeguards','water'].includes(d.id)&&j===0;
    changed=true;s.tasks.push({id:'aq11-'+p.id+'-'+j,employeeId:p.id,shiftId:sh.id,title,done,dailyGoal:entries[0][0],learning,apply:learning?'Apply the learning in this task and describe the result.':'',resource:'./guide.html?topic='+d.id,location:sh.location,priority:j===0?'high':'normal',status:'todo',revision:1,createdBy:'mgr',createdAt:iso(),reviewerId:p.managerId||'mgr',due:today+(j===0?'T14:00:00+07:00':'T17:00:00+07:00'),checklist:safety?['Read the approved site procedure','Record the required evidence','Submit to the designated qualified reviewer']:[],checked:[],safety,requiredQualification:safety?'pool-safety':'',attachments:[],history:[{at:iso(),actorId:'mgr',action:'sample assignment'}]});
   }
  }
 if(!s.migrated11){
  for(const p of s.people.filter(p=>p.level==='supervisor'&&['lifeguards','water'].includes(p.departmentId)))p.qualifications=['pool-safety'];
  for(const a of directory.equipment.rows)if(!s.assets.some(x=>x.id===a.id))s.assets.push({id:a.id,name:a.name,location:a.location,status:a.status,serial:a.serial,nextService:a.service,ownerId:DEPARTMENTS.find(d=>d.id==='engineering').leadId,criticality:'normal',revision:1});
  s.stock=directory.inventory.rows.map(r=>({id:r.id,name:r.name,onHand:r.qty,reorder:r.min,unit:r.unit}));
  for(const d of DEPARTMENTS)for(const [i,[title,done,learning]]of TEAM_TASKS[d.id].entries())s.templates.push({id:'aq11-'+d.id+'-'+i,title,done,learning,checklist:[],department:d.name});
  s.business.push({id:'aq11-sales-brief',kind:'Group visit brief',title:'Harbour Team Outing handover',details:'85 sample visitors. Confirm catering, arrival manifest and the event-team checkpoint before final confirmation.',status:'Draft — no external delivery',ownerId:DEPARTMENTS.find(d=>d.id==='sales').leadId,createdAt:iso()});
  s.migrated11=true;s.version++;
 }
 if(changed)s.version++;
 return s;
}

const opening=new Promise((resolve,reject)=>{
  const request=indexedDB.open('orbit-aquaverse-public-demo-11',1);
  request.onupgradeneeded=()=>{request.result.createObjectStore('records');request.result.createObjectStore('files');};
  request.onsuccess=()=>resolve(request.result);request.onerror=()=>reject(new Error('Browser storage is unavailable. Allow site storage and reload this demo.'));
});
async function stateTransaction(actorId,fn,write=false){
 const db=await opening;
 return new Promise((resolve,reject)=>{
  const tx=db.transaction('records',write?'readwrite':'readonly'),store=tx.objectStore('records'),get=store.get('workspace');let result;
  get.onsuccess=()=>{try{const state=migrate(get.result||seed(OWNER));const actor=resolveActor(state,OWNER,actorId);const out=fn(state,actor);result=out.result;if(write)store.put(out.state||state,'workspace');}catch(e){reject(e);tx.abort();}};
  get.onerror=()=>reject(get.error);tx.oncomplete=()=>resolve(result);tx.onerror=()=>reject(tx.error);tx.onabort=()=>reject(tx.error||new Error('The browser could not save this change.'));
 });
}
export async function demoRequest(path,options={},actorId='mgr'){
 if(path==='/api/state')return stateTransaction(actorId,(s,a)=>({result:{...visible(s,a,OWNER),storage:'This browser only',principal:OWNER}}),true);
 if(path==='/api/command'){
  const c=JSON.parse(options.body);
  if(c.action==='membership.set')throw new Error('Employee account setup belongs to the server-backed installation. This public preview uses fictional roles.');
  return stateTransaction(actorId,(s,a)=>{const out=execute(s,a,c);
if(c.action==='task.assign'&&c.payload?.related){
 // Source links live on the shared task. Register state and operational release remain separate.
}
return {state:out.state,result:{ok:true,result:out.result,state:visible(out.state,a,OWNER)}};},true);
 }
 if(path==='/api/upload'){
  const file=options.body.get('file');if(!file||!file.size||file.size>5*1024*1024)throw new Error('Choose a file between 1 byte and 5 MB.');
  if(!['image/jpeg','image/png','image/webp','application/pdf','text/plain','text/csv','video/mp4'].includes(file.type))throw new Error('Use JPG, PNG, WebP, PDF, TXT, CSV or MP4.');
  const db=await opening,id=uid('demo-file');
  await new Promise((resolve,reject)=>{const tx=db.transaction('files','readwrite');tx.objectStore('files').put(file,id);tx.oncomplete=resolve;tx.onerror=()=>reject(tx.error);});
  return stateTransaction(actorId,(s,a)=>{const meta={id,key:id,name:file.name.replace(/[\r\n"\\/]/g,'_').slice(0,160),type:file.type,size:file.size,employeeId:a.id,createdAt:iso()};s.files.push(meta);s.version++;return {state:s,result:{ok:true,file:meta}};},true);
 }
 throw new Error('This connection is not configured in the public demo.');
}
export async function demoFile(id){const db=await opening;return new Promise((resolve,reject)=>{const req=db.transaction('files').objectStore('files').get(id);req.onsuccess=()=>req.result?resolve(req.result):reject(new Error('File not found in this browser'));req.onerror=()=>reject(req.error);});}

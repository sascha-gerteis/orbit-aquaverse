import {seed,execute,visible,resolveActor,uid,iso} from './model.mjs';
const OWNER='public-demo-owner';
const directory=await fetch(new URL('../restoration/original-registry.json',import.meta.url)).then(r=>r.json());
function migrate(s){
 let rows=directory.employees.rows;
 try{const saved=JSON.parse(localStorage.getItem('orbit-client-preview-edition-aquaverse'));if(Array.isArray(saved?.employees))rows=saved.employees;}catch{}
 const known=new Set(s.people.map(p=>p.id)),today=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Bangkok',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
 for(const r of rows){
  let p=s.people.find(p=>p.id===r.id);
  if(!p){p={id:r.id,name:r.name,nameTh:r.name,department:r.department,role:r.role,roleTh:r.role,level:/supervisor/i.test(r.role)?'supervisor':'employee',managerId:'mgr',active:r.status!=='Inactive',qualifications:[],initials:r.name.split(' ').map(n=>n[0]).slice(0,2).join(''),color:'#3269ef'};s.people.push(p);}
  else {p.name=r.name;p.role=r.role;p.department=r.department;}
  if(!s.shifts.some(sh=>sh.employeeId===r.id))s.shifts.push({id:'shift-'+r.id+'-'+today,employeeId:r.id,workDate:today,start:today+'T02:00:00.000Z',end:today+'T11:00:00.000Z',location:r.department,supervisorId:'mgr'});
 }
 if(!s.migrated84){s.version++;s.migrated84=true;}
 return s;
}

const opening=new Promise((resolve,reject)=>{
  const request=indexedDB.open('orbit-aquaverse-public-demo-1',1);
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
 try{const key='orbit-client-preview-edition-aquaverse',saved=JSON.parse(localStorage.getItem(key)||'null')||Object.fromEntries(Object.entries(directory).map(([k,m])=>[k,m.rows]));const row=saved[c.payload.related.module]?.find(r=>r.id===c.payload.related.id);if(row){row.workTaskId=out.result.tasks?.[0]?.id||row.workTaskId;localStorage.setItem(key,JSON.stringify(saved));}}catch{}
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

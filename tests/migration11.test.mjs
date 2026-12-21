import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {seed,execute,visible,dayBKK} from '../work/model.mjs';

const storage=new Map();
globalThis.localStorage={getItem:key=>storage.get(key)??null,setItem:(key,value)=>storage.set(key,String(value)),removeItem:key=>storage.delete(key)};
globalThis.indexedDB={open:()=>({})};
globalThis.fetch=async resource=>new Response(await readFile(resource));
globalThis.window={dispatchEvent(){}};
const {migrate}=await import('../work/demo-storage.mjs');
const {DEPARTMENTS,saveRecord,getRegistry}=await import('../work/domain11.mjs');

test('18-department migration supplies current shifts and owned work without duplicating records',()=>{
 const state=migrate(seed('owner')),today=dayBKK(),counts={people:state.people.length,shifts:state.shifts.length,tasks:state.tasks.length,templates:state.templates.length,assets:state.assets.length};
 assert.equal(new Set(state.people.map(p=>p.departmentId)).size,18);
 for(const dept of DEPARTMENTS){
  const employees=state.people.filter(p=>p.departmentId===dept.id&&p.id!=='mgr');
  assert(employees.length,dept.name+' needs sample employees');
  for(const person of employees){
   assert.equal(person.department,dept.name);
   const shift=state.shifts.find(s=>s.employeeId===person.id&&s.workDate===today);
   assert(shift,person.id+' needs a current shift');
   assert(state.tasks.some(t=>t.employeeId===person.id&&t.shiftId===shift.id),person.id+' needs shift work');
  }
 }
 migrate(state);
 for(const [key,value]of Object.entries(counts))assert.equal(state[key].length,value,key+' duplicated');
});

test('Migrated employee saves own draft and canonical Engineering label retains asset editing',()=>{
 let state=migrate(seed('owner'));
 const marketing=state.people.find(p=>p.id==='mali'),engineering=state.people.find(p=>p.id==='chai');
 state=execute(state,marketing,{id:'own-draft',action:'business.save',payload:{kind:'Caption',title:'New opening',details:'A working caption.',ownerId:'mgr'}}).state;
 assert.equal(state.business.at(-1).ownerId,'mali');
 assert(visible(state,marketing,'owner').business.some(b=>b.title==='New opening'));
 assert(!visible(state,engineering,'owner').business.some(b=>b.title==='New opening'));
 assert.equal(engineering.department,'Engineering & Maintenance');
 state=execute(state,engineering,{id:'canonical-asset-edit',action:'asset.save',payload:{id:'PUMP-014',name:'Updated pump description',location:'Pump plant',nextService:'2027-01-01',status:'Operating'}}).state;
 assert.equal(state.assets.find(a=>a.id==='PUMP-014').status,'On hold');
});

test('Migrated safety task requires evidence and a qualified separate reviewer',()=>{
 let state=migrate(seed('owner'));
 const task=state.tasks.find(t=>t.id.startsWith('aq11-')&&t.safety&&state.people.find(p=>p.id===t.employeeId)?.level==='employee');
 assert(task);
 const employee=state.people.find(p=>p.id===task.employeeId),reviewer=state.people.find(p=>p.id===task.reviewerId);
 assert(reviewer.qualifications.includes(task.requiredQualification));
 assert.throws(()=>execute(state,employee,{id:'premature-submit',action:'task.submit',payload:{id:task.id,note:'Done'}}),/every required/);
 state=execute(state,employee,{id:'safety-checks',action:'task.check',payload:{id:task.id,checked:task.checklist.map((_,i)=>i)}}).state;
 state=execute(state,employee,{id:'safety-submit',action:'task.submit',payload:{id:task.id,note:'Required evidence recorded for review.'}}).state;
 const statuses=state.assets.map(a=>[a.id,a.status]);
 state=execute(state,reviewer,{id:'safety-review',action:'task.review',payload:{id:task.id,decision:'accept'}}).state;
 assert.equal(state.tasks.find(t=>t.id===task.id).status,'accepted');
 assert.deepEqual(state.assets.map(a=>[a.id,a.status]),statuses);
});

test('New employee after first migration receives current work and edited department refreshes metadata',()=>{
 const state=migrate(seed('owner')),initialVersion=state.version;
 const added=saveRecord('employees',{id:'EMP-AUDIT',name:'Audit guest colleague',department:'Guest Services',role:'Guest support',status:'On duty',shift:'09:00–18:00',salary:22000,joined:'2026-12-21',email:'audit@example.test',contract:'Full-time',training:'Sample record',managerId:'EMP-035',location:'Guest services'});
 assert.equal(added.departmentId,'guest');
 migrate(state);
 assert(state.version>initialVersion);
 const person=state.people.find(p=>p.id==='EMP-AUDIT'),shift=state.shifts.find(s=>s.employeeId===person.id&&s.workDate===dayBKK());
 assert(shift);assert.equal(person.departmentId,'guest');assert(state.tasks.some(t=>t.employeeId===person.id&&t.shiftId===shift.id));
 const beforeEdit=state.version;
 saveRecord('employees',{...getRegistry().employees.rows.find(p=>p.id==='EMP-AUDIT'),department:'Sales & Partnerships',role:'Sales coordinator',managerId:'EMP-087'});
 migrate(state);
 assert(state.version>beforeEdit);assert.equal(person.departmentId,'sales');assert.equal(person.department,'Sales & Partnerships');assert.equal(person.role,'Sales coordinator');
 const count=state.tasks.filter(t=>t.employeeId===person.id).length;migrate(state);assert.equal(state.tasks.filter(t=>t.employeeId===person.id).length,count);
});

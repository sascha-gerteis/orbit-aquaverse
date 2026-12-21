import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFile} from 'node:fs/promises';
import {seed,visible} from '../work/model.mjs';

// Run the real assignment builder and change/input handlers with a small DOM fixture.
// The app's imports, bootstrap and polling are excluded; no browser or server starts.
const app=await readFile(new URL('../work/app.js',import.meta.url),'utf8');
const logic=app.slice(app.indexOf('const $=s=>document.querySelector'),app.indexOf('const X=createExperience')).replaceAll('import.meta.url','"https://orbit.example/work/app.js"');

function fixture(prefill={}){
 const listeners={},nodes={},state=seed('owner');let form;
 const context=vm.createContext({
  document:{querySelector:s=>nodes[s]||null,addEventListener:(kind,fn)=>(listeners[kind]??=[]).push(fn)},
  window:{addEventListener(){}},localStorage:{getItem(){return null;}},
  location:new URL('https://orbit.example/management.html'),navigator:{onLine:true},URL,URLSearchParams,
  sample:visible(state,state.people.find(p=>p.id==='mgr'),'owner'),prefill,
  captureModal(title,body){
   const value=body.match(/<input[^>]*name="location"[^>]*value="([^"]*)"/)?.[1]||'';
   form={id:'assign-form',dataset:{},elements:{location:{name:'location',value,dataset:{}},shiftId:{},due:{},goalId:{}}};
   form.elements.location.closest=()=>form;form.elements.location.form=form;
   nodes['#assign-form']=form;
  }
 });
 vm.runInContext(logic,context);
 vm.runInContext('S=sample;openModal=captureModal;assignModal(prefill);',context);
 async function changeWho(id){
  const target={name:'employeeId',value:id,form,matches:()=>false,closest:()=>form};
  for(const listener of listeners.change)await listener({target});
 }
 function editLocation(value){form.elements.location.value=value;for(const listener of listeners.input)listener({target:form.elements.location});}
 async function changeShift(location){
  const shift={id:'alternate-shift',employeeId:'chai',location,end:'2026-12-22T11:00:00.000Z'};
  context.sample.shifts.push(shift);
  const target={name:'shiftId',value:shift.id,form,matches:()=>false,closest:()=>form};
  for(const listener of listeners.change)await listener({target});
 }
 return {get location(){return form.elements.location.value;},get field(){return form.elements.location;},changeWho,editLocation,changeShift};
}

test('Issue-prefilled location survives choosing an employee with a different shift location',async()=>{
 const f=fixture({location:'Guest facilities · lockers'});
 assert.equal(f.location,'Guest facilities · lockers');
 await f.changeWho('chai');assert.equal(f.location,'Guest facilities · lockers');
});

test('Untouched automatic location follows the employee selected',async()=>{
 const f=fixture();assert.equal(f.location,'Marketing office');
 await f.changeWho('chai');assert.equal(f.location,'Pump plant');
 await f.changeWho('som');assert.equal(f.location,'Main entrance');
});

test('A user-edited location survives an employee change',async()=>{
 const f=fixture();f.editLocation('Wave pool north gate');
 await f.changeWho('chai');assert.equal(f.location,'Wave pool north gate');
});

test('An explicit user edit is preserved even when it equals the old automatic default',async()=>{
 const f=fixture();f.editLocation('Marketing office');
 assert.equal(f.field.dataset.autoLocation,undefined);
 await f.changeWho('chai');assert.equal(f.location,'Marketing office');
});

test('A blank location can receive the new employee shift default',async()=>{
 const f=fixture({location:'Guest facilities · lockers'});f.editLocation('');
 await f.changeWho('chai');assert.equal(f.location,'Pump plant');
});

test('Shift changes update automatic defaults and preserve explicit locations',async()=>{
 const automatic=fixture();await automatic.changeShift('Jumanji plant');assert.equal(automatic.location,'Jumanji plant');
 const explicit=fixture({location:'Guest facilities · lockers'});await explicit.changeShift('Jumanji plant');assert.equal(explicit.location,'Guest facilities · lockers');
});

import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFile} from 'node:fs/promises';
import {seed,visible} from '../work/model.mjs';
const storage=new Map();
globalThis.localStorage={getItem:key=>storage.get(key)??null,setItem:(key,value)=>storage.set(key,String(value)),removeItem:key=>storage.delete(key)};
globalThis.indexedDB={open:()=>({})};
globalThis.fetch=async resource=>new Response(await readFile(resource));
const {migrate}=await import('../work/demo-storage.mjs');
const {DEPARTMENTS}=await import('../work/domain11.mjs');
const state=migrate(seed('owner'));
const source=await readFile(new URL('../work/app.js',import.meta.url),'utf8');
const logic=source.slice(source.indexOf('const $=s=>document.querySelector'),source.indexOf('const X=createExperience')).replaceAll('import.meta.url','"https://demo.example/work/app.js"');
const context=vm.createContext({document:{addEventListener(){}},window:{addEventListener(){}},navigator:{onLine:true},location:new URL('https://demo.example/team.html'),localStorage,URL,URLSearchParams,Intl,console,Date,clearTimeout,setTimeout});
vm.runInContext(logic,context);
for(const dept of DEPARTMENTS){
 const actor=state.people.find(p=>p.departmentId===dept.id&&p.id!=='mgr');
 context.demoState=visible(state,actor,'owner');
 for(const language of ['en','th']){
  context.demoLanguage=language;
  const html=vm.runInContext('S=demoState;lang=demoLanguage;section="Today";tab="";shell(today())+schedule(false)',context);
  assert(html.includes('aq-today-hero'));
  assert(html.includes('task-card'));
  assert(!html.includes('undefined'));
  assert(!html.includes('NaN'));
 }
}
assert.equal(vm.runInContext('safeLink("javascript:alert(1)")',context),'#');
assert.equal(vm.runInContext('safeLink("guide.html?topic=water")',context),'https://demo.example/guide.html?topic=water');
assert.equal(vm.runInContext('safeLink("/guide/video-openings")',context),'https://demo.example/guide.html?topic=marketing');
console.log('Today + Schedule rendered for all 18 departments in English and Thai. Guide links resolve; unsupported schemes are rejected.');

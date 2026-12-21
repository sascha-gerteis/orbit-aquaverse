import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {seed,execute,visible} from '../work/model.mjs';
const memory=new Map();
globalThis.localStorage={getItem:k=>memory.get(k)??null,setItem:(k,v)=>memory.set(k,String(v)),removeItem:k=>memory.delete(k)};
globalThis.indexedDB={open:()=>({})};
globalThis.fetch=async resource=>new Response(await readFile(resource));
globalThis.document={addEventListener(){},getElementById(){return null;},querySelector(){return null;},querySelectorAll(){return [];}};
globalThis.window={addEventListener(){},dispatchEvent(){}};
globalThis.location=new URL('https://demo.example/management.html');
globalThis.history={replaceState(_state,_title,url){globalThis.location=new URL(url,globalThis.location.href);}};
const {migrate}=await import('../work/demo-storage.mjs');
const {DEPARTMENTS,getRegistry}=await import('../work/domain11.mjs');
const {createExperience}=await import('../work/experience11.mjs');
let state=migrate(seed('owner')),actorId='mgr',section='Overview',lastHTML='',lastModal,lastAssignment,commandId=0;
const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let experience;
const context={
 getState:()=>visible(state,state.people.find(p=>p.id===actorId),'owner'),getLang:()=> 'en',getSection:()=>section,getTab:()=>'',
 go(s){section=location.pathname.endsWith('team.html')&&!['Today','My Tools','Schedule','My Team'].includes(s)?'Today':s;lastHTML=experience.render(section)||'';},
 render(){lastHTML=experience.render(section)||'';},openModal(...v){lastModal=v;},closeModal(){},toast(message){console.log('toast:',message);},
 async command(action,payload){const out=execute(state,state.people.find(p=>p.id===actorId),{id:'audit-'+(++commandId),action,payload});state=out.state;return out.result;},
 taskCard:t=>'<article>'+esc(t.title)+'</article>',teamTable:()=>'<div>team table</div>',schedule:()=>'<div>schedule</div>',assignModal:p=>{lastAssignment=p;},
 field:(label,name,value='',type='text',extra='')=>`<input name="${name}" value="${esc(value)}" type="${type}" ${extra}>`,
 select:(label,name,options,value='',extra='')=>`<select name="${name}" ${extra}>${options.map(([v,l])=>`<option value="${esc(v)}" ${v===value?'selected':''}>${esc(l)}</option>`).join('')}</select>`
};
experience=createExperience(context);
const action=async (name,data={})=>experience.handleAction({dataset:{action:name,...data}},{});
for(const s of ['Overview','Park','Team','Business','Reports']){context.go(s);assert(lastHTML.length>100,s+' should render');}
for(const dept of DEPARTMENTS){
 await action('aq-dept',{id:dept.id});
 assert(lastHTML.length>100,dept.name+' should render');
 assert(!lastHTML.includes('data-value="Tools"'),dept.name+' management must not expose staff Tools');
 assert(!lastHTML.includes('Your useful tools'),dept.name+' management must not show a staff tool panel');
 if(dept.id!=='finance')for(const value of ['Records','Tools','Work','Overview']){await action('aq-tab',{key:'tab',value});assert(lastHTML.length>100);}
}
await action('aq-dept',{id:'marketing'});assert(lastHTML.includes('search clicks · 103,180 impressions'));
await action('aq-person',{id:'mgr'});assert(lastModal[1].includes('Park leadership'));
for(const [key,module]of Object.entries(getRegistry())){
 await action('aq-collection',{key});
 assert(lastHTML.length>100,key+' should render');
 if(module.rows[0]){await action('aq-record',{collection:key,id:module.rows[0].id});assert(lastModal?.[0],key+' record opens');}
}
console.log('All management sections, all 18 departments, and all '+Object.keys(getRegistry()).length+' registers rendered without runtime errors.');
location=new URL('https://demo.example/team.html');actorId=state.people.find(p=>p.departmentId==='finance'&&p.level==='employee').id;
context.go('My Tools');await action('aq-tool',{dept:'finance',index:'0'});assert.equal(section,'My Tools');assert(lastHTML.includes('aqf-'));
actorId=state.people.find(p=>p.departmentId==='sales'&&p.level==='employee'&&p.id!=='EMP-088').id;
context.go('My Tools');await action('aq-edit-record',{key:'quotations',id:'Q-001'});
const expectedOwner=getRegistry().quotations.rows.find(r=>r.id==='Q-001').owner;
assert.notEqual(actorId,expectedOwner);assert(lastModal[1].includes(`value="${expectedOwner}" selected`));
for(const key of ['inventory','budgets']){const m=getRegistry()[key],f=m.fields.find(f=>f.key==='status');console.log(key+' statuses absent from schema:',[...new Set(m.rows.filter(r=>r.status&&!f.options?.includes(r.status)).map(r=>r.status))]);}

// New tools use the real command engine, so an unknown command cannot pass this check.
globalThis.FormData=class {constructor(form){this.values=form.values;}*[Symbol.iterator](){yield*Object.entries(this.values);}};
const toolForm={id:'aq-tool-form',dataset:{kind:'Group visit brief'},values:{title:'Audit visit handover',details:'Arrival time and named contact.',scheduledAt:''},querySelector(){return null;}};
await experience.handleSubmit(toolForm,{});
assert(state.business.some(r=>r.title==='Audit visit handover'&&r.ownerId===actorId));

// The enhanced views surface native reports while preserving the engine's reporter/manager visibility.
actorId='som';
const report=await context.command('incident.create',{title:'Audit locker issue',description:'Restricted handover detail',location:'Lockers',restricted:true});
context.go('My Team');assert(lastHTML.includes('Audit locker issue'));
await action('aq-issue',{id:report.id});assert(lastModal[1].includes('Restricted handover detail'));
actorId='mali';context.go('My Team');assert(!lastHTML.includes('Audit locker issue'));
actorId='mgr';location=new URL('https://demo.example/management.html');context.go('Park');assert(lastHTML.includes('Audit locker issue'));

// Linked checks carry a nonempty approved-procedure checklist into the native assignment form.
const target=getRegistry().waterquality.rows[0];
await action('aq-assign-record',{key:'waterquality',id:target.id});
assert(lastAssignment.safety);assert.equal(lastAssignment.checklist.length,3);assert.deepEqual(lastAssignment.related,{module:'waterquality',id:target.id});

// Negative operating result values remain inside the chart plotting region.
context.go('Overview');await action('aq-tab',{key:'measure',value:'result'});
const path=lastHTML.match(/class="aq-chart-line" d="([^"]+)"/)[1];
for(const pair of path.matchAll(/[ML]([\d.-]+),([\d.-]+)/g)){assert(Number(pair[2])>=20&&Number(pair[2])<=204);}
assert(lastHTML.includes('aq-chart-zero'));

// Supporting records return to their originating page; help follows the actual page/topic.
context.go('Reports');await action('aq-collection',{key:'ledger'});await action('aq-back');assert.equal(section,'Reports');assert(lastHTML.includes('A clear brief. The source behind every figure.'));
experience.openHelp();assert(lastModal[1].includes('guide.html?topic=reports'));
actorId='mali';location=new URL('https://demo.example/team.html');context.go('Schedule');experience.openHelp();assert(lastModal[1].includes('guide.html?topic=schedule'));
console.log('Targeted checks passed: Finance employee route, preserved record owner, saved draft command, restricted reported issues, linked safety checklist, negative chart bounds, Back navigation and page help IDs.');

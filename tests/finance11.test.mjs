import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {FINANCE_STORAGE_KEY,FINANCE_VIEW_STORAGE_KEY,REVENUE_KEYS,COST_KEYS,SCENARIOS,addDays,normalizeDailyOperations,actualsFor,deriveBaseline,validateAssumptions,operatingDates,buildForecast,buildBudget,defaultCashAssumptions,validateCashAssumptions,buildCashPlan,financeCSV,readFinancePlan,persistFinancePlan,createFinance} from '../work/finance11.mjs';
const round=n=>Math.round(n*100)/100;
const total=(rows,key)=>round(rows.reduce((n,r)=>n+(typeof key==='function'?key(r):r[key]),0));
const fixture=Array.from({length:45},(_,i)=>{
 const date=addDays('2026-11-06',i),closed=new Date(date+'T12:00:00Z').getUTCDay()===3,paidAttendance=closed?0:200+(i%5)*25,complimentaryAttendance=closed?0:Math.round(paidAttendance*.1),attendance=paidAttendance+complimentaryAttendance;
 const r={date,paidAttendance,complimentaryAttendance,attendance,admissionsRevenue:paidAttendance*500,foodRevenue:attendance*90,retailRevenue:attendance*30,cabanaRevenue:attendance*12,lockerRevenue:attendance*8,eventRevenue:closed?0:7500,otherRevenue:attendance*5,costBreakdown:{staff:35000,utilities:closed?8000:12000,maintenance:6000,marketing:3000,consumables:attendance*35,other:2500}};
 r.revenue=total(REVENUE_KEYS,k=>r[k]);r.operatingCosts=total(COST_KEYS,k=>r.costBreakdown[k]);return r;
});
const forecast=()=>buildForecast(fixture,SCENARIOS.base);
const zeroGrowth={...Object.fromEntries(['attendanceChangePct','ticketYieldChangePct','ancillarySpendChangePct','eventRevenueChangePct','staffCostChangePct','utilitiesCostChangePct','maintenanceCostChangePct','marketingCostChangePct','otherCostChangePct'].map(k=>[k,0])),closedWeekday:3};
function memoryStorage(initial={}){let content=Object.keys(initial).length?JSON.stringify(initial):null;return {getItem:key=>key===FINANCE_STORAGE_KEY?content:null,setItem(key,value){assert.equal(key,FINANCE_STORAGE_KEY);content=value;},raw:()=>content};}

test('actuals use one coherent source and include closed-day costs',()=>{
 const before=JSON.stringify(fixture),a=actualsFor(fixture,30),selected=fixture.slice(-30);
 assert.equal(a.rows.length,30);assert.equal(a.start,selected[0].date);assert.equal(a.end,'2026-12-20');
 assert.equal(a.totals.revenue,total(selected,'revenue'));assert.equal(a.totals.operatingCosts,total(selected,'operatingCosts'));
 assert.equal(a.totals.operatingProfit,round(a.totals.revenue-a.totals.operatingCosts));
 assert.ok(a.rows.some(r=>r.attendance===0&&r.operatingCosts>0));assert.equal(JSON.stringify(fixture),before);
});

test('reconciliation detects offsetting errors rather than trusting net difference',()=>{
 const rows=structuredClone(fixture);rows[0].revenue+=100;rows[1].revenue-=100;rows[2].attendance++;rows[3].operatingCosts+=3;
 const a=actualsFor(rows,'all');assert.equal(a.checks.revenueDifference,0);assert.equal(a.checks.revenueMismatchDays,2);assert.equal(a.checks.attendanceMismatchDays,1);assert.equal(a.checks.costMismatchDays,1);
 const duplicated=actualsFor([...fixture,fixture[0]],'all');assert.equal(duplicated.checks.duplicateDays,1);
});

test('forecast is January–December 2027 with reconciled monthly components',()=>{
 const f=forecast();assert.equal(f.startDate,'2027-01-01');assert.equal(f.months.length,12);assert.equal(f.months.at(-1).month,'2027-12');
 for(const m of f.months){assert.equal(m.attendance,m.paidAttendance+m.complimentaryAttendance);assert.equal(m.revenue,total(REVENUE_KEYS,k=>m[k]));assert.equal(m.operatingCosts,total(COST_KEYS,k=>m.costBreakdown[k]));assert.equal(m.operatingProfit,round(m.revenue-m.operatingCosts));assert.ok(Number.isFinite(m.margin));}
 assert.equal(f.totals.revenue,total(f.months,'revenue'));assert.equal(f.totals.operatingProfit,total(f.months,'operatingProfit'));
});

test('operating calendar counts weekly closure and additional closure once',()=>{
 const a=validateAssumptions({...zeroGrowth,closedDates:['2027-01-01','2027-01-06','2027-01-01']},deriveBaseline(fixture)),dates=operatingDates('2027-01',a);
 assert.equal(dates.length,26);assert.ok(!dates.includes('2027-01-01'));assert.ok(dates.every(d=>new Date(d+'T12:00:00Z').getUTCDay()!==3));
 const f=buildForecast(fixture,a);assert.equal(f.months[0].operatingDays,26);
});

test('complimentary attendance adds no admission revenue',()=>{
 const paid=buildForecast(fixture,{...zeroGrowth,complimentarySharePct:0}),mixed=buildForecast(fixture,{...zeroGrowth,complimentarySharePct:20});
 assert.equal(paid.totals.paidAttendance,mixed.totals.paidAttendance);assert.equal(paid.totals.admissionsRevenue,mixed.totals.admissionsRevenue);
 assert.equal(paid.totals.complimentaryAttendance,0);assert.ok(mixed.totals.complimentaryAttendance>0);assert.ok(mixed.totals.foodRevenue>paid.totals.foodRevenue);assert.ok(mixed.totals.costBreakdown.consumables>paid.totals.costBreakdown.consumables);
});

test('zero visitor volume retains fixed costs and does not invent admission sales',()=>{
 const f=buildForecast(fixture,{...zeroGrowth,attendanceChangePct:-100});
 assert.equal(f.totals.paidAttendance,0);assert.equal(f.totals.admissionsRevenue,0);assert.equal(f.totals.ancillaryRevenue,0);assert.equal(f.totals.costBreakdown.consumables,0);assert.ok(f.totals.costBreakdown.staff>0);assert.ok(f.totals.costBreakdown.utilities>0);
});

test('a fully closed month has no visits or event revenue but fixed costs continue',()=>{
 const closed=Array.from({length:31},(_,i)=>addDays('2027-01-01',i));const f=buildForecast(fixture,{...zeroGrowth,closedDates:closed});
 const january=f.months[0];assert.equal(january.operatingDays,0);assert.equal(january.attendance,0);assert.equal(january.revenue,0);assert.ok(january.operatingCosts>0);
});

test('monthly profile changes only the selected attendance profile month',()=>{
 const base=buildForecast(fixture,zeroGrowth),profile=buildForecast(fixture,{...zeroGrowth,monthlyAttendancePct:{1:150}});
 assert.ok(profile.months[0].paidAttendance>base.months[0].paidAttendance);assert.equal(profile.months[1].paidAttendance,base.months[1].paidAttendance);
});

test('low/base/high scenarios and independent budgets are distinct',()=>{
 const low=buildForecast(fixture,SCENARIOS.low),base=forecast(),high=buildForecast(fixture,SCENARIOS.high);
 assert.ok(low.totals.attendance<base.totals.attendance);assert.ok(base.totals.attendance<high.totals.attendance);assert.ok(low.totals.revenue<base.totals.revenue);assert.ok(base.totals.revenue<high.totals.revenue);
 const overrides={'2027-01':{revenue:1234567,operatingCosts:765432,savedAt:'2026-12-21T00:00:00Z'}},budget=buildBudget(base,overrides);
 buildForecast(fixture,{...SCENARIOS.base,attendanceChangePct:200});assert.deepEqual(buildBudget(base,overrides),budget);assert.equal(budget.months[0].operatingProfit,469135);assert.equal(budget.months[1].revenue,base.months[1].revenue);
});

test('cash includes 91 days, 13 continuous weeks and exact balance equations',()=>{
 const c=buildCashPlan(forecast(),{...defaultCashAssumptions(fixture),openingCash:1250000});
 assert.equal(c.days.length,91);assert.equal(c.weeks.length,13);assert.equal(c.start,'2027-01-01');assert.equal(c.end,'2027-04-01');
 for(let i=1;i<c.weeks.length;i++)assert.equal(c.weeks[i].openingCash,c.weeks[i-1].closingCash);
 for(const key of ['cashDifference','receivableDifference','payableDifference'])assert.equal(c.totals[key],0);
 assert.equal(c.minimum,Math.min(c.assumptions.openingCash,...c.days.map(d=>d.closingCash)));
});

test('zero-lag collections and payments reconcile to earned revenue and costs',()=>{
 const f=forecast(),c=buildCashPlan(f,{openingCash:100000,openingReceivables:0,openingPayables:0,sameDayCollectionPct:100,creditCostPct:0,collectionLagDays:0,paymentLagDays:0});
 assert.equal(c.totals.collections,c.totals.revenueEarned);assert.equal(c.totals.operatingPayments,c.totals.operatingCosts);assert.equal(c.totals.receivables,0);assert.equal(c.totals.payables,0);
 const jan=c.days.filter(d=>d.date.startsWith('2027-01'));assert.equal(total(jan,'revenueEarned'),f.months[0].revenue);assert.equal(total(jan,'operatingCosts'),f.months[0].operatingCosts);
});

test('long payment lags preserve unpaid balances beyond the 13-week window',()=>{
 const c=buildCashPlan(forecast(),{openingCash:5000000,openingReceivables:12345,openingPayables:54321,sameDayCollectionPct:0,collectionLagDays:365,creditCostPct:100,paymentLagDays:365});
 assert.equal(c.totals.collections,0);assert.equal(c.totals.supplierPayments,0);assert.equal(c.totals.receivables,round(12345+c.totals.revenueEarned));assert.equal(c.totals.payables,round(54321+c.totals.operatingCosts-c.totals.staffPayments));
});

test('capex is paid only on enabled dates inside the cash window and never enters operating result',()=>{
 const f=forecast(),profit=f.totals.operatingProfit,input={openingCash:1000000,sameDayCollectionPct:100,creditCostPct:0},capex=[{id:'a',date:'2027-01-01',amount:100.01},{id:'b',date:'2027-04-01',amount:200.02},{id:'c',date:'2027-04-02',amount:400},{id:'d',date:'2027-02-01',amount:800,enabled:false},{id:'e',date:'2026-12-31',amount:1600}];
 const yes=buildCashPlan(f,input,capex),no=buildCashPlan(f,{...input,includeCapex:false},capex);
 assert.equal(yes.totals.capex,300.03);assert.equal(no.totals.capex,0);assert.equal(round(no.totals.closingCash-yes.totals.closingCash),300.03);assert.equal(f.totals.operatingProfit,profit);assert.equal(yes.totals.operatingCosts,no.totals.operatingCosts);assert.equal(yes.totals.receivables,no.totals.receivables);
});

test('integer-cent allocation preserves small monthly amounts exactly',()=>{
 const f=forecast();for(const m of f.months){m.revenue=1.01;m.operatingCosts=.61;m.costBreakdown.staff=.31;}
 const c=buildCashPlan(f,{sameDayCollectionPct:33,collectionLagDays:3,creditCostPct:37,paymentLagDays:4});
 const jan=c.days.filter(d=>d.date.startsWith('2027-01'));assert.equal(total(jan,'revenueEarned'),1.01);assert.equal(total(jan,'operatingCosts'),.61);
 assert.equal(c.totals.cashDifference,0);assert.equal(c.totals.receivableDifference,0);assert.equal(c.totals.payableDifference,0);
});

test('assumptions reject invalid dates, infinite growth and invalid percentages',()=>{
 assert.throws(()=>validateAssumptions({closedDates:['2027-02-30']}));assert.throws(()=>validateAssumptions({attendanceChangePct:Infinity}));assert.throws(()=>validateAssumptions({complimentarySharePct:100}));assert.throws(()=>validateAssumptions({closedWeekday:3.5}));assert.throws(()=>validateCashAssumptions({paymentLagDays:1.5}));assert.throws(()=>validateCashAssumptions({sameDayCollectionPct:101}));assert.throws(()=>buildBudget(forecast(),{'2027-01':{revenue:-1}}));
});

test('CSV has quoted fields, metadata and inert formula-like labels',()=>{
 const csv=financeCSV([{name:'=SUM(A1:A2)',amount:-123.5,note:'A "quoted", label'}]);assert.ok(csv.startsWith('\uFEFF'));assert.ok(csv.includes('"\'=SUM(A1:A2)"'));assert.ok(csv.includes('"-123.5"'));assert.ok(csv.includes('"A ""quoted"", label"'));
});

test('persist merges from the latest saved plan and never touches Hospitality data',()=>{
 const storage=memoryStorage({scenario:'base',budgets:{'2027-01':{revenue:100,operatingCosts:50}}});
 assert.equal(persistFinancePlan(storage,p=>({...p,cash:{openingCash:999}}),'Cash').ok,true);
 assert.equal(persistFinancePlan(storage,p=>({...p,scenario:'high'}),'Scenario').ok,true);
 const plan=readFinancePlan(storage);assert.equal(plan.cash.openingCash,999);assert.equal(plan.budgets['2027-01'].revenue,100);assert.equal(plan.history.length,2);assert.equal(plan.scenario,'high');
});

test('storage failure is reported without modifying the previous plan',()=>{
 const storage=memoryStorage({scenario:'low'}),before=storage.raw();storage.setItem=()=>{throw new Error('Quota exceeded');};
 const result=persistFinancePlan(storage,p=>({...p,scenario:'high'}),'Test');assert.equal(result.ok,false);assert.match(result.error,/Quota/);assert.equal(storage.raw(),before);assert.equal(readFinancePlan(storage).scenario,'low');
});

test('UI contract renders all six views and dispatches only its own actions',async()=>{
 const storage=memoryStorage(),modals=[],api=createFinance({getDailyOperations:()=>fixture,storage,render:()=>{},toast:()=>{},openModal:(...args)=>modals.push(args)});
 for(const tab of ['overview','actuals','budget','forecast','cash','assumptions']){assert.equal(await api.handleAction({dataset:{action:'finance-nav',tab}}),true);const html=api.render();assert.ok(html.includes('data-finance-view="'+tab+'"'));assert.ok(!/\bNaN\b|\bundefined\b/.test(html));assert.ok(!/room.?night|RevPAR|housekeeping|ADR/i.test(html));}
 assert.equal(await api.handleAction({dataset:{action:'aq-test'}}),false);assert.equal(await api.handleChange({dataset:{}}),false);
 await api.handleAction({dataset:{action:'finance-budget-edit',month:'2027-01'}});assert.ok(modals.at(-1)[1].includes('id="finance-budget-form"'));
});

test('integration sample closes match component totals and the forecast contract',async()=>{
 const rows=JSON.parse(await readFile(new URL('../work/daily-operations11.json',import.meta.url),'utf8'));
 const a=actualsFor(rows,'all');assert.equal(a.rows.length,45);assert.equal(a.end,'2026-12-20');assert.equal(a.checks.revenueMismatchDays,0);assert.equal(a.checks.costMismatchDays,0);assert.equal(a.checks.attendanceMismatchDays,0);
 const f=buildForecast(rows,SCENARIOS.base),c=buildCashPlan(f,defaultCashAssumptions(rows));assert.equal(f.startDate,'2027-01-01');assert.equal(c.totals.cashDifference,0);assert.ok(f.totals.revenue>0);assert.ok(c.weeks.every(w=>Number.isFinite(w.closingCash)));
});

test('default numeric form values satisfy their browser range and step constraints',async()=>{
 const rows=JSON.parse(await readFile(new URL('../work/daily-operations11.json',import.meta.url),'utf8')),modals=[];
 const api=createFinance({getDailyOperations:()=>rows,storage:memoryStorage(),render:()=>{},toast:()=>{},openModal:(title,body)=>modals.push(body)});
 await api.handleAction({dataset:{action:'finance-nav',tab:'assumptions'}});
 const forms=[api.render()];
 for(const dataset of [{action:'finance-budget-edit',month:'2027-01'},{action:'finance-cash-edit'},{action:'finance-capital-add'}]){await api.handleAction({dataset});forms.push(modals.at(-1));}
 let checked=0;
 for(const html of forms)for(const [input] of html.matchAll(/<input\b[^>]*type="number"[^>]*>/g)){
  const attrs=Object.fromEntries([...input.matchAll(/([\w-]+)="([^"]*)"/g)].map(m=>[m[1],m[2]])),value=Number(attrs.value),min=Number(attrs.min),max=Number(attrs.max),step=Number(attrs.step);
  assert.ok(Number.isFinite(value),attrs.name+' has a finite default');assert.ok(value>=min&&value<=max,attrs.name+' fits its range');
  if(attrs.step!=='any'){const increments=(value-min)/step;assert.ok(Math.abs(increments-Math.round(increments))<1e-5,attrs.name+' accepts its default without native stepMismatch');}
  checked++;
 }
 assert.ok(checked>=30,'assumptions and modal numeric defaults were examined');
});

test('inline assumptions survive shell refresh and are applied only after save',async()=>{
 const original={document:globalThis.document,window:globalThis.window,FormData:globalThis.FormData},listeners={},storage=memoryStorage();
 try{
  globalThis.document={addEventListener:(type,fn)=>{listeners['document-'+type]=fn;},querySelector:()=>null};
  globalThis.window={addEventListener:(type,fn)=>{listeners['window-'+type]=fn;}};
  globalThis.FormData=class{constructor(form){this.values=form.values;}get(key){return this.values[key]??null;}has(key){return Object.hasOwn(this.values,key);}};
  const api=createFinance({getDailyOperations:()=>fixture,storage,render:()=>{},toast:()=>{}}),values={...SCENARIOS.base,attendanceChangePct:'23',complimentarySharePct:'3',closedWeekday:'3',closedDates:'2027-01-01',...Object.fromEntries(Array.from({length:12},(_,i)=>['profile-'+(i+1),'100']))};
  const form={id:'finance-assumptions-form',dataset:{scenario:'base'},values,reportValidity:()=>true,querySelector:()=>({textContent:'',focus:()=>{}})};
  await api.handleAction({dataset:{action:'finance-nav',tab:'assumptions'}});
  listeners['document-input']({target:{closest:()=>form}});
  await api.handleAction({dataset:{action:'finance-nav',tab:'forecast'}});
  assert.equal(readFinancePlan(storage).scenarios,undefined);
  await api.handleAction({dataset:{action:'finance-nav',tab:'assumptions'}});
  assert.match(api.render(),/name="attendanceChangePct" value="23"/);
  await api.handleSubmit(form,{preventDefault:()=>{}});
  assert.equal(readFinancePlan(storage).scenarios.base.attendanceChangePct,23);
  assert.match(api.render(),/data-finance-view="forecast"/);
 }finally{for(const key of Object.keys(original)){if(original[key]===undefined)delete globalThis[key];else globalThis[key]=original[key];}}
});

test('cross-tab finance refresh respects an open editor or modal',()=>{
 const original={document:globalThis.document,window:globalThis.window},listeners={};let editing=false,visible=true,renders=0;
 try{
  globalThis.document={addEventListener:()=>{},querySelector:selector=>selector==='[data-finance-view]'?(visible?{}:null):(editing?{}:null)};
  globalThis.window={addEventListener:(type,fn)=>{listeners[type]=fn;}};
  createFinance({getDailyOperations:()=>fixture,storage:memoryStorage(),render:()=>{renders++;}});
  listeners.storage({key:FINANCE_STORAGE_KEY});assert.equal(renders,1);
  editing=true;listeners.storage({key:FINANCE_STORAGE_KEY});assert.equal(renders,1);
  editing=false;visible=false;listeners.storage({key:FINANCE_STORAGE_KEY});assert.equal(renders,1);
  visible=true;listeners.storage({key:'unrelated-key'});assert.equal(renders,1);
 }finally{for(const key of Object.keys(original)){if(original[key]===undefined)delete globalThis[key];else globalThis[key]=original[key];}}
});

test('finance view restores per tab, accepts only known views and tolerates blocked session storage',async()=>{
 const sessionStorage={value:'cash',getItem(key){assert.equal(key,FINANCE_VIEW_STORAGE_KEY);return this.value;},setItem(key,value){assert.equal(key,FINANCE_VIEW_STORAGE_KEY);this.value=value;}};
 const context={getDailyOperations:()=>fixture,storage:memoryStorage(),sessionStorage,render:()=>{}};
 const first=createFinance(context);assert.match(first.render(),/data-finance-view="cash"/);
 await first.handleAction({dataset:{action:'finance-nav',tab:'actuals'}});assert.equal(sessionStorage.value,'actuals');
 assert.match(createFinance(context).render(),/data-finance-view="actuals"/);
 await first.handleAction({dataset:{action:'finance-nav',tab:'unknown'}});assert.equal(sessionStorage.value,'actuals');
 sessionStorage.value='unknown';assert.match(createFinance(context).render(),/data-finance-view="overview"/);
 const blocked=createFinance({...context,sessionStorage:{getItem(){throw new Error('Unavailable');},setItem(){throw new Error('Unavailable');}}});
 await blocked.handleAction({dataset:{action:'finance-nav',tab:'forecast'}});assert.match(blocked.render(),/data-finance-view="forecast"/);
});

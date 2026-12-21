/* ORBIT Aquaverse 11 — illustrative operating plan, independent of posted sample closes. */
export const FINANCE_STORAGE_KEY = 'orbit-aquaverse-finance-v11';
export const FINANCE_VIEW_STORAGE_KEY = 'orbit-aquaverse-finance-view-v11';
export const REVENUE_KEYS = ['admissionsRevenue','foodRevenue','retailRevenue','cabanaRevenue','lockerRevenue','eventRevenue','otherRevenue'];
export const COST_KEYS = ['staff','utilities','maintenance','marketing','consumables','other'];
export const SCENARIOS = Object.freeze({
  low: Object.freeze({label:'Lower attendance',attendanceChangePct:-15,ticketYieldChangePct:-3,ancillarySpendChangePct:-5,eventRevenueChangePct:-15,staffCostChangePct:3,utilitiesCostChangePct:5,maintenanceCostChangePct:5,marketingCostChangePct:3,otherCostChangePct:5}),
  base: Object.freeze({label:'Base plan',attendanceChangePct:4,ticketYieldChangePct:2,ancillarySpendChangePct:3,eventRevenueChangePct:5,staffCostChangePct:3,utilitiesCostChangePct:3,maintenanceCostChangePct:3,marketingCostChangePct:3,otherCostChangePct:3}),
  high: Object.freeze({label:'Higher attendance',attendanceChangePct:16,ticketYieldChangePct:3,ancillarySpendChangePct:7,eventRevenueChangePct:15,staffCostChangePct:5,utilitiesCostChangePct:3,maintenanceCostChangePct:3,marketingCostChangePct:5,otherCostChangePct:3})
});
const round = n => { const value=Math.round((Number(n) + Number.EPSILON) * 100) / 100;return value===0?0:value; };
const number = (v, fallback=0) => Number.isFinite(Number(v)) ? Number(v) : fallback;
const sum = (xs,key) => round(xs.reduce((n,x)=>n+number(typeof key==='function'?key(x):x[key]),0));
const cents = v => Math.round(number(v)*100);
const moneyFromCents = n => n/100;
const dateRE=/^\d{4}-\d{2}-\d{2}$/;
const validDate = s => typeof s==='string' && dateRE.test(s) && Number.isFinite(Date.parse(s+'T12:00:00Z')) && new Date(s+'T12:00:00Z').toISOString().slice(0,10)===s;
export const addDays = (iso,n) => { const d=new Date(iso+'T12:00:00Z');d.setUTCDate(d.getUTCDate()+n);return d.toISOString().slice(0,10); };
const monthDays = month => new Date(Date.UTC(Number(month.slice(0,4)),Number(month.slice(5,7)),0)).getUTCDate();
const monthAfter = iso => {const d=new Date(iso+'T12:00:00Z');d.setUTCMonth(d.getUTCMonth()+1,1);return d.toISOString().slice(0,10);};
const esc = s => String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const clone = v => JSON.parse(JSON.stringify(v));
const M = v => '฿'+number(v).toLocaleString('en-GB',{maximumFractionDigits:0});
const N = v => number(v).toLocaleString('en-GB',{maximumFractionDigits:0});
const shortMoney = v => Math.abs(v)>=1e6 ? '฿'+(v/1e6).toLocaleString('en-GB',{maximumFractionDigits:2})+'m' : M(v);
const monthName = month => new Date(month+'-01T12:00:00Z').toLocaleDateString('en-GB',{month:'short',year:'numeric',timeZone:'UTC'});
const dateName = date => validDate(date) ? new Date(date+'T12:00:00Z').toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'}) : String(date||'');
const sign = n => n>0?'+':'';
const percent = n => number(n).toLocaleString('en-GB',{maximumFractionDigits:1})+'%';

export function normalizeDailyOperations(rows=[]) {
  return rows.filter(r=>validDate(r.date)).map(r=>{
    const o={...r,date:r.date};
    for(const k of REVENUE_KEYS) o[k]=round(number(r[k]));
    o.paidAttendance=Math.max(0,Math.round(number(r.paidAttendance)));
    o.complimentaryAttendance=Math.max(0,Math.round(number(r.complimentaryAttendance)));
    o.attendance=o.paidAttendance+o.complimentaryAttendance;
    o.reportedAttendance=number(r.attendance,o.attendance);
    o.revenue=sum(REVENUE_KEYS,k=>o[k]);
    o.reportedRevenue=round(number(r.revenue,o.revenue));
    const raw=r.costBreakdown || (typeof r.operatingCosts==='object'?r.operatingCosts:{});
    o.costBreakdown=Object.fromEntries(COST_KEYS.map(k=>[k,round(number(raw[k]))]));
    o.operatingCosts=round(typeof r.operatingCosts==='number'?r.operatingCosts:sum(COST_KEYS,k=>o.costBreakdown[k]));
    o.unallocatedCosts=round(o.operatingCosts-sum(COST_KEYS,k=>o.costBreakdown[k]));
    o.operatingProfit=round(o.revenue-o.operatingCosts);
    return o;
  }).sort((a,b)=>a.date.localeCompare(b.date));
}

export function actualsFor(rows=[],days=30) {
  const normalized=normalizeDailyOperations(rows),end=normalized.at(-1)?.date;
  const start=end&&days!=='all'?addDays(end,-Math.max(1,number(days,30))+1):normalized[0]?.date;
  const selected=normalized.filter(r=>!start||r.date>=start);
  const totals=Object.fromEntries([...REVENUE_KEYS,'paidAttendance','complimentaryAttendance','attendance','revenue','operatingCosts','operatingProfit','unallocatedCosts'].map(k=>[k,sum(selected,k)]));
  totals.costBreakdown=Object.fromEntries(COST_KEYS.map(k=>[k,sum(selected,r=>r.costBreakdown[k])]));
  totals.admissionYield=totals.paidAttendance?round(totals.admissionsRevenue/totals.paidAttendance):0;
  totals.spendPerVisitor=totals.attendance?round(totals.revenue/totals.attendance):0;
  totals.margin=totals.revenue?totals.operatingProfit/totals.revenue*100:0;
  const checks={revenueDifference:sum(selected,r=>r.reportedRevenue-r.revenue),costDifference:sum(selected,'unallocatedCosts'),attendanceDifference:sum(selected,r=>r.reportedAttendance-r.attendance),duplicateDays:selected.length-new Set(selected.map(r=>r.date)).size};
  checks.revenueMismatchDays=selected.filter(r=>Math.abs(r.reportedRevenue-r.revenue)>0.01).length;
  checks.costMismatchDays=selected.filter(r=>Math.abs(r.unallocatedCosts)>0.01).length;
  checks.attendanceMismatchDays=selected.filter(r=>r.reportedAttendance!==r.attendance).length;
  return {rows:selected,totals,checks,start:selected[0]?.date,end:selected.at(-1)?.date};
}

export function deriveBaseline(rows=[]) {
  const data=normalizeDailyOperations(rows),open=data.filter(r=>r.attendance>0),count=data.length,attendance=sum(data,'attendance'),paid=sum(data,'paidAttendance');
  const costs=Object.fromEntries(COST_KEYS.map(k=>[k,sum(data,r=>r.costBreakdown[k])]));
  costs.other=round(costs.other+sum(data,'unallocatedCosts'));
  return {data,days:count,operatingDays:open.length,start:data[0]?.date,end:data.at(-1)?.date,attendance,paidAttendance:paid,paidPerOperatingDay:open.length?paid/open.length:0,complimentarySharePct:attendance?sum(data,'complimentaryAttendance')/attendance*100:0,ticketYield:paid?sum(data,'admissionsRevenue')/paid:0,ancillaryPerVisitor:Object.fromEntries(['foodRevenue','retailRevenue','cabanaRevenue','lockerRevenue','otherRevenue'].map(k=>[k,attendance?sum(data,k)/attendance:0])),eventPerOperatingDay:open.length?sum(data,'eventRevenue')/open.length:0,costPerCalendarDay:Object.fromEntries(COST_KEYS.map(k=>[k,count?costs[k]/count:0])),consumablesPerVisitor:attendance?costs.consumables/attendance:0,attendancePerCalendarDay:count?attendance/count:0};
}
const DRIVER_FIELDS=[
  ['attendanceChangePct','Paid attendance',-100,300,'Change from sample visitors per operating day'],
  ['ticketYieldChangePct','Admission yield',-100,300,'Change in recorded admission revenue per paid visit'],
  ['ancillarySpendChangePct','Visitor spending',-100,300,'F&B, retail, cabanas, lockers and other revenue per visitor'],
  ['eventRevenueChangePct','Event service revenue',-100,300,'Separate event revenue; admissions are already counted above'],
  ['staffCostChangePct','Staff cost',-100,300,'Calendar-day staffing cost'],
  ['utilitiesCostChangePct','Utilities cost',-100,300,'65% fixed, 35% linked to attendance volume'],
  ['maintenanceCostChangePct','Maintenance cost',-100,300,'Planned operating maintenance; capital projects are separate'],
  ['marketingCostChangePct','Marketing cost',-100,300,'Existing marketing spend; no attributed revenue added again'],
  ['otherCostChangePct','Supplies and other costs',-100,300,'Supplies follow attendance; other costs follow calendar days']
];

export function validateAssumptions(values={},baseline={}) {
  const base={...SCENARIOS.base,complimentarySharePct:round(number(baseline.complimentarySharePct)),closedWeekday:3,closedDates:[],monthlyAttendancePct:{}};
  const out={...base,...values};
  for(const [key,,min,max] of DRIVER_FIELDS){const value=Number(out[key]);if(!Number.isFinite(value)||value<min||value>max)throw new Error('Check '+key+': expected '+min+' to '+max+'%.');out[key]=value;}
  out.complimentarySharePct=Number(out.complimentarySharePct);
  if(!Number.isFinite(out.complimentarySharePct)||out.complimentarySharePct<0||out.complimentarySharePct>90)throw new Error('Complimentary share must be between 0% and 90%.');
  out.closedWeekday=Number(out.closedWeekday);
  if(!Number.isInteger(out.closedWeekday)||out.closedWeekday < -1||out.closedWeekday>6)throw new Error('Choose a valid weekly closed day.');
  const closed=typeof out.closedDates==='string'?out.closedDates.split(/[\s,;]+/).filter(Boolean):out.closedDates;
  if(!Array.isArray(closed)||closed.some(d=>!validDate(d)))throw new Error('Use YYYY-MM-DD for each additional closed date.');
  out.closedDates=[...new Set(closed)].sort();
  out.monthlyAttendancePct={};
  for(let m=1;m<=12;m++){const n=Number(values.monthlyAttendancePct?.[m]??100);if(!Number.isFinite(n)||n<0||n>300)throw new Error('Monthly attendance profile must be between 0% and 300%.');out.monthlyAttendancePct[m]=n;}
  return out;
}
export function operatingDates(month,assumptions) {
  const dates=[];
  for(let day=1;day<=monthDays(month);day++){const iso=month+'-'+String(day).padStart(2,'0');if(new Date(iso+'T12:00:00Z').getUTCDay()!==assumptions.closedWeekday&&!assumptions.closedDates.includes(iso))dates.push(iso);}
  return dates;
}

export function buildForecast(daily=[],values={},options={}) {
  const baseline=deriveBaseline(daily),assumptions=validateAssumptions(values,baseline);
  if(!baseline.days)return {months:[],totals:{},baseline,assumptions,missing:true,startDate:null};
  const startDate=options.startDate||monthAfter(baseline.end);
  if(!validDate(startDate)||!startDate.endsWith('-01'))throw new Error('Forecast start must be the first day of a month.');
  const months=[];
  for(let i=0;i<12;i++){
    const d=new Date(startDate+'T12:00:00Z');d.setUTCMonth(d.getUTCMonth()+i,1);
    const month=d.toISOString().slice(0,7),calendarDays=monthDays(month),openDates=operatingDates(month,assumptions),openDays=openDates.length,profile=assumptions.monthlyAttendancePct[d.getUTCMonth()+1]/100;
    const paidAttendance=Math.max(0,Math.round(baseline.paidPerOperatingDay*openDays*(1+assumptions.attendanceChangePct/100)*profile));
    const complimentaryAttendance=Math.max(0,Math.round(paidAttendance*assumptions.complimentarySharePct/(100-assumptions.complimentarySharePct)));
    const attendance=paidAttendance+complimentaryAttendance,ticketYield=baseline.ticketYield*(1+assumptions.ticketYieldChangePct/100);
    const row={month,calendarDays,operatingDays:openDays,openDates,paidAttendance,complimentaryAttendance,attendance,ticketYield:round(ticketYield),admissionsRevenue:round(paidAttendance*ticketYield)};
    for(const key of ['foodRevenue','retailRevenue','cabanaRevenue','lockerRevenue','otherRevenue'])row[key]=round(attendance*baseline.ancillaryPerVisitor[key]*(1+assumptions.ancillarySpendChangePct/100));
    row.eventRevenue=round(baseline.eventPerOperatingDay*openDays*(1+assumptions.eventRevenueChangePct/100));
    row.revenue=sum(REVENUE_KEYS,k=>row[k]);
    row.ancillaryRevenue=round(row.revenue-row.admissionsRevenue-row.eventRevenue);
    const sourceVolume=baseline.attendancePerCalendarDay*calendarDays,volume=sourceVolume?attendance/sourceVolume:1;
    row.costBreakdown={
      staff:round(baseline.costPerCalendarDay.staff*calendarDays*(1+assumptions.staffCostChangePct/100)),
      utilities:round(baseline.costPerCalendarDay.utilities*calendarDays*(0.65+0.35*volume)*(1+assumptions.utilitiesCostChangePct/100)),
      maintenance:round(baseline.costPerCalendarDay.maintenance*calendarDays*(1+assumptions.maintenanceCostChangePct/100)),
      marketing:round(baseline.costPerCalendarDay.marketing*calendarDays*(1+assumptions.marketingCostChangePct/100)),
      consumables:round(baseline.consumablesPerVisitor*attendance*(1+assumptions.otherCostChangePct/100)),
      other:round(baseline.costPerCalendarDay.other*calendarDays*(1+assumptions.otherCostChangePct/100))
    };
    row.operatingCosts=sum(COST_KEYS,k=>row.costBreakdown[k]);row.operatingProfit=round(row.revenue-row.operatingCosts);row.margin=row.revenue?row.operatingProfit/row.revenue*100:0;
    months.push(row);
  }
  const totals=Object.fromEntries([...REVENUE_KEYS,'operatingDays','paidAttendance','complimentaryAttendance','attendance','revenue','ancillaryRevenue','operatingCosts','operatingProfit'].map(k=>[k,sum(months,k)]));
  totals.costBreakdown=Object.fromEntries(COST_KEYS.map(k=>[k,sum(months,m=>m.costBreakdown[k])]));totals.margin=totals.revenue?totals.operatingProfit/totals.revenue*100:0;
  return {months,totals,baseline,assumptions,startDate,missing:false};
}

export function buildBudget(originalForecast,overrides={}) {
  const months=originalForecast.months.map(m=>{const saved=overrides[m.month]||{},revenue=round(number(saved.revenue,m.revenue)),costs=round(number(saved.operatingCosts,m.operatingCosts));if(revenue<0||costs<0)throw new Error('Budget values cannot be negative.');return {month:m.month,revenue,operatingCosts:costs,operatingProfit:round(revenue-costs),status:saved.savedAt?'Saved draft':'Starting target',savedAt:saved.savedAt||null};});
  return {months,totals:Object.fromEntries(['revenue','operatingCosts','operatingProfit'].map(k=>[k,sum(months,k)]))};
}

export function defaultCashAssumptions(daily=[]) {
  const last=actualsFor(daily,30).totals;
  return {openingCash:round(last.operatingCosts*0.6),openingReceivables:round(last.revenue*0.12),openingPayables:round(last.operatingCosts*0.18),minimumCash:round(last.operatingCosts*0.25),sameDayCollectionPct:85,collectionLagDays:14,creditCostPct:70,paymentLagDays:21,includeCapex:true};
}
export function validateCashAssumptions(values={}) {
  const a={openingCash:0,openingReceivables:0,openingPayables:0,minimumCash:0,sameDayCollectionPct:100,collectionLagDays:0,creditCostPct:0,paymentLagDays:0,includeCapex:true,...values};
  for(const key of ['openingCash','openingReceivables','openingPayables','minimumCash']){a[key]=Number(a[key]);if(!Number.isFinite(a[key])||a[key]<(key==='openingCash'?-1e12:0)||a[key]>1e12)throw new Error('Check the opening balances and cash target.');a[key]=round(a[key]);}
  for(const key of ['sameDayCollectionPct','creditCostPct']){a[key]=Number(a[key]);if(!Number.isFinite(a[key])||a[key]<0||a[key]>100)throw new Error('Cash shares must be between 0% and 100%.');}
  for(const key of ['collectionLagDays','paymentLagDays']){a[key]=Number(a[key]);if(!Number.isInteger(a[key])||a[key]<0||a[key]>365)throw new Error('Payment lags must be whole days between 0 and 365.');}
  a.includeCapex=Boolean(a.includeCapex);return a;
}
const portion = (total,count,index) => count>0 ? Math.floor(total/count)+(index<total%count?1:0) : 0;
export function buildCashPlan(forecast,values={},capital=[]) {
  const assumptions=validateCashAssumptions(values);
  if(!forecast.months.length)return {weeks:[],days:[],totals:{},assumptions,missing:true};
  const start=forecast.startDate,end=addDays(start,90),byMonth=new Map(forecast.months.map(m=>[m.month,m])),receipts=new Map(),suppliers=new Map(),investments=new Map();
  const schedule=(map,date,value)=>map.set(date,(map.get(date)||0)+value);
  schedule(receipts,addDays(start,assumptions.collectionLagDays),cents(assumptions.openingReceivables));
  schedule(suppliers,addDays(start,assumptions.paymentLagDays),cents(assumptions.openingPayables));
  const capex=capital.filter(c=>c.enabled!==false&&validDate(c.date)&&Number.isFinite(Number(c.amount))&&Number(c.amount)>=0).map(c=>({...c,amount:round(c.amount),inWindow:c.date>=start&&c.date<=end}));
  if(assumptions.includeCapex)for(const c of capex)if(c.inWindow)schedule(investments,c.date,cents(c.amount));
  let cash=cents(assumptions.openingCash),ar=cents(assumptions.openingReceivables),ap=cents(assumptions.openingPayables),minimum=cash,minimumDate=start;
  const days=[];
  for(let index=0;index<91;index++){
    const date=addDays(start,index),m=byMonth.get(date.slice(0,7));if(!m)throw new Error('The forecast does not cover all 13 weeks.');
    const dayIndex=Number(date.slice(8))-1,openIndex=m.openDates.indexOf(date),earned=openIndex>=0?portion(cents(m.revenue),m.openDates.length,openIndex):0;
    const staff=portion(cents(m.costBreakdown.staff),m.calendarDays,dayIndex),nonStaff=portion(cents(m.operatingCosts)-cents(m.costBreakdown.staff),m.calendarDays,dayIndex);
    const instant=Math.round(earned*assumptions.sameDayCollectionPct/100),credit=earned-instant,payNow=Math.round(nonStaff*(100-assumptions.creditCostPct)/100),payLater=nonStaff-payNow;
    schedule(receipts,date,instant);schedule(receipts,addDays(date,assumptions.collectionLagDays),credit);
    schedule(suppliers,date,payNow);schedule(suppliers,addDays(date,assumptions.paymentLagDays),payLater);
    const collected=receipts.get(date)||0,supplierPaid=suppliers.get(date)||0,capexPaid=investments.get(date)||0,opening=cash;
    ar+=earned-collected;ap+=nonStaff-supplierPaid;cash+=collected-staff-supplierPaid-capexPaid;
    if(cash<minimum){minimum=cash;minimumDate=date;}
    days.push({date,openingCash:moneyFromCents(opening),revenueEarned:moneyFromCents(earned),operatingCosts:moneyFromCents(staff+nonStaff),collections:moneyFromCents(collected),staffPayments:moneyFromCents(staff),supplierPayments:moneyFromCents(supplierPaid),operatingPayments:moneyFromCents(staff+supplierPaid),capex:moneyFromCents(capexPaid),netCash:moneyFromCents(cash-opening),closingCash:moneyFromCents(cash),receivables:moneyFromCents(ar),payables:moneyFromCents(ap)});
  }
  const weeks=[];
  for(let i=0;i<13;i++){const d=days.slice(i*7,i*7+7);weeks.push({week:i+1,start:d[0].date,end:d.at(-1).date,openingCash:d[0].openingCash,...Object.fromEntries(['revenueEarned','operatingCosts','collections','staffPayments','supplierPayments','operatingPayments','capex','netCash'].map(k=>[k,sum(d,k)])),closingCash:d.at(-1).closingCash,minimumCash:Math.min(d[0].openingCash,...d.map(x=>x.closingCash)),receivables:d.at(-1).receivables,payables:d.at(-1).payables});}
  const totals={openingCash:assumptions.openingCash,...Object.fromEntries(['revenueEarned','operatingCosts','collections','staffPayments','supplierPayments','operatingPayments','capex','netCash'].map(k=>[k,sum(days,k)])),closingCash:days.at(-1).closingCash,receivables:days.at(-1).receivables,payables:days.at(-1).payables};
  totals.cashDifference=round(totals.openingCash+totals.collections-totals.operatingPayments-totals.capex-totals.closingCash);
  totals.receivableDifference=round(assumptions.openingReceivables+totals.revenueEarned-totals.collections-totals.receivables);
  totals.payableDifference=round(assumptions.openingPayables+totals.operatingCosts-totals.staffPayments-totals.supplierPayments-totals.payables);
  return {weeks,days,totals,assumptions,capital:capex,start,end,minimum:moneyFromCents(minimum),minimumDate,missing:false};
}

export function financeCSV(rows=[]) {
  if(!rows.length)return '';
  const keys=[...new Set(rows.flatMap(row=>Object.keys(row)))];
  const cell=v=>{let s=String(v??'');if(/^[=+@\t\r]/.test(s)||(/^\s*-/.test(s)&&!Number.isFinite(Number(s))))s="'"+s;return '"'+s.replace(/"/g,'""')+'"';};
  return '\uFEFF'+[keys.map(cell).join(','),...rows.map(row=>keys.map(k=>cell(row[k])).join(','))].join('\r\n');
}
export function readFinancePlan(storage) {
  try{const value=storage?.getItem(FINANCE_STORAGE_KEY);const data=value?JSON.parse(value):{};return data&&typeof data==='object'&&!Array.isArray(data)?data:{};}catch{return {};}
}
export function persistFinancePlan(storage,mutate,description,now=new Date().toISOString()) {
  try{
    if(!storage?.setItem)throw new Error('Browser storage is unavailable.');
    const current=readFinancePlan(storage),next=mutate(clone(current));
    next.version=11;next.updatedAt=now;next.history=[{at:now,description},...(Array.isArray(current.history)?current.history:[])].slice(0,12);
    storage.setItem(FINANCE_STORAGE_KEY,JSON.stringify(next));
    return {ok:true,state:next};
  }catch(error){return {ok:false,error:error.message||'The plan could not be saved.'};}
}

const revenueLabels={admissionsRevenue:'Admissions',foodRevenue:'Food & beverage',retailRevenue:'Retail & photography',cabanaRevenue:'Cabanas',lockerRevenue:'Lockers',eventRevenue:'Event services',otherRevenue:'Other visitor revenue'};
const costLabels={staff:'Staff',utilities:'Utilities',maintenance:'Maintenance',marketing:'Marketing',consumables:'Supplies & consumables',other:'Other operating costs'};
const tabs=[['overview','Overview'],['actuals','Actuals'],['budget','Budgets'],['forecast','12-month forecast'],['cash','13-week cash'],['assumptions','Assumptions']];
const button=(text,action,attrs='',primary=false)=>`<button type="button" class="aqf-btn ${primary?'aqf-primary':''}" data-action="finance-${action}" ${attrs}>${esc(text)}</button>`;
const stat=(label,value,detail='',tone='')=>`<article class="aqf-stat ${tone}"><span>${esc(label)}</span><strong>${esc(value)}</strong>${detail?`<small>${esc(detail)}</small>`:''}</article>`;
const panel=(title,subtitle,content,actions='')=>`<section class="aqf-panel"><header><div><h3>${esc(title)}</h3>${subtitle?`<p>${esc(subtitle)}</p>`:''}</div>${actions}</header>${content}</section>`;
const note=text=>`<p class="aqf-note">${esc(text)}</p>`;
const field=(name,label,value,unit='',min=0,max=1e12,step='any',hint='')=>`<label class="aqf-field"><span>${esc(label)}</span><span class="aqf-input-wrap"><input type="number" name="${esc(name)}" value="${esc(value)}" min="${min}" max="${max}" step="${step}" required inputmode="decimal">${unit?`<small>${esc(unit)}</small>`:''}</span>${hint?`<em>${esc(hint)}</em>`:''}</label>`;
const textField=(name,label,value,type='text',hint='')=>`<label class="aqf-field"><span>${esc(label)}</span><input type="${type}" name="${esc(name)}" value="${esc(value)}" ${type==='date'?'required':''}>${hint?`<em>${esc(hint)}</em>`:''}</label>`;
const form=(id,body,attrs='')=>`<form id="${id}" class="aqf-form" ${attrs}>${body}<p data-error class="aqf-error" role="alert" tabindex="-1"></p></form>`;
const footer=(id,label)=>`${button('Cancel','cancel')}<button type="submit" class="aqf-btn aqf-primary" form="${id}">${esc(label)}</button>`;
const table=(caption,headers,rows)=>`<div class="aqf-table-scroll" tabindex="0" role="region" aria-label="${esc(caption)}"><table class="aqf-table"><caption>${esc(caption)}</caption><thead><tr>${headers.map(h=>`<th scope="col">${esc(h)}</th>`).join('')}</tr></thead><tbody>${rows.join('')}</tbody></table></div>`;
const amountCell=(value,emphasis=false)=>`<td class="${number(value)<0?'aqf-negative':''} ${emphasis?'aqf-emphasis':''}">${esc(M(value))}</td>`;
const statement=(rows,totalLabel,total)=>`<div class="aqf-statement">${rows.map(([label,value])=>`<div><span>${esc(label)}</span><strong>${esc(M(value))}</strong></div>`).join('')}<div class="aqf-total"><span>${esc(totalLabel)}</span><strong>${esc(M(total))}</strong></div></div>`;
function chart(title,rows,series,{id='aqf-chart',threshold=null,cash=false,attendance=false}={}){
  if(!rows.length)return note('No records to chart yet.');
  const values=rows.flatMap(row=>series.map(s=>number(row[s.key])));if(threshold!==null)values.push(threshold);
  const lo=Math.min(0,...values),hi=Math.max(1,...values),span=hi-lo,pad=span*.09,min=lo-pad,max=hi+pad;
  const W=900,H=310,L=80,R=22,T=20,B=48,plotW=W-L-R,plotH=H-T-B;
  const x=i=>L+(rows.length===1?plotW/2:i/(rows.length-1)*plotW),y=v=>T+(max-v)/(max-min)*plotH;
  let svg=`<svg class="aqf-chart" viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="${id}-title ${id}-desc"><title id="${id}-title">${esc(title)}</title><desc id="${id}-desc">${esc(series.map(s=>s.label).join(' and '))}. Exact values are provided in the table below.</desc>`;
  for(let i=0;i<5;i++){const v=min+(max-min)*i/4;svg+=`<line x1="${L}" y1="${y(v)}" x2="${W-R}" y2="${y(v)}" class="aqf-gridline"/><text x="${L-12}" y="${y(v)+5}" text-anchor="end">${esc(attendance?N(v):shortMoney(v))}</text>`;}
  if(threshold!==null)svg+=`<line x1="${L}" y1="${y(threshold)}" x2="${W-R}" y2="${y(threshold)}" class="aqf-threshold"/>`;
  series.forEach((s,seriesIndex)=>{const points=rows.map((r,i)=>`${x(i)},${y(number(r[s.key]))}`).join(' ');if(seriesIndex===0)svg+=`<polygon points="${x(0)},${y(0)} ${points} ${x(rows.length-1)},${y(0)}" fill="${s.color}" opacity=".07"/>`;svg+=`<polyline points="${points}" fill="none" stroke="${s.color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" ${s.dashed?'stroke-dasharray="6 5"':''}/>`;rows.forEach((r,i)=>{svg+=`<circle cx="${x(i)}" cy="${y(number(r[s.key]))}" r="4" fill="${s.color}" stroke="white" stroke-width="2"><title>${esc((r.month?monthName(r.month):r.start?'Week '+r.week:dateName(r.date))+' · '+s.label+': '+(attendance?N(r[s.key]):M(r[s.key])))}</title></circle>`;});});
  rows.forEach((r,i)=>{const every=rows.length>15?Math.ceil(rows.length/8):1;if(i%every&&i!==rows.length-1)return;svg+=`<text x="${x(i)}" y="${H-16}" text-anchor="middle">${esc(r.month?monthName(r.month).slice(0,3):cash?'W'+r.week:new Date(r.date+'T12:00:00Z').toLocaleDateString('en-GB',{day:'numeric',month:'short',timeZone:'UTC'}))}</text>`;});
  svg+='</svg>';
  return `<div class="aqf-legend">${series.map(s=>`<span><i style="background:${s.color}"></i>${esc(s.label)}</span>`).join('')}${threshold!==null?'<span><i class="aqf-legend-target"></i>Cash target</span>':''}</div><div class="aqf-chart-scroll" tabindex="0" role="region" aria-label="${esc(title)}">${svg}</div>`;
}
function defaultCapital(start){return [{id:'capex-pump',name:'Backup pump assembly',date:addDays(start,35),amount:180000,enabled:true},{id:'capex-pos',name:'Admissions POS replacement',date:addDays(start,14),amount:95000,enabled:true},{id:'capex-meter',name:'Utility metering improvement',date:addDays(start,64),amount:65000,enabled:true}];}
function downloadCSV(name,rows){const blob=new Blob([financeCSV(rows)],{type:'text/csv;charset=utf-8'}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);}

export function createFinance(context){
  let active='overview',actualDays=30;
  const assumptionDrafts=new Map();
  let storage,viewStorage;
  try{storage=context.storage??globalThis.localStorage;}catch{storage=null;}
  try{viewStorage=context.sessionStorage??globalThis.sessionStorage;const remembered=viewStorage?.getItem(FINANCE_VIEW_STORAGE_KEY);if(tabs.some(([id])=>id===remembered))active=remembered;}catch{viewStorage=null;}
  function selectView(next){if(!tabs.some(([id])=>id===next))return false;active=next;try{viewStorage?.setItem(FINANCE_VIEW_STORAGE_KEY,next);}catch{}return true;}
  const getData=()=>context.getDailyOperations?.()||[];
  const toast=text=>context.toast?.(text);
  const refresh=()=>context.render?.();
  const save=(mutate,description)=>{const result=persistFinancePlan(storage,mutate,description);if(!result.ok){toast('Not saved. '+result.error);return false;}return true;};
  function model(){
    const daily=getData(),saved=readFinancePlan(storage),scenario=SCENARIOS[saved.scenario]?saved.scenario:'base',baseline=deriveBaseline(daily);
    const safeScenarios={};
    for(const id of Object.keys(SCENARIOS)){try{safeScenarios[id]=validateAssumptions({...SCENARIOS[id],...(saved.scenarios?.[id]||{})},baseline);}catch{safeScenarios[id]=validateAssumptions(SCENARIOS[id],baseline);}}
    saved.scenarios=safeScenarios;
    saved.budgets=Object.fromEntries(Object.entries(saved.budgets||{}).filter(([month,row])=>/^\d{4}-\d{2}$/.test(month)&&row&&['revenue','operatingCosts'].every(k=>Number.isFinite(Number(row[k]))&&Number(row[k])>=0&&Number(row[k])<=1e12)));
    saved.history=(Array.isArray(saved.history)?saved.history:[]).filter(row=>row&&typeof row.description==='string'&&Number.isFinite(Date.parse(row.at)));
    if(Array.isArray(saved.capital))saved.capital=saved.capital.filter(row=>row&&typeof row.id==='string'&&typeof row.name==='string'&&validDate(row.date)&&Number.isFinite(Number(row.amount))&&Number(row.amount)>=0);
    let assumptions;try{assumptions=validateAssumptions({...SCENARIOS[scenario],...(saved.scenarios?.[scenario]||{})},baseline);}catch{assumptions=validateAssumptions(SCENARIOS[scenario],baseline);}
    const forecast=buildForecast(daily,assumptions),original=buildForecast(daily,SCENARIOS.base),budget=buildBudget(original,saved.budgets||{});
    let cashInputs;try{cashInputs=validateCashAssumptions({...defaultCashAssumptions(daily),...(saved.cash||{})});}catch{cashInputs=defaultCashAssumptions(daily);}
    const capital=Array.isArray(saved.capital)?saved.capital:forecast.startDate?defaultCapital(forecast.startDate):[],cash=buildCashPlan(forecast,cashInputs,capital),actual=actualsFor(daily,actualDays);
    return {daily,saved,scenario,baseline,assumptions,forecast,original,budget,cashInputs,capital,cash,actual};
  }
  const scenarios=m=>`<div class="aqf-scenarios" role="group" aria-label="Planning scenario">${Object.entries(SCENARIOS).map(([id,s])=>`<button type="button" data-action="finance-scenario" data-scenario="${id}" class="${m.scenario===id?'is-active':''}" aria-pressed="${m.scenario===id}">${esc(s.label)}</button>`).join('')}</div>`;
  function forecastTable(m){return table('Monthly attendance and financial forecast',['Month','Open days','Paid / complimentary','Revenue','Operating costs','Operating result',''],m.forecast.months.map(r=>`<tr><th scope="row">${esc(monthName(r.month))}</th><td>${r.operatingDays}</td><td>${N(r.paidAttendance)}<small>+ ${N(r.complimentaryAttendance)} complimentary</small></td>${amountCell(r.revenue)}${amountCell(r.operatingCosts)}${amountCell(r.operatingProfit,true)}<td>${button('Details','month',`data-month="${r.month}"`)}</td></tr>`));}
  function renderOverview(m){
    const a=m.actual,f=m.forecast,c=m.cash;
    const kpis=`<div class="aqf-kpis">${stat('Recorded revenue',shortMoney(a.totals.revenue),dateName(a.start)+'–'+dateName(a.end))}${stat('Operating result',shortMoney(a.totals.operatingProfit),percent(a.totals.margin)+' operating margin',a.totals.operatingProfit<0?'is-negative':'')}${stat('Visitors',N(a.totals.attendance),N(a.totals.paidAttendance)+' paid · '+N(a.totals.complimentaryAttendance)+' complimentary')}${stat('Admission yield',M(a.totals.admissionYield),'Recorded admissions ÷ paid visits')}</div>`;
    const forecastChart=panel('The year ahead','Revenue and operating costs, driven by visitors and the operating calendar.',chart('Monthly projected revenue and operating costs',f.months,[{key:'revenue',label:'Revenue',color:'#1e684e'},{key:'operatingCosts',label:'Operating costs',color:'#a37b4f',dashed:true}],{id:'aqf-overview-chart'}),button('Open forecast','nav','data-tab="forecast"'));
    const cashSummary=`<section class="aqf-panel aqf-outlook"><span class="aqf-chip">${esc(SCENARIOS[m.scenario].label)}</span><h3>${esc(shortMoney(f.totals.revenue))}</h3><p>Projected revenue · ${esc(monthName(f.months[0].month))} to ${esc(monthName(f.months.at(-1).month))}</p><dl><div><dt>Operating result</dt><dd class="${f.totals.operatingProfit<0?'aqf-negative':''}">${esc(shortMoney(f.totals.operatingProfit))}</dd></div><div><dt>Lowest cash · 13 weeks</dt><dd class="${c.minimum<m.cashInputs.minimumCash?'aqf-negative':''}">${esc(shortMoney(c.minimum))}</dd></div><div><dt>Cash target</dt><dd>${esc(shortMoney(m.cashInputs.minimumCash))}</dd></div></dl>${button('Review cash plan','nav','data-tab="cash"',true)}</section>`;
    const comparison=Object.entries(SCENARIOS).map(([id,s])=>{const f=buildForecast(m.daily,{...s,...(m.saved.scenarios?.[id]||{})}),cash=buildCashPlan(f,m.cashInputs,m.capital);return `<article class="aqf-scenario-card ${m.scenario===id?'is-active':''}"><span>${esc(s.label)}</span><strong>${esc(shortMoney(f.totals.revenue))}</strong><p>${esc(N(f.totals.attendance))} projected visits</p><dl><div><dt>Operating result</dt><dd>${esc(shortMoney(f.totals.operatingProfit))}</dd></div><div><dt>Lowest cash</dt><dd>${esc(shortMoney(cash.minimum))}</dd></div></dl>${button(m.scenario===id?'Selected':'Use this scenario','scenario',`data-scenario="${id}"`,m.scenario===id)}</article>`;}).join('');
    return `<div class="aqf-subheading"><div><h3>The recorded result</h3><p>Last ${actualDays==='all'?'available':actualDays} calendar days, including fixed costs on closed days.</p></div>${button('View actuals','nav','data-tab="actuals"')}</div>${kpis}<div class="aqf-two">${forecastChart}${cashSummary}</div>${panel('Compare a change in attendance','All three scenarios use the same sample closes. Each has its own editable assumptions.',`<div class="aqf-comparison">${comparison}</div>`)}${note('Your budget targets stay separate when you change a scenario. These figures are illustrative, not a live financial feed.')}`;
  }
  function renderActuals(m){
    const {actual:a}=m,t=a.totals,c=a.checks;
    const controls=`<label class="aqf-range">Period<select data-finance-control="actual-range" aria-label="Actuals reporting period">${[['14','Last 14 days'],['30','Last 30 days'],['all','All sample closes']].map(([v,l])=>`<option value="${v}" ${String(actualDays)===v?'selected':''}>${l}</option>`).join('')}</select></label>`;
    const revenue=statement(REVENUE_KEYS.map(k=>[revenueLabels[k],t[k]]),'Recorded revenue',t.revenue),costRows=COST_KEYS.map(k=>[costLabels[k],t.costBreakdown[k]]);if(Math.abs(t.unallocatedCosts)>.01)costRows.push(['Unallocated cost difference',t.unallocatedCosts]);
    const details=table('Daily sample operating closes',['Date','Paid / complimentary','Revenue','Operating costs','Operating result'],a.rows.map(r=>`<tr><th scope="row">${esc(dateName(r.date))}${r.attendance===0?'<small>No admission attendance</small>':''}</th><td>${N(r.paidAttendance)} / ${N(r.complimentaryAttendance)}</td>${amountCell(r.revenue)}${amountCell(r.operatingCosts)}${amountCell(r.operatingProfit,true)}</tr>`));
    const checks=[['Revenue components',c.revenueMismatchDays===0,'Sum of seven revenue lines matches each recorded daily total.'],['Cost components',c.costMismatchDays===0,'Detailed costs match each recorded operating cost total.'],['Attendance',c.attendanceMismatchDays===0,'Paid plus complimentary visits match every daily attendance total.'],['Unique dates',c.duplicateDays===0,'One operating close per calendar date.']];
    return panel('Sample actuals',dateName(a.start)+' to '+dateName(a.end)+'. Figures come directly from the same daily records used by the management overview.',`<div class="aqf-kpis">${stat('Revenue',shortMoney(t.revenue),'Recorded daily closes')}${stat('Operating costs',shortMoney(t.operatingCosts),'Includes closed-day fixed costs')}${stat('Operating result',shortMoney(t.operatingProfit),percent(t.margin)+' margin',t.operatingProfit<0?'is-negative':'')}${stat('Spend per visitor',M(t.spendPerVisitor),'Total revenue ÷ total visitors')}</div>`,controls)+`<div class="aqf-two aqf-equal">${panel('Revenue','A single source for every revenue line.',revenue)}${panel('Operating costs','No capital expenditure is included in this result.',statement(costRows,'Operating costs',t.operatingCosts))}</div>`+panel('Daily trend','Compare recorded revenue with the cost of operating the park.',chart('Recorded daily revenue and operating costs',a.rows,[{key:'revenue',label:'Revenue',color:'#1e684e'},{key:'operatingCosts',label:'Operating costs',color:'#a37b4f',dashed:true}],{id:'aqf-actual-chart'})+`<details class="aqf-details"><summary>View ${a.rows.length} daily closing records</summary>${details}</details>`)+panel('Reconciliation','Checks on the supplied sample records.',`<div class="aqf-checks">${checks.map(([label,ok,desc])=>`<article><span class="aqf-check ${ok?'':'is-warning'}">${ok?'✓':'!'}</span><div><strong>${esc(label)}</strong><p>${esc(desc)}</p></div><b>${ok?'Matched':'Review needed'}</b></article>`).join('')}</div>`);
  }
  function renderForecast(m){const f=m.forecast;return `<div class="aqf-kpis">${stat('Projected visits',N(f.totals.attendance),N(f.totals.paidAttendance)+' paid · '+N(f.totals.complimentaryAttendance)+' complimentary')}${stat('Projected revenue',shortMoney(f.totals.revenue),'Admissions + visitor spending + events','is-projected')}${stat('Operating result',shortMoney(f.totals.operatingProfit),'Before capital spending, tax and finance costs',f.totals.operatingProfit<0?'is-negative':'')}${stat('Operating margin',percent(f.totals.margin),N(f.totals.operatingDays)+' planned operating days')}</div>`+panel('Visitors drive the plan','Monthly revenue and costs recalculate together when assumptions change.',chart('12-month projected revenue and operating costs',f.months,[{key:'revenue',label:'Revenue',color:'#1e684e'},{key:'operatingCosts',label:'Operating costs',color:'#a37b4f',dashed:true}],{id:'aqf-forecast-chart'}),button('Edit assumptions','nav','data-tab="assumptions"',true))+panel('Month by month','Open a month to see its attendance, revenue and cost components.',forecastTable(m))+note(`Baseline: ${m.baseline.days} sample calendar days (${dateName(m.baseline.start)}–${dateName(m.baseline.end)}), including ${m.baseline.operatingDays} days with visitors. The starting model uses available daily averages and your operating calendar; it does not infer an annual seasonal pattern from this short history.`);}
  function renderBudget(m){
    const b=m.budget,f=m.forecast,variance=round(f.totals.operatingProfit-b.totals.operatingProfit);
    return `<div class="aqf-kpis">${stat('Revenue target',shortMoney(b.totals.revenue),'Independent annual draft target')}${stat('Operating cost budget',shortMoney(b.totals.operatingCosts),'Independent annual draft budget')}${stat('Target operating result',shortMoney(b.totals.operatingProfit),'Revenue target less cost budget')}${stat('Forecast vs target',sign(variance)+shortMoney(variance),SCENARIOS[m.scenario].label,variance<0?'is-negative':'is-projected')}</div>`+panel('Set targets without changing your forecast','Starting targets come from the original base assumptions. Editing a scenario leaves saved targets unchanged.',table('Monthly budget targets and forecast comparison',['Month','Revenue target','Cost budget','Target result','Forecast vs target',''],b.months.map((r,i)=>{const delta=round(f.months[i].operatingProfit-r.operatingProfit);return `<tr><th scope="row">${esc(monthName(r.month))}<small>${esc(r.status)}</small></th>${amountCell(r.revenue)}${amountCell(r.operatingCosts)}${amountCell(r.operatingProfit)}<td class="${delta<0?'aqf-negative':''}">${esc(sign(delta)+M(delta))}</td><td>${button('Edit target','budget-edit',`data-month="${r.month}"`)}</td></tr>`;})))+note('Targets are saved draft planning values. Saving a budget does not approve a purchase, create an invoice or change the sample accounting records.');
  }
  function renderCash(m){
    const c=m.cash,below=c.minimum<m.cashInputs.minimumCash;
    const capexRows=m.capital.map(x=>{const inside=validDate(x.date)&&x.date>=c.start&&x.date<=c.end;return `<tr><th scope="row">${esc(x.name)}<small>${x.enabled===false?'Excluded':inside?'In this cash window':'Outside this cash window'}</small></th><td>${esc(dateName(x.date))}</td>${amountCell(x.amount)}<td>${button('Edit','capital-edit',`data-id="${esc(x.id)}"`)}</td></tr>`;});
    return `<div class="aqf-kpis">${stat('Opening cash',shortMoney(m.cashInputs.openingCash),dateName(c.start)+' · editable assumption')}${stat('Lowest cash',shortMoney(c.minimum),dateName(c.minimumDate),below?'is-negative':'is-projected')}${stat('Closing cash',shortMoney(c.totals.closingCash),dateName(c.end),c.totals.closingCash<0?'is-negative':'')}${stat('Capital payments',shortMoney(c.totals.capex),m.cashInputs.includeCapex?'Included on planned dates':'Capital spending excluded')}</div>`+panel('When money is available',dateName(c.start)+' to '+dateName(c.end)+'. Collections and supplier payment lags affect the timing.',chart('13-week cash balance',c.weeks,[{key:'closingCash',label:'Week-end cash',color:'#1e684e'}],{id:'aqf-cash-chart',threshold:m.cashInputs.minimumCash,cash:true})+`<div class="aqf-cash-status ${below?'is-warning':''}"><strong>${below?'Below your cash target':'Above your cash target'}</strong><span>${below?'The lowest daily balance is '+M(m.cashInputs.minimumCash-c.minimum)+' below the target.':'The lowest daily balance remains '+M(c.minimum-m.cashInputs.minimumCash)+' above the target.'} Adjust timing or the operating assumptions to compare a different plan.</span></div>`,button('Edit cash timing','cash-edit','',true))+panel('13-week timeline','The minimum balance also checks each day inside the week.',table('13-week cash receipts and payments',['Week','Opening','Collections','Operating payments','Capital','Closing'],c.weeks.map(w=>`<tr><th scope="row">Week ${w.week}<small>${esc(dateName(w.start))}–${esc(dateName(w.end))}</small></th>${amountCell(w.openingCash)}${amountCell(w.collections)}${amountCell(w.operatingPayments)}${amountCell(w.capex)}${amountCell(w.closingCash,true)}</tr>`)))+`<div class="aqf-two aqf-equal">${panel('Capital plans','Illustrative capital payments are separate from operating costs.',`<label class="aqf-checkbox"><input type="checkbox" data-finance-control="include-capex" ${m.cashInputs.includeCapex?'checked':''}><span>Include capital payments in cash flow</span></label>${capexRows.length?table('Capital spending plans',['Project','Planned payment','Amount',''],capexRows):note('No capital payments planned. Add a draft payment to explore its effect.')}`,button('Add capital plan','capital-add'))}${panel('Balances at the end','The same timing model keeps unpaid revenue and supplier costs visible.',statement([['Uncollected revenue',c.totals.receivables],['Unpaid supplier costs',c.totals.payables],['Net cash movement',c.totals.netCash]],'Closing cash',c.totals.closingCash)+`<p class="aqf-small">Cash reconciliation: ${M(c.totals.cashDifference)} difference. Receivable and payable reconciliation: ${M(c.totals.receivableDifference)} / ${M(c.totals.payableDifference)}.</p>`)}</div>`+note('Planning simplification: staff costs are paid as incurred. The selected credit share of other costs is paid after the supplier lag. Opening receivables and payables settle after the same respective lags. Capex changes cash only; tax, debt service and depreciation are not modeled.');
  }
  function assumptionForm(m){
    const draft=assumptionDrafts.get(m.scenario),a=draft?{...m.assumptions,...draft,closedWeekday:Number(draft.closedWeekday),monthlyAttendancePct:{...m.assumptions.monthlyAttendancePct,...draft.monthlyAttendancePct}}:m.assumptions,days=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
    const drivers=DRIVER_FIELDS.map(([key,label,min,max,hint])=>field(key,label,a[key],'%',min,max,.1,hint)).join('');
    const monthly=Array.from({length:12},(_,i)=>field('profile-'+(i+1),new Date(Date.UTC(2027,i,1)).toLocaleDateString('en-GB',{month:'long',timeZone:'UTC'}),a.monthlyAttendancePct[i+1],'%',0,300,1)).join('');
    return form('finance-assumptions-form',`<div class="aqf-form-intro"><span class="aqf-chip">${esc(SCENARIOS[m.scenario].label)}</span><h3>What changes in this scenario?</h3><p>Percent changes are relative to the recorded sample baseline. Save to recalculate the forecast and cash plan together.</p></div><div class="aqf-form-grid">${drivers}${field('complimentarySharePct','Complimentary share of visits',a.complimentarySharePct,'%',0,90,.01,'Complimentary visitors add no admission revenue; their modeled spending is included.')}</div><fieldset><legend>Operating calendar</legend><div class="aqf-form-grid"><label class="aqf-field"><span>Weekly closed day</span><select name="closedWeekday"><option value="-1" ${a.closedWeekday===-1?'selected':''}>No weekly closure</option>${days.map((d,i)=>`<option value="${i}" ${a.closedWeekday===i?'selected':''}>${d}</option>`).join('')}</select><em>Planning assumption, not a published opening schedule.</em></label>${textField('closedDates','Additional closed dates',Array.isArray(a.closedDates)?a.closedDates.join(', '):a.closedDates,'text','Separate YYYY-MM-DD dates with commas. Fixed costs continue on closed days.')}</div></fieldset><details class="aqf-details"><summary>Monthly attendance profile</summary><p>100% uses the daily baseline. Enter your own seasonal shape; it is not inferred from the short sample history.</p><div class="aqf-form-grid aqf-profile-grid">${monthly}</div></details><div class="aqf-form-actions"><button type="submit" class="aqf-btn aqf-primary">Save assumptions</button>${button('Reset this scenario','assumptions-reset')}</div>`,`data-scenario="${m.scenario}"`);
  }
  function renderAssumptions(m){
    const baseline=panel('The baseline behind the numbers',`${m.baseline.days} recorded calendar days · ${dateName(m.baseline.start)} to ${dateName(m.baseline.end)}`,`<div class="aqf-baseline"><div><span>Paid visits per open day</span><strong>${N(m.baseline.paidPerOperatingDay)}</strong></div><div><span>Admission yield</span><strong>${M(m.baseline.ticketYield)}</strong></div><div><span>Visitor spending</span><strong>${M(sum(Object.values(m.baseline.ancillaryPerVisitor),x=>x))}</strong></div></div><p class="aqf-small">Admission yield uses recorded admission revenue divided by paid visits. The model does not deduct channel commissions again or add attributed marketing revenue. Event services are a separate source line.</p>`);
    const history=(m.saved.history||[]).slice(0,6);
    return baseline+`<section class="aqf-panel">${assumptionForm(m)}</section>`+(history.length?panel('Recent planning changes','Saved in this browser.',`<ul class="aqf-history">${history.map(h=>`<li><span>${esc(h.description)}</span><time>${esc(new Date(h.at).toLocaleString('en-GB',{timeZone:'Asia/Bangkok',day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'}))} ICT</time></li>`).join('')}</ul>`):'');
  }
  function render(){
    const m=model();
    if(m.forecast.missing)return `<section class="aqf">${panel('Finance','Sample operating records are not available yet.',note('Add the park’s daily operating closes to see actuals, budgets and projections.'))}</section>`;
    const content=({overview:renderOverview,actuals:renderActuals,budget:renderBudget,forecast:renderForecast,cash:renderCash,assumptions:renderAssumptions}[active]||renderOverview)(m);
    return `<section class="aqf" data-finance-view="${active}"><header class="aqf-heading"><div><h2>Financial planning</h2><p>Illustrative operating data · THB</p></div><div class="aqf-actions">${button('How the numbers work','help')}${button('Export CSV','export')}</div></header><nav class="aqf-nav" aria-label="Finance views">${tabs.map(([id,label])=>`<button type="button" data-action="finance-nav" data-tab="${id}" class="${active===id?'is-active':''}" aria-pressed="${active===id}">${esc(label)}</button>`).join('')}</nav>${active==='actuals'?'':`<div class="aqf-controls">${scenarios(m)}<span>${esc(monthName(m.forecast.months[0].month))}–${esc(monthName(m.forecast.months.at(-1).month))}</span></div>`}${content}<p class="aqf-footnote">Fictional operating records · THB · Browser-saved planning assumptions · No live bank or accounting connection</p></section>`;
  }
  function cashForm(m){const a=m.cashInputs;return form('finance-cash-form',`<p>Use explicit opening balances and settlement timing. These are planning inputs, not live bank or invoice balances.</p><div class="aqf-form-grid">${field('openingCash','Opening cash',a.openingCash,'THB',-1e12,1e12,.01)}${field('minimumCash','Minimum cash target',a.minimumCash,'THB',0,1e12,.01)}${field('openingReceivables','Opening receivables',a.openingReceivables,'THB',0,1e12,.01)}${field('openingPayables','Opening supplier payables',a.openingPayables,'THB',0,1e12,.01)}${field('sameDayCollectionPct','Revenue collected on the same day',a.sameDayCollectionPct,'%',0,100,1)}${field('collectionLagDays','Remaining revenue collected after',a.collectionLagDays,'days',0,365,1)}${field('creditCostPct','Non-staff costs paid on credit',a.creditCostPct,'%',0,100,1)}${field('paymentLagDays','Credit suppliers paid after',a.paymentLagDays,'days',0,365,1)}</div><label class="aqf-checkbox"><input type="checkbox" name="includeCapex" ${a.includeCapex?'checked':''}><span>Include capital plans on their payment dates</span></label><p class="aqf-small">Default balances are illustrative: opening cash is 60% of the last 30-day operating cost, receivables 12% of revenue, payables 18% of cost and the cash target 25% of cost. Staff costs are paid as incurred in this simplified model.</p>`);}
  function capitalForm(m,item){return form('finance-capital-form',`<p>A capital plan affects cash on its chosen payment date. It does not change operating costs or create a purchase order.</p><div class="aqf-form-grid">${textField('name','Project name',item?.name||'')}${textField('date','Planned payment date',item?.date||addDays(m.forecast.startDate,14),'date')}${field('amount','Planned payment',item?.amount??0,'THB',0,1e12,.01)}<label class="aqf-checkbox"><input type="checkbox" name="enabled" ${item?.enabled===false?'':'checked'}><span>Include this project in the plan</span></label></div>${item?`<div class="aqf-form-actions">${button('Remove draft plan','capital-delete',`data-id="${esc(item.id)}"`)}</div>`:''}`,`data-id="${esc(item?.id||'')}"`);}
  function exportRows(m){
    const meta={currency:'THB',scenario:m.scenario,dataType:'illustrative_projection',sourceStart:m.baseline.start,sourceEnd:m.baseline.end};
    if(active==='actuals')return m.actual.rows.map(r=>({date:r.date,paidAttendance:r.paidAttendance,complimentaryAttendance:r.complimentaryAttendance,attendance:r.attendance,...Object.fromEntries(REVENUE_KEYS.map(k=>[k,r[k]])),revenue:r.revenue,...Object.fromEntries(COST_KEYS.map(k=>[k+'Cost',r.costBreakdown[k]])),operatingCosts:r.operatingCosts,operatingProfit:r.operatingProfit,reportedRevenue:r.reportedRevenue,unallocatedCosts:r.unallocatedCosts,currency:'THB',dataType:'recorded_sample_operating_close'}));
    if(active==='cash')return m.cash.weeks.map(w=>({...w,...meta,dataType:'illustrative_cash_plan',openingCashAssumption:m.cashInputs.openingCash,openingReceivablesAssumption:m.cashInputs.openingReceivables,openingPayablesAssumption:m.cashInputs.openingPayables,sameDayCollectionPct:m.cashInputs.sameDayCollectionPct,collectionLagDays:m.cashInputs.collectionLagDays,creditCostPct:m.cashInputs.creditCostPct,paymentLagDays:m.cashInputs.paymentLagDays,capitalIncluded:m.cashInputs.includeCapex}));
    if(active==='budget')return m.budget.months.map((r,i)=>({...r,forecastRevenue:m.forecast.months[i].revenue,forecastOperatingCosts:m.forecast.months[i].operatingCosts,forecastOperatingProfit:m.forecast.months[i].operatingProfit,resultVariance:round(m.forecast.months[i].operatingProfit-r.operatingProfit),...meta,dataType:'independent_draft_budget'}));
    if(active==='assumptions')return [...DRIVER_FIELDS.map(([key,label])=>({assumption:label,key,value:m.assumptions[key],unit:'percent_change',...meta,dataType:'planning_assumption'})),{assumption:'Complimentary share',value:m.assumptions.complimentarySharePct,unit:'percent_of_visitors',...meta},{assumption:'Weekly closed day',value:m.assumptions.closedWeekday,unit:'0=Sunday; -1=no weekly closure',...meta},{assumption:'Additional closures',value:m.assumptions.closedDates.join(';'),unit:'dates',...meta},...Object.entries(m.assumptions.monthlyAttendancePct).map(([month,value])=>({assumption:'Attendance profile '+month,value,unit:'percent_of_baseline',...meta}))];
    return m.forecast.months.map(r=>({month:r.month,calendarDays:r.calendarDays,operatingDays:r.operatingDays,paidAttendance:r.paidAttendance,complimentaryAttendance:r.complimentaryAttendance,attendance:r.attendance,ticketYield:r.ticketYield,...Object.fromEntries(REVENUE_KEYS.map(k=>[k,r[k]])),revenue:r.revenue,...Object.fromEntries(COST_KEYS.map(k=>[k+'Cost',r.costBreakdown[k]])),operatingCosts:r.operatingCosts,operatingProfit:r.operatingProfit,operatingMarginPct:round(r.margin),...meta,...Object.fromEntries(DRIVER_FIELDS.map(([key])=>[key,m.assumptions[key]]))}));
  }
  async function handleAction(node,event){
    const action=node?.dataset?.action;if(!action?.startsWith('finance-'))return false;
    if(action==='finance-nav'){if(selectView(node.dataset.tab))refresh();return true;}
    if(action==='finance-cancel'){context.closeModal?.();return true;}
    const m=model();
    if(action==='finance-scenario'){const id=node.dataset.scenario;if(SCENARIOS[id]&&save(p=>({...p,scenario:id}),'Selected '+SCENARIOS[id].label)){refresh();toast(SCENARIOS[id].label+' selected. Budget targets are unchanged.');}return true;}
    if(action==='finance-budget-edit'){
      const r=m.budget.months.find(x=>x.month===node.dataset.month);if(!r)return true;
      context.openModal?.('Monthly budget · '+monthName(r.month),form('finance-budget-form',`<p>Save a revenue target and operating cost budget for this month.</p><div class="aqf-form-grid">${field('revenue','Revenue target',r.revenue,'THB',0,1e12,.01)}${field('operatingCosts','Operating cost budget',r.operatingCosts,'THB',0,1e12,.01)}</div>`,`data-month="${r.month}"`),footer('finance-budget-form','Save budget'));return true;
    }
    if(action==='finance-cash-edit'){context.openModal?.('Cash timing and opening balances',cashForm(m),footer('finance-cash-form','Save cash plan'),true);return true;}
    if(action==='finance-capital-add'||action==='finance-capital-edit'){const item=action.endsWith('edit')?m.capital.find(x=>x.id===node.dataset.id):null;if(action.endsWith('edit')&&!item)return true;context.openModal?.(item?'Edit capital plan':'Add capital plan',capitalForm(m,item),footer('finance-capital-form','Save capital plan'));return true;}
    if(action==='finance-capital-delete'){if(save(p=>({...p,capital:(p.capital??m.capital).filter(x=>x.id!==node.dataset.id)}),'Removed a capital draft')){context.closeModal?.();refresh();toast('Capital draft removed.');}return true;}
    if(action==='finance-assumptions-reset'){if(save(p=>{const scenarios={...p.scenarios};delete scenarios[m.scenario];return {...p,scenarios};},'Reset '+SCENARIOS[m.scenario].label+' assumptions')){assumptionDrafts.delete(m.scenario);refresh();toast('This scenario is back to its starting assumptions.');}return true;}
    if(action==='finance-month'){
      const r=m.forecast.months.find(x=>x.month===node.dataset.month);if(!r)return true;
      const body=`<div class="aqf"><div class="aqf-kpis aqf-compact">${stat('Operating days',N(r.operatingDays),N(r.calendarDays-r.operatingDays)+' closed days')}${stat('Paid visits',N(r.paidAttendance),N(r.complimentaryAttendance)+' complimentary')}${stat('Admission yield',M(r.ticketYield),'Per paid visit')}${stat('Operating result',shortMoney(r.operatingProfit),percent(r.margin)+' margin')}</div><div class="aqf-two aqf-equal">${panel('Revenue','',statement(REVENUE_KEYS.map(k=>[revenueLabels[k],r[k]]),'Total revenue',r.revenue))}${panel('Costs','',statement(COST_KEYS.map(k=>[costLabels[k],r.costBreakdown[k]]),'Operating costs',r.operatingCosts))}</div></div>`;
      context.openModal?.('Forecast · '+monthName(r.month),body,button('Close','cancel'),true);return true;
    }
    if(action==='finance-help'){
      context.openModal?.('Finance: what each number means',`<div class="aqf-help"><h3>Actuals describe the recorded sample</h3><p>Actuals uses the same daily operating closes as the management overview. Paid and complimentary visitors are counted separately. Revenue is the sum of admissions, F&B, retail, cabanas, lockers, event services and other visitor revenue.</p><h3>The forecast is driven by attendance</h3><p>Paid visits per operating day, admission yield, visitor spending and event revenue create the revenue plan. Staff and fixed costs continue on closed days. Utilities combine a 65% fixed component with a 35% attendance-linked component; supplies follow visitor volume. Every percentage change is relative to the sample baseline.</p><h3>Budget targets stay independent</h3><p>Starting targets use the original base plan. Saving a monthly target does not change a scenario, create a purchase or post accounting data.</p><h3>Cash depends on when payment happens</h3><p>Choose the share collected immediately, collection and supplier delays, and explicit opening balances. Staff costs are paid as incurred in this simplified model. Capital plans affect cash on their payment date, without becoming operating expenses.</p><h3>Use the detail when needed</h3><p>Open a forecast month to trace its components. Export the current view as CSV. Changes are saved in this browser; this demonstration has no live bank or accounting connection. Tax, depreciation, interest and debt service are outside this operating model.</p></div>`,button('Close','cancel'),true);return true;
    }
    if(action==='finance-export'){const view=active==='overview'?'forecast':active;downloadCSV('ORBIT_Aquaverse_'+view+'_'+m.scenario+'.csv',exportRows(m));toast('The '+view+' CSV includes the current sample figures and assumptions.');return true;}
    return false;
  }
  function errorOn(form,message){const output=form.querySelector('[data-error]');if(output){output.textContent=message;output.focus?.();}else toast(message);}
  async function handleSubmit(element,event){
    const id=element?.id;if(!['finance-assumptions-form','finance-budget-form','finance-cash-form','finance-capital-form'].includes(id))return false;
    event?.preventDefault?.();
    if(element.reportValidity&&!element.reportValidity())return true;
    const data=new FormData(element),m=model();
    try{
      let ok=false;
      if(id==='finance-assumptions-form'){
        const values=Object.fromEntries(DRIVER_FIELDS.map(([key])=>[key,Number(data.get(key))]));values.complimentarySharePct=Number(data.get('complimentarySharePct'));values.closedWeekday=Number(data.get('closedWeekday'));values.closedDates=String(data.get('closedDates')||'');values.monthlyAttendancePct=Object.fromEntries(Array.from({length:12},(_,i)=>[i+1,Number(data.get('profile-'+(i+1)))]));
        const validated=validateAssumptions(values,m.baseline),scenario=element.dataset.scenario;if(!SCENARIOS[scenario])throw new Error('Choose a valid scenario.');
        ok=save(p=>({...p,scenarios:{...p.scenarios,[scenario]:validated}}),'Updated '+SCENARIOS[scenario].label+' assumptions');
        if(ok){assumptionDrafts.delete(scenario);selectView('forecast');refresh();toast('Assumptions saved. Forecast and cash flow recalculated.');}
      }
      if(id==='finance-budget-form'){
        const revenue=Number(data.get('revenue')),operatingCosts=Number(data.get('operatingCosts')),month=element.dataset.month;
        if(![revenue,operatingCosts].every(n=>Number.isFinite(n)&&n>=0&&n<=1e12)||!m.forecast.months.some(r=>r.month===month))throw new Error('Check the budget values and month.');
        ok=save(p=>({...p,budgets:{...p.budgets,[month]:{revenue:round(revenue),operatingCosts:round(operatingCosts),savedAt:new Date().toISOString()}}}),'Saved budget: '+month);
        if(ok){context.closeModal?.();refresh();toast('Monthly budget target saved.');}
      }
      if(id==='finance-cash-form'){
        const values=Object.fromEntries(['openingCash','minimumCash','openingReceivables','openingPayables','sameDayCollectionPct','collectionLagDays','creditCostPct','paymentLagDays'].map(k=>[k,Number(data.get(k))]));values.includeCapex=data.has('includeCapex');
        const cash=validateCashAssumptions(values);ok=save(p=>({...p,cash}),'Updated cash timing and balances');if(ok){context.closeModal?.();refresh();toast('Cash plan saved and recalculated.');}
      }
      if(id==='finance-capital-form'){
        const name=String(data.get('name')||'').trim(),date=String(data.get('date')||''),amount=Number(data.get('amount')),existingId=element.dataset.id;
        if(!name||name.length>120||!validDate(date)||!Number.isFinite(amount)||amount<0||amount>1e12)throw new Error('Enter a project name, a valid payment date and a non-negative amount.');
        const row={id:existingId||'capex-'+Date.now().toString(36),name,date,amount:round(amount),enabled:data.has('enabled')};
        ok=save(p=>{const capital=[...(p.capital??m.capital)],index=capital.findIndex(x=>x.id===row.id);if(index>=0)capital[index]=row;else capital.push(row);return {...p,capital};},'Saved capital plan: '+name);
        if(ok){context.closeModal?.();refresh();toast('Capital plan saved. Cash flow recalculated.');}
      }
      if(!ok)errorOn(element,'The change could not be saved in this browser. Your previous plan is unchanged.');
    }catch(error){errorOn(element,error.message||'Check these planning values.');}
    return true;
  }
  async function handleChange(target,event){
    const control=target?.dataset?.financeControl;if(!control)return false;
    if(control==='actual-range'){if(['14','30','all'].includes(target.value)){actualDays=target.value==='all'?'all':Number(target.value);refresh();}return true;}
    if(control==='include-capex'){const m=model(),enabled=Boolean(target.checked);if(save(p=>({...p,cash:{...m.cashInputs,...p.cash,includeCapex:enabled}}),(enabled?'Included':'Excluded')+' capital payments')){refresh();toast('Cash plan updated. Operating profit is unchanged.');}else target.checked=m.cashInputs.includeCapex;return true;}
    return false;
  }
  // Preserve an unsaved inline editor when the surrounding shared-work shell refreshes.
  if(typeof document!=='undefined')document.addEventListener('input',event=>{
    const form=event.target?.closest?.('#finance-assumptions-form');if(!form)return;
    const data=new FormData(form),draft=Object.fromEntries(DRIVER_FIELDS.map(([key])=>[key,data.get(key)]));
    draft.complimentarySharePct=data.get('complimentarySharePct');draft.closedWeekday=data.get('closedWeekday');draft.closedDates=String(data.get('closedDates')||'');
    draft.monthlyAttendancePct=Object.fromEntries(Array.from({length:12},(_,i)=>[i+1,data.get('profile-'+(i+1))]));
    assumptionDrafts.set(form.dataset.scenario,draft);
  });
  if(typeof window!=='undefined')window.addEventListener('storage',event=>{
    if(event.key===FINANCE_STORAGE_KEY&&document.querySelector('[data-finance-view]')&&!document.querySelector('.overlay,form[id^="finance-"]'))refresh();
  });
  return {render,handleAction,handleSubmit,handleChange};
}

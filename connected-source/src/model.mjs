export const uid = (prefix='r') => prefix+'_'+crypto.randomUUID();
export const iso = () => new Date().toISOString();
const insist = (ok,message,status=400) => { if(!ok) throw Object.assign(new Error(message),{status}); };
const text = (s,max=2000) => String(s??'').trim().slice(0,max);
const required = (s,name,max) => { const v=text(s,max); insist(v,`${name} is required`); return v; };
export const dayBKK = (d=new Date()) => new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Bangkok',year:'numeric',month:'2-digit',day:'2-digit'}).format(d);
export function shiftFor(state,employeeId,at=iso()) {
  const shifts=state.shifts.filter(s=>s.employeeId===employeeId);
  return shifts.find(s=>s.start<=at&&s.end>=at)||shifts.find(s=>s.workDate===dayBKK(new Date(at)))||shifts.sort((a,b)=>b.start.localeCompare(a.start))[0];
}
export function seed(owner) {
  const date=dayBKK(), yesterday=dayBKK(new Date(Date.now()-86400000));
  const people=[
    ['mgr','Narin','นรินทร์','Park manager','ผู้จัดการสวน','Management','manager','NR','#183c40'],
    ['mali','Mali','มะลิ','Content creator','ครีเอเตอร์','Marketing','employee','ML','#db6940'],
    ['chai','Chai','ชัย','Maintenance technician','ช่างซ่อมบำรุง','Engineering','employee','CH','#3b7770'],
    ['ploy','Ploy','พลอย','Pool supervisor','หัวหน้าสระ','Operations','supervisor','PL','#5d68a4'],
    ['som','Som','ส้ม','Guest service','บริการลูกค้า','Guest Service','employee','SM','#a15773'],
    ['night','Krit','กฤต','Night technician','ช่างกะกลางคืน','Engineering','employee','KR','#536370']
  ].map(([id,name,nameTh,role,roleTh,department,level,initials,color])=>({id,name,nameTh,role,roleTh,department,level,initials,color,managerId:'mgr',active:true,qualifications:['ploy','mgr'].includes(id)?['pool-safety']:[]}));
  const shifts=people.filter(p=>p.id!=='mgr').map(p=>({id:'shift-'+p.id+'-'+date,employeeId:p.id,workDate:date,start:date+(p.id==='night'?'T22:00:00+07:00':'T09:00:00+07:00'),end:p.id==='night'?new Date(Date.parse(date+'T22:00:00+07:00')+8*3600000).toISOString():date+'T18:00:00+07:00',location:p.department==='Engineering'?'Pump plant':p.department==='Operations'?'Mega Wave Pool':p.department==='Marketing'?'Marketing office':'Main entrance',supervisorId:'mgr'})).map(s=>({...s,start:new Date(s.start).toISOString(),end:new Date(s.end).toISOString()}));
  const goals=[{id:'goal-marketing',title:'Make our next park visit easier to imagine',titleTh:'ทำให้ผู้ชมเห็นภาพการมาเที่ยวสวน',week:date,department:'Marketing',ownerId:'mali',createdBy:'mgr',revision:1}];
  const base={status:'todo',revision:1,createdBy:'mgr',createdAt:iso(),history:[],priority:'normal',checklist:[],resource:'',learning:'',apply:'',safety:false,reviewerId:'mgr',attachments:[]};
  const task=(id,employeeId,title,titleTh,done,opts={})=>({...base,id,employeeId,title,titleTh,done,...opts,shiftId:shifts.find(s=>s.employeeId===employeeId).id,due:date+'T16:00:00+07:00',...opts});
  return {version:1,owner,memberships:{},demo:true,createdAt:iso(),people,shifts,goals,tasks:[
    task('promo-openings','mali','Create two promotional video openings','สร้างวิดีโอเปิดตัวโปรโมชั่น 2 แบบ','Upload two edits and explain how their opening techniques differ.',{goalId:'goal-marketing',priority:'high',learning:'Make the first three seconds clearer',learningTh:'ทำให้สามวินาทีแรกชัดเจนขึ้น',apply:'Use two different opening techniques.',resource:'/guide/video-openings',checklist:['Write two opening ideas','Edit each opening to three seconds','Upload both edits and explain the difference']}),
    task('content-plan','mali','Prepare tomorrow’s content plan','เตรียมแผนคอนเทนต์สำหรับพรุ่งนี้','Three proposed posts with channel, time and caption.',{goalId:'goal-marketing',due:date+'T17:00:00+07:00'}),
    task('comment-review','mali','Review guest questions from yesterday','ตรวจคำถามจากลูกค้าเมื่อวาน','List the three most common questions; flag anything unanswered.',{status:'accepted'}),
    task('pump-check','chai','Inspect pump PUMP-014','ตรวจปั๊ม PUMP-014','Record readings and findings for supervisor review. Leave the asset on hold.',{priority:'urgent',due:date+'T11:00:00+07:00',assetId:'PUMP-014',safety:true,checklist:['Inspect for visible leaks','Record pressure and unusual noise','Attach findings; escalate any hazard'],kind:'maintenance'}),
    task('pool-inspection','ploy','Complete opening pool inspection','ตรวจสระก่อนเปิดให้บริการ','Submit the signed checklist and readings for qualified review.',{priority:'urgent',safety:true,kind:'inspection',requiredQualification:'pool-safety',checklist:['Read the approved pool SOP','Record water readings','Confirm barriers and rescue equipment'],due:date+'T09:15:00+07:00'}),
    task('guest-followup','som','Follow up on locker assistance','ติดตามการช่วยเหลือเรื่องล็อกเกอร์','Record the guest’s response and any remaining support needed.'),
    task('night-handover','night','Record the overnight plant handover','บันทึกส่งมอบงานโรงปั๊มกะกลางคืน','Record plant readings and unresolved work before 06:00.',{due:new Date(Date.parse(date+'T22:00:00+07:00')+8*3600000).toISOString()})
  ],submissions:[],reviews:[],help:[],reflections:[{id:'reflection-yesterday',employeeId:'mali',shiftId:'shift-mali-'+yesterday,workDate:yesterday,achievements:'Prepared three park visit captions and submitted the edits.',learning:'A clear opening helps people understand the offer sooner.',application:'Use one visible message in the first shot.',support:'Need approved ticket terms before publishing.',status:'submitted',createdAt:yesterday+'T10:45:00Z',taskSnapshot:[]}],drafts:[],notifications:[],incidents:[],audit:[],commands:[],templates:[{id:'promo',title:'Create two promotional video openings',done:'Upload both edits and explain the difference.',learning:'Make the first three seconds clearer',checklist:['Write two ideas','Create two edits','Explain the difference'],department:'Marketing'},{id:'pump',title:'Inspect pump PUMP-014',done:'Record findings and readings; keep equipment on hold.',checklist:['Check leaks','Record readings','Attach evidence'],department:'Engineering',safety:true,assetId:'PUMP-014'}],assets:[{id:'PUMP-014',name:'Wave pool circulation pump',location:'Pump plant',status:'On hold',nextService:date,revision:1},{id:'POOL-01',name:'Mega Wave Pool',location:'Wave pool',status:'Awaiting qualified release',nextService:date,revision:1}],training:[{id:'pool-safety',title:'Pool safety certification',employeeId:'ploy',status:'Verified in sample only',expires:'2027-06-30'}],stock:[{id:'ST-001',name:'Pool test strips',onHand:8,reorder:10,unit:'boxes'},{id:'ST-002',name:'Pump seal kit',onHand:3,reorder:2,unit:'kits'}],reportDefinitions:['Social media','Meta Ads','Automated campaigns','SEO','Website sales & analytics','Customer sentiment','Customer inquiries','Visitor survey','Competitor intelligence','External ticket sellers','Shopee','Lazada','Admissions & ticketing','F&B & retail POS','Finance & accounting','Sales & CRM','Email marketing','HR & attendance','Guest service','Ride operations','Security incidents','Inventory & stock','Maintenance','Utilities'],meterPoints:[{id:'E-01',name:'Main feeder',unit:'kWh'},{id:'E-02',name:'Wave pool',unit:'kWh'},{id:'E-03',name:'Pump plant',unit:'kWh'},{id:'E-04',name:'F&B',unit:'kWh'},{id:'W-01',name:'Main supply',unit:'m³'},{id:'W-02',name:'High-use branch',unit:'m³'}],imports:[],business:[],files:[]};
}
export function resolveActor(state,principal,requested) {
  insist(principal,'Sign in to continue',401);
  if(principal===state.owner) return state.people.find(p=>p.id===requested)||state.people.find(p=>p.id==='mgr');
  const id=state.memberships[principal]; insist(id,'Your account has not been assigned to an employee',403);
  const p=state.people.find(p=>p.id===id&&p.active); insist(p,'Account unavailable',403);return p;
}
export const manages=(actor,person)=>actor.level==='manager'||(actor.level==='supervisor'&&actor.department===person.department);
export function visible(state,actor,principal) {
  const person=id=>state.people.find(p=>p.id===id);
  const can=id=>id===actor.id||manages(actor,person(id)||{});
  const tasks=state.tasks.filter(t=>can(t.employeeId)); const ids=new Set(tasks.map(t=>t.id));
  const clean={version:state.version,demo:state.demo,actor,canDemo:principal===state.owner,demoPeople:principal===state.owner?state.people:undefined,people:state.people.filter(p=>can(p.id)||p.id===actor.managerId).map(p=>({...p})),shifts:state.shifts.filter(s=>can(s.employeeId)),goals:state.goals.filter(g=>can(g.ownerId)),tasks,submissions:state.submissions.filter(s=>ids.has(s.taskId)),reviews:state.reviews.filter(s=>ids.has(s.taskId)),help:state.help.filter(s=>ids.has(s.taskId)),reflections:state.reflections.filter(s=>can(s.employeeId)),drafts:state.drafts.filter(d=>d.employeeId===actor.id),notifications:state.notifications.filter(n=>n.recipientId===actor.id),templates:state.templates.filter(t=>actor.level==='manager'||t.department===actor.department),assets:state.assets,training:state.training.filter(t=>can(t.employeeId)),stock:state.stock,reportDefinitions:state.reportDefinitions,meterPoints:state.meterPoints,imports:actor.level==='manager'?state.imports:[],business:state.business.filter(b=>b.ownerId===actor.id||actor.level==='manager'),incidents:state.incidents.filter(i=>i.reporterId===actor.id||actor.level==='manager'),files:state.files.filter(f=>f.employeeId===actor.id||can(f.employeeId)),audit:actor.level==='manager'?state.audit:[]};
  return clean;
}
export function execute(original,actor,command) {
  const s=structuredClone(original), p=command.payload||{}, action=command.action;
  insist(command.id,'Command ID required');
  if(s.commands.includes(command.id)) return {state:original,result:{duplicate:true}};
  const now=iso(), person=id=>s.people.find(x=>x.id===id&&x.active);
  const can=id=>id===actor.id||manages(actor,person(id)||{});
  const manager=id=>insist(person(id)&&manages(actor,person(id)),'This action requires the employee’s manager',403);
  const getTask=()=>{ const t=s.tasks.find(t=>t.id===p.id);insist(t&&can(t.employeeId),'Task unavailable',403); if(p.revision!==undefined)insist(t.revision===p.revision,'This task changed. Refresh and try again.',409);return t; };
  const touch=(t,kind)=>{ t.revision++;t.history.push({at:now,actorId:actor.id,action:kind}); };
  const notify=(recipientId,title,taskId)=>s.notifications.push({id:uid('n'),recipientId,title,taskId,at:now,read:false});
  const attachments=arr=>(Array.isArray(arr)?arr:[]).slice(0,8).map(id=>{const f=s.files.find(f=>f.id===id);insist(f&&can(f.employeeId),'Attachment unavailable',403);return id;});
  let result={};
  if(action==='goal.create'){
    manager(p.employeeId);const row={id:uid('goal'),ownerId:p.employeeId,title:required(p.title,'Weekly goal',200),week:required(p.week,'Week'),department:person(p.employeeId).department,createdBy:actor.id,revision:1};s.goals.push(row);result=row;
  }else if(action==='task.assign'){
    const targets=p.team?s.people.filter(e=>e.department===p.team&&e.level!=='manager').map(e=>e.id):[p.employeeId];insist(targets.length,'Choose an employee or team');
    const rows=[];
    for(const employeeId of targets){
      manager(employeeId);const sh=s.shifts.find(x=>x.id===p.shiftId&&x.employeeId===employeeId)||shiftFor(s,employeeId);insist(sh,'Assign a shift first');
      const due=p.due?new Date(p.due):new Date(sh.end);insist(Number.isFinite(+due),'Use a valid deadline');
      const template=s.templates.find(t=>t.id===p.templateId);
      const title=required(p.title||template?.title,'Task',200), source=p.sourceKey||p.templateId||null;
      const key=source?`${source}:${employeeId}:${sh.id}:${due.toISOString()}`:null;
      const existing=s.tasks.find(t=>(key&&t.dedupeKey===key)||(p.related&&t.related?.module===p.related.module&&t.related?.id===p.related.id&&t.employeeId===employeeId));if(existing){rows.push(existing);continue;}
      const reviewerId=p.reviewerId||person(employeeId).managerId;manager(employeeId);insist(person(reviewerId)&&manages(person(reviewerId),person(employeeId)),'Choose an authorised reviewer');
      if(p.goalId)insist(s.goals.some(g=>g.id===p.goalId&&g.ownerId===employeeId),'Weekly goal belongs to another employee');
      const row={id:p.related?'work-'+p.related.module+'-'+p.related.id+'-'+employeeId:uid('task'),employeeId,shiftId:sh.id,title,done:required(p.done||template?.done,'Done means',1000),dailyGoal:text(p.dailyGoal,300),learning:text(p.learning??template?.learning,300),apply:text(p.apply,500),resource:text(p.resource,1000),checklist:(p.checklist||template?.checklist||[]).map(v=>text(v,300)).slice(0,20),priority:['normal','high','urgent'].includes(p.priority)?p.priority:'normal',reviewerId,due:due.toISOString(),status:'todo',revision:1,history:[{at:now,actorId:actor.id,action:'assigned'}],createdAt:now,createdBy:actor.id,goalId:p.goalId||null,dedupeKey:key,templateId:p.templateId||null,related:p.related||null,assetId:text(p.assetId,100),safety:!!(p.safety||template?.safety),requiredQualification:text(p.requiredQualification,100),repeat:['daily','weekly'].includes(p.repeat)?p.repeat:'',location:text(p.location,200),attachments:attachments(p.attachments),checked:[]};
      if(row.assetId)insist(s.assets.some(a=>a.id===row.assetId),'Asset unavailable');
      s.tasks.push(row);rows.push(row);notify(employeeId,'New task: '+title,row.id);
    }result={tasks:rows};
  }else if(action==='task.start'){
    const t=getTask();insist(t.employeeId===actor.id,'Only the assigned employee can start this task',403);insist(['todo','returned'].includes(t.status),'This task cannot be started');t.status='in_progress';touch(t,'started');result=t;
  }else if(action==='task.check'){
    const t=getTask();insist(t.employeeId===actor.id,'Only the assigned employee can edit the checklist',403);insist(!['accepted','submitted'].includes(t.status),'Checklist is locked during review');t.checked=(p.checked||[]).filter(n=>Number.isInteger(n)&&n>=0&&n<t.checklist.length);touch(t,'checklist updated');result=t;
  }else if(action==='task.submit'){
    const t=getTask();insist(t.employeeId===actor.id,'Only the assigned employee can submit work',403);insist(['todo','in_progress','returned'].includes(t.status),'Work already submitted or accepted');
    insist(!t.safety||t.checklist.every((_,i)=>(t.checked||[]).includes(i)),'Complete every required inspection item before submitting');
    const row={id:uid('submission'),taskId:t.id,employeeId:actor.id,note:required(p.note,'Work completed',4000),links:(p.links||[]).map(v=>text(v,1000)).filter(Boolean),attachments:attachments(p.attachments),createdAt:now};
    insist(row.links.every(v=>/^https?:\/\//i.test(v)),'Use full HTTPS or HTTP links');s.submissions.push(row);t.status='submitted';t.latestSubmissionId=row.id;touch(t,'submitted');notify(t.reviewerId,'Work ready for review: '+t.title,t.id);result=row;
  }else if(action==='task.review'){
    const t=getTask();manager(t.employeeId);insist(actor.id===t.reviewerId||actor.level==='manager','Only the designated reviewer can review',403);insist(t.status==='submitted','Only submitted work can be reviewed');insist(['accept','return'].includes(p.decision),'Choose accept or return');
    const note=p.decision==='return'?required(p.note,'Explain what needs changing',2000):text(p.note,2000);
    if(t.safety)insist(actor.id!==t.employeeId,'Safety work requires a separate qualified reviewer',403);
    if(t.requiredQualification)insist(actor.qualifications.includes(t.requiredQualification),'A currently qualified reviewer must sign off this inspection',403);
    const row={id:uid('review'),taskId:t.id,submissionId:t.latestSubmissionId,reviewerId:actor.id,decision:p.decision,note,at:now};s.reviews.push(row);t.status=p.decision==='accept'?'accepted':'returned';touch(t,p.decision);notify(t.employeeId,p.decision==='accept'?'Work accepted: '+t.title:'Changes needed: '+t.title,t.id);result=row;
  }else if(action==='help.create'){
    const t=getTask();insist(t.employeeId===actor.id,'Only the assigned employee can ask for help',403);const row={id:uid('help'),taskId:t.id,employeeId:actor.id,message:required(p.message,'Help needed',2000),status:'open',createdAt:now,replies:[]};s.help.push(row);notify(t.reviewerId,'Help requested: '+t.title,t.id);result=row;
  }else if(action==='help.reply'){
    const row=s.help.find(h=>h.id===p.id);insist(row,'Help request unavailable');const t=s.tasks.find(t=>t.id===row.taskId);manager(t.employeeId);row.replies.push({by:actor.id,message:required(p.message,'Reply'),at:now});if(p.resolve)row.status='resolved';notify(row.employeeId,'Your supervisor replied',t.id);result=row;
  }else if(action==='reflection.draft'||action==='reflection.submit'){
    const sh=s.shifts.find(sh=>sh.id===p.shiftId&&sh.employeeId===actor.id);insist(sh,'Use your assigned shift',403);
    const existing=s.reflections.find(r=>r.shiftId===sh.id&&r.employeeId===actor.id);insist(!existing,'This shift update is already submitted');
    const assigned=s.tasks.filter(t=>t.employeeId===actor.id&&t.shiftId===sh.id).some(t=>t.learning);
    const row={id:'draft-'+sh.id,employeeId:actor.id,shiftId:sh.id,workDate:sh.workDate,achievements:text(p.achievements,3000),learning:text(p.learning,2000),application:text(p.application,2000),support:text(p.support,2000),noLearning:!!p.noLearning,links:(p.links||[]).map(v=>text(v,1000)).filter(Boolean),attachments:attachments(p.attachments),updatedAt:now,status:'draft'};
    insist(row.links.every(v=>/^https?:\/\//i.test(v)),'Use full HTTP or HTTPS links');
    if(action==='reflection.submit'){
      required(row.achievements,'What did you achieve?');insist(!(assigned&&row.noLearning),'A learning focus was assigned. Describe what happened, including anything still unclear.');insist(row.noLearning||row.learning,'Describe your learning or select No new learning today');if(!row.noLearning)required(row.application,'How will you use it?');
      row.id=uid('reflection');row.status='submitted';row.createdAt=now;row.taskSnapshot=s.tasks.filter(t=>t.employeeId===actor.id&&t.shiftId===sh.id).map(t=>({id:t.id,title:t.title,status:t.status}));s.reflections.push(row);s.drafts=s.drafts.filter(d=>d.shiftId!==sh.id||d.employeeId!==actor.id);notify(sh.supervisorId,'Shift update received from '+actor.name);result=row;
    }else{s.drafts=s.drafts.filter(d=>d.shiftId!==sh.id||d.employeeId!==actor.id);s.drafts.push(row);result=row;}
  }else if(action==='task.carry'){
    const t=getTask();manager(t.employeeId);insist(!['accepted','submitted'].includes(t.status),'Review submitted work before carrying it forward');manager(p.employeeId);insist(p.confirm===true,'Confirm the new owner and deadline');const d=new Date(p.due);insist(Number.isFinite(+d),'Use a valid new deadline');const sh=s.shifts.find(x=>x.id===p.shiftId&&x.employeeId===p.employeeId);insist(sh,'Select a shift for the new owner');const before={employeeId:t.employeeId,due:t.due,shiftId:t.shiftId};t.employeeId=p.employeeId;t.due=d.toISOString();t.shiftId=sh.id;t.reviewerId=person(p.employeeId).managerId;touch(t,'carried forward');t.history.at(-1).previous=before;notify(t.employeeId,'Task carried forward: '+t.title,t.id);result=t;
  }else if(action==='incident.create'){
    const row={id:uid('incident'),title:required(p.title,'Issue',200),description:required(p.description,'What happened?'),location:required(p.location,'Location',200),restricted:!!p.restricted,priority:p.priority==='urgent'?'urgent':'normal',reporterId:actor.id,createdAt:now,status:'Open'};s.incidents.push(row);notify('mgr','Issue reported: '+row.title);result=row;
  }else if(action==='import.create'){
    insist(actor.level==='manager','Manager access required',403);insist(s.reportDefinitions.includes(p.report),'Choose a report');const rows=p.rows;insist(Array.isArray(rows)&&rows.length&&rows.length<=500,'Import between 1 and 500 rows');insist(rows.every(r=>r.source_id&&/^\d{4}-\d\d-\d\d$/.test(r.date)&&Number.isFinite(Number(r.value))),'Each row needs source_id, YYYY-MM-DD date and numeric value');const unique=new Set(rows.map(r=>r.source_id));insist(unique.size===rows.length,'Duplicate source IDs in this import');const row={id:uid('import'),report:p.report,rows:rows.map(r=>({source_id:text(r.source_id,100),date:r.date,value:Number(r.value),unit:text(r.unit,30)})),status:'Awaiting reconciliation',createdAt:now,by:actor.id};s.imports=s.imports.filter(i=>i.report!==p.report);s.imports.push(row);result=row;
  }else if(action==='business.save'){
    insist(['manager','supervisor'].includes(actor.level)||['Marketing','Guest Service'].includes(actor.department),'Tool unavailable for your role',403);const row={id:uid('business'),kind:required(p.kind,'Type',100),title:required(p.title,'Title',200),details:text(p.details,6000),scheduledAt:text(p.scheduledAt,100),status:'Draft — no external delivery',ownerId:actor.id,createdAt:now};s.business.push(row);result=row;
  }else if(action==='asset.save'){
    insist(actor.level==='manager'||actor.department==='Engineering','Asset management requires Engineering or park management',403);
    const current=p.id?s.assets.find(a=>a.id===p.id):null;
    if(p.id)insist(current,'Asset unavailable');
    const row=current||{id:required(p.assetId,'Asset ID',100),status:'Not commissioned — on hold',revision:0,history:[]};
    if(!current)insist(!s.assets.some(a=>a.id===row.id),'That asset ID already exists');
    row.name=required(p.name,'Asset name',200);row.location=required(p.location,'Location',200);row.model=text(p.model,200);row.serial=text(p.serial,200);row.criticality=text(p.criticality,50)||'normal';row.ownerId=p.ownerId||actor.id;insist(person(row.ownerId),'Choose an asset owner');row.nextService=required(p.nextService,'Next service date',30);insist(/^\d{4}-\d\d-\d\d$/.test(row.nextService),'Use a valid service date');row.serviceInterval=text(p.serviceInterval,200);row.warranty=text(p.warranty,100);row.documents=text(p.documents,1000);row.revision++;row.history=row.history||[];row.history.push({at:now,actorId:actor.id,action:current?'asset details updated':'asset registered'});if(!current)s.assets.push(row);result=row;
  }else if(action==='shift.create'){
    manager(p.employeeId);const start=new Date(p.start),end=new Date(p.end);insist(Number.isFinite(+start)&&Number.isFinite(+end)&&end>start&&end-start<=24*3600000,'Enter a shift up to 24 hours, with end after start');const row={id:uid('shift'),employeeId:p.employeeId,workDate:dayBKK(start),start:start.toISOString(),end:end.toISOString(),location:required(p.location,'Location',200),supervisorId:person(p.employeeId).managerId};insist(!s.shifts.some(sh=>sh.employeeId===p.employeeId&&sh.start<row.end&&sh.end>row.start),'This employee already has an overlapping shift');s.shifts.push(row);result=row;
  }else if(action==='recurrence.generate'){
    insist(actor.level==='manager','Manager access required',403);let count=0;
    for(const t of s.tasks.filter(t=>t.repeat)){
      const originalShift=s.shifts.find(sh=>sh.id===t.shiftId);if(!originalShift)continue;
      const gap=t.repeat==='weekly'?7:1;
      for(const sh of s.shifts.filter(sh=>sh.employeeId===t.employeeId&&sh.start>originalShift.start)){
        const days=Math.round((Date.parse(sh.workDate+'T00:00:00Z')-Date.parse(originalShift.workDate+'T00:00:00Z'))/86400000);if(days%gap)continue;
        const key=`repeat:${t.id}:${sh.id}`;if(s.tasks.some(x=>x.dedupeKey===key))continue;
        const due=new Date(Date.parse(sh.start)+(Date.parse(t.due)-Date.parse(originalShift.start))).toISOString();
        const copy={...structuredClone(t),id:uid('task'),shiftId:sh.id,due,status:'todo',revision:1,history:[{at:now,actorId:actor.id,action:'recurring assignment confirmed'}],dedupeKey:key,repeat:'',checked:[],latestSubmissionId:null};s.tasks.push(copy);notify(copy.employeeId,'Recurring task assigned: '+copy.title,copy.id);count++;
      }
    }result={count};
  }else if(action==='notification.read'){
    s.notifications.filter(n=>n.recipientId===actor.id).forEach(n=>n.read=true);
  }else if(action==='membership.set'){
    insist(actor.id==='mgr','Owner manager access required',403);insist(person(p.employeeId),'Unknown employee');const key=required(p.principal,'ChatGPT user ID',200);insist(!s.memberships[key]||s.memberships[key]===p.employeeId,'That account is already assigned');s.memberships[key]=p.employeeId;result={employeeId:p.employeeId};
  }else{insist(false,'Unknown action');}
  s.audit.push({id:uid('audit'),at:now,actorId:actor.id,action,entityId:result.id||p.id||null});s.commands.push(command.id);s.version++;return {state:s,result};
}
export function weeklySummary(state,employeeId,from,to){
  const inRange=d=>(!from||d>=from)&&(!to||d<=to);const refs=state.reflections.filter(r=>r.employeeId===employeeId&&inRange(r.workDate));const tasks=state.tasks.filter(t=>t.employeeId===employeeId&&inRange(dayBKK(new Date(t.due))));return {reflections:refs,accepted:tasks.filter(t=>t.status==='accepted'),submitted:tasks.filter(t=>t.status==='submitted'),unfinished:tasks.filter(t=>!['accepted','submitted'].includes(t.status)),help:state.help.filter(h=>h.employeeId===employeeId&&h.status==='open'),learning:refs.filter(r=>r.learning&&!r.noLearning).map(r=>({date:r.workDate,learning:r.learning,application:r.application})),support:refs.filter(r=>r.support).map(r=>({date:r.workDate,support:r.support}))};
}

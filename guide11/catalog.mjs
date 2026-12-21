import {GUIDE_MEDIA} from './media-manifest.mjs';
const topic = (title, summary, steps, options={}) => ({title,summary,steps:steps.map(([title,body,role])=>({title,body,role:role||'Your next step'})),video:null,poster:'models/renders87/whole.jpg',...options});

export const DEPARTMENT_GUIDES = [
 {id:'management',name:'Management',short:'Leadership',headline:'See what needs a decision.',purpose:'Park performance, responsible people, approvals and the work that needs support.',image:'models/renders87/whole.jpg',tools:['Performance overview','Employee directory','Work review'],lead:'Park manager'},
 {id:'operations',name:'Park Operations',short:'Operations',headline:'Keep the operating day in view.',purpose:'Attraction status, opening checks, queue observations and the next handover.',image:'models/renders87/slides.jpg',tools:['Opening readiness','Attraction records','Queue observations'],lead:'Operations supervisor'},
 {id:'lifeguards',name:'Lifeguards & Water Safety',short:'Lifeguards',headline:'Know your post and your team.',purpose:'Assigned posts, coverage, required training and clear escalation routes.',image:'models/renders87/wave.jpg',tools:['Post coverage','Shift assignments','Approved checks'],lead:'Lifeguard supervisor'},
 {id:'admissions',name:'Admissions & Ticketing',short:'Admissions',headline:'Make the arrival easier.',purpose:'Entry records, ticket channels, group arrivals and exceptions that need attention.',image:'models/renders87/entrance.jpg',tools:['Admissions records','Group arrivals','Voucher exceptions'],lead:'Admissions supervisor'},
 {id:'guest',name:'Guest Services',short:'Guest services',headline:'Keep every guest request moving.',purpose:'Locker and cabana requests, lost property, feedback and service follow-up.',image:'models/renders87/entrance.jpg',tools:['Service cases','Guest conversations','Feedback'],lead:'Guest services supervisor'},
 {id:'engineering',name:'Engineering & Maintenance',short:'Engineering',headline:'Follow the repair through.',purpose:'Asset history, open work orders, preventive work and the parts needed to finish.',image:'models/renders87/slides.jpg',tools:['Work orders','Asset register','Parts requests'],lead:'Engineering supervisor'},
 {id:'water',name:'Water Quality & Utilities',short:'Water & utilities',headline:'Keep checks and readings connected.',purpose:'Reading records, missing checks, equipment issues and electricity and water usage.',image:'models/renders87/wave.jpg',tools:['Water readings','Utility trends','Review queue'],lead:'Water quality supervisor'},
 {id:'services',name:'Park Services',short:'Park services',headline:'Care for the places guests use.',purpose:'Public-area cleaning, changing facilities, grounds, waste and supply requests.',image:'models/renders87/river.jpg',tools:['Area checks','Cleaning tasks','Supply requests'],lead:'Park services supervisor'},
 {id:'security',name:'Security',short:'Security',headline:'Make the response clear.',purpose:'Patrols, reported incidents, public-area camera references and follow-up work.',image:'models/renders87/entrance.jpg',tools:['Patrol records','Incident response','Shift handover'],lead:'Security supervisor'},
 {id:'food',name:'Food & Beverage',short:'Food & beverage',headline:'Know what each outlet needs.',purpose:'Outlet sales, best sellers, preparation, stock exceptions and service priorities.',image:'models/renders87/whole.jpg',tools:['Outlet sales','Stock checks','Service preparation'],lead:'F&B supervisor'},
 {id:'retail',name:'Retail & Photography',short:'Retail',headline:'See sales and stock together.',purpose:'Product sales, visitor orders, stock availability and replenishment.',image:'models/renders87/entrance.jpg',tools:['Sales records','Product stock','Replenishment'],lead:'Retail supervisor'},
 {id:'sales',name:'Sales & Partnerships',short:'Sales',headline:'From enquiry to a prepared visit.',purpose:'Leads, quotations, groups, agents and the follow-up that moves each opportunity.',image:'models/renders87/whole.jpg',tools:['Sales pipeline','Quote drafts','Visit calendar'],lead:'Sales manager'},
 {id:'marketing',name:'Marketing',short:'Marketing',headline:'Connect the campaign to the plan.',purpose:'Channel results, campaigns, content due and the next useful creative task.',image:'models/renders87/surf.jpg',tools:['Campaign reports','Content calendar','Copy drafts'],lead:'Marketing manager'},
 {id:'events',name:'Events & Entertainment',short:'Events',headline:'Keep every event handover together.',purpose:'Event briefs, venues, preparation, crews and the commitments made to a group.',image:'models/renders87/wave.jpg',tools:['Event calendar','Preparation tasks','Event brief'],lead:'Events manager'},
 {id:'people',name:'HR & Training',short:'HR & training',headline:'A clear shift and a useful goal.',purpose:'Employee responsibilities, staffing, learning, attendance and daily updates.',image:'models/renders87/whole.jpg',tools:['People directory','Shift schedule','Learning & updates'],lead:'HR manager'},
 {id:'finance',name:'Finance',short:'Finance',headline:'See the result. Test the plan.',purpose:'Actuals, budgets, invoices, attendance-based projections and cash planning.',image:'models/renders87/whole.jpg',tools:['12-month forecast','13-week cash plan','Budget review'],lead:'Finance manager'},
 {id:'purchasing',name:'Purchasing & Inventory',short:'Purchasing',headline:'From a request to a checked delivery.',purpose:'Low stock, requisitions, suppliers, purchase approvals and receiving.',image:'models/renders87/entrance.jpg',tools:['Stock register','Purchase requests','Supplier records'],lead:'Purchasing supervisor'},
 {id:'it',name:'IT & Systems',short:'IT & systems',headline:'Keep support work visible.',purpose:'Ticketing and POS issues, devices, access requests and system connections.',image:'models/renders87/entrance.jpg',tools:['Support tasks','System records','Access requests'],lead:'IT supervisor'}
];

export const HELP_TOPICS = {
 overview:topic('Start with the management overview','Find the result, the exception and the person who owns the next step.',[
  ['Choose the period','Use the reporting period to read the same time window across attendance, revenue and costs. Figures in this demo are illustrative.','Management'],
  ['Open the exception','Start with an item needing attention. Open its supporting records to understand the status and context.','Responsible team'],
  ['Find the person','Open Team to see an employee’s role, reporting line, assigned work and requests for help.','Manager'],
  ['Follow the result','Assign a clear outcome, then review submitted work and the employee’s shift update.','Manager + employee']
 ],{entry:'management.html#Overview',group:'Start here',poster:'models/renders87/whole.jpg'}),
 park:topic('Explore the park and its work','Use the park view to move from a place to the team and records behind it.',[
  ['Explore the park','Open the park model. Use the viewer’s controls to inspect a zone or choose a saved camera view.','Park overview'],
  ['Choose a working area','Open the attraction, outlet or facility you need. Review the relevant operational records and current work.','Zone or facility'],
  ['Give the work an owner','Open a record, describe the expected result and assign the appropriate employee. Keep the source context with the task.','Responsible team'],
  ['Keep release separate','Submission and manager acceptance record the work. They do not reopen a ride, release a pool or replace the designated operating sign-off.','Authorized operational review']
 ],{entry:'management.html#Park',group:'Start here',poster:'models/renders87/slides.jpg'}),
 team:topic('The employee’s day','Know what to do, what to learn and what to report at the end of your shift.',[
  ['Read your goal','Today shows your shift, work location, daily goal and priority tasks. Required checks remain visible.','Employee'],
  ['Open the task','Read “Done means”, the checklist and any learning focus. Start the work or ask for help in the same card.','Employee'],
  ['Submit your result','Record what you completed and attach the requested evidence. Submitted work waits for review.','Employee'],
  ['Finish your day','Write what you achieved, what you learned and how you will use it. Unfinished tasks remain open.','Employee'],
  ['Review and follow up','The manager can accept work or return it with a clear explanation. Feedback stays with the task.','Manager']
 ],{entry:'team.html',group:'Start here'}),
 directory:topic('Find employees and responsibilities','Use one directory to understand who does what and how their work is progressing.',[
  ['Find a person','Open Team and search by employee name, role or department.','Management'],
  ['Open their profile','Check their role, supervisor, assigned work and current shift. Demo profiles are fictional.','Employee profile'],
  ['Assign or support','Give a clear task with a due time and “Done means”, or respond to a request for help.','Manager'],
  ['Review the outcome','Read submissions, review decisions and previous shift updates together.','Manager']
 ],{entry:'management.html#Team',group:'Daily work'}),
 tools:topic('Use your department workspace','Your work tools and relevant department data stay together.',[
  ['Open My Tools','Start in the department shown for your selected demo employee.','Employee'],
  ['Read the working picture','Review relevant records and priorities, such as leads for Sales or work orders for Engineering.','Department'],
  ['Choose the tool','Open the tool for the next task. Keep drafts, planned dates and follow-up notes with the work.','Employee'],
  ['Check before external action','Drafting does not publish a post, send a message, place an order or connect a live system.','Responsible reviewer']
 ],{entry:'team.html#My%20Tools',group:'Daily work'}),
 schedule:topic('Follow your shift schedule','Keep your assigned time, location and tasks in view.',[
  ['Open Schedule','Read the date, shift times, location and assigned supervisor. Times use Asia/Bangkok.','Employee'],
  ['Check the work due','Open tasks linked to the shift and review their deadlines.','Employee'],
  ['Raise a conflict','Ask your supervisor for help when a deadline or coverage requirement needs attention.','Employee + supervisor'],
  ['Close with a handover','Use your end-of-shift update for achievements, learning and unfinished work. The update does not clock you out.','Employee']
 ],{entry:'team.html#Schedule',group:'Daily work'}),
 business:topic('Review the business by department','Open a department for the records, measures and decisions that matter there.',[
  ['Choose the department','Open Business and select the team you need.','Management'],
  ['Read its priorities','Check the department’s headline measures and open records behind any exception.','Department view'],
  ['Use the working records','Follow a lead, campaign, sale, invoice or purchase through its recorded state.','Responsible owner'],
  ['Assign the next step','Create a clear task with an owner, due time and expected result when work needs follow-up.','Manager']
 ],{entry:'management.html#Business',group:'Start here'}),
 reports:topic('Read and check reports','Understand which period, records and source a report represents.',[
  ['Choose the report','Open Reports for the relevant operational view or dated published source.','Management'],
  ['Check the period and basis','Read the date, units and source status. Sample operational figures are separate from historical published reports.','Report reader'],
  ['Open the detail','Inspect the underlying records or source link before drawing a conclusion.','Record or source'],
  ['Export when needed','Use available exports for review. Live refresh requires configured and reconciled source connections.','Responsible owner']
 ],{entry:'management.html#Reports',group:'Start here'}),
 sales:topic('Move a group enquiry forward','Keep the lead, quotation and planned visit connected to the people doing the work.',[
  ['Open the lead','Read the enquiry, contact, expected value, current stage and next follow-up.','Sales'],
  ['Prepare the quotation','Draft the scope and proposed offer. Review the details before any external communication.','Sales'],
  ['Record the visit plan','Keep the event or group date and requirements visible for the next handover.','Sales + events'],
  ['Assign the preparation','Give Admissions, Events, F&B or Operations the relevant work and expected result.','Responsible teams'],
  ['Follow the outcome','Update the opportunity and record remaining actions. A draft does not send a quotation automatically.','Sales']
 ],{entry:'management.html#Business',group:'Departments'}),
 finance:topic('Plan attendance, revenue and cash','Explore the waterpark forecast with clear assumptions and separate cash timing.',[
  ['Start with actuals','Read attendance, admissions and ancillary revenue for the selected sample period.','Finance'],
  ['Review the assumptions','Set operating days, paid and complimentary attendance, net admission yield, ancillary spend and operating costs.','Finance planner'],
  ['Compare scenarios','Use the 12-month forecast to compare base, lower-attendance and higher-attendance plans.','Management'],
  ['Review cash timing','Use the 13-week plan to consider receipts, supplier timing and capex separately from the operating result.','Finance'],
  ['Save and review','Save your assumptions and export the plan for discussion. Forecasts are illustrative planning scenarios.','Finance + management']
 ],{entry:'management.html#Business',group:'Departments'})
};

const departmentSteps = {
 management:[['Start with priorities','Review the operating result, exceptions and decisions needing attention.'],['Find the responsible person','Use Team to see the employee’s role, manager and work.'],['Assign a clear outcome','Set the owner, deadline and “Done means”. Add practical learning when useful.'],['Review the result','Read submissions and shift updates; return unclear work with specific feedback.']],
 operations:[['Check the operating picture','Review attraction records, readiness and reported disruptions.'],['Inspect the context','Open the relevant location and its checks or queue observations.'],['Assign the follow-up','Send a clear task to the responsible team with the location and expected outcome.'],['Record the authorized decision','Keep qualified operating release separate from task acceptance.']],
 lifeguards:[['Read your assignment','Check your post, shift, supervisor and required briefing.'],['Review coverage and checks','Open the assigned coverage record and the approved procedure reference.'],['Report a gap or issue','Escalate through the relevant task or incident record; preserve the location and context.'],['Complete the handover','Record the requested checks and evidence for the designated reviewer.']],
 admissions:[['Review arrivals','Check group visits, entry records and ticket channels.'],['Open an exception','Read the ticket or voucher record and its current status.'],['Record the next action','Keep the assigned owner and follow-up together. Refunds and other approvals need the responsible reviewer.'],['Reconcile the shift','Compare the relevant sales and entry records; keep orders and actual visits distinct.']],
 guest:[['Choose the case','Open the guest request, feedback item, locker issue or lost-property record.'],['Read the context','Check the location, previous response and person responsible.'],['Coordinate the response','Assign the required work to the appropriate team and record progress.'],['Follow up with the guest','Record the outcome and any remaining support needed.']],
 engineering:[['Review priorities','Open critical work orders and the preventive schedule.'],['Inspect the asset record','Read its location, history and required approved instructions.'],['Complete and document the work','Record findings, parts needed and evidence for review.'],['Request the required review','Task acceptance does not remove a safety hold or authorize reopening.']],
 water:[['Open the reading log','Find the assigned pool, meter or equipment record.'],['Record the check','Use the approved site procedure and preserve the measurement, units and context.'],['Escalate an exception','Flag a missing check or a result requiring qualified review. This guide does not define treatment thresholds.'],['Keep the review visible','Record the responsible reviewer and follow-up without treating task completion as operational release.']],
 services:[['Review the assigned areas','Check the public areas, toilets, changing facilities and grounds that need attention.'],['Open the work card','Read the expected result, location and any reported hazard.'],['Complete the work','Record progress, supplies needed and the requested evidence.'],['Hand over remaining issues','Tell the responsible supervisor what still needs checking.']],
 security:[['Read your zone and priorities','Check assigned patrol work and reported incidents.'],['Open the relevant record','Preserve the time, location and context; use the permitted incident view.'],['Coordinate the response','Give the responsible team a clear next action and keep follow-up visible.'],['Record the handover','Use the required authorized review for closure. Demo camera references are not live feeds.']],
 food:[['Review outlet performance','Check sales, best sellers and current service priorities.'],['Check the stock exception','Open the item, quantity and relevant receiving or expiry context.'],['Assign preparation or purchasing','Keep the needed quantity, timing and responsible team clear.'],['Review completion','Record the receiving or preparation result and unresolved issues.']],
 retail:[['Check sales and orders','Review outlet activity and visitor orders needing follow-up.'],['Open the stock record','Check the item, quantity and location.'],['Request replenishment','Record the needed stock and the responsible purchasing or stores team.'],['Confirm the outcome','Update the recorded result after the appropriate receiving check.']],
 marketing:[['Review channel results','Read the campaign or dated source report and its reporting period.'],['Plan the next content','Use the calendar to keep the channel, planned date and owner visible.'],['Prepare a draft','Create copy or a brief, then save it for review.'],['Submit the work','Attach the draft and record what you learned. External publishing requires a connected, authorized workflow.']],
 events:[['Open the event','Check the date, venue, group needs and current status.'],['Review dependencies','Identify the preparation needed from Admissions, Operations, F&B and other teams.'],['Assign the work','Give each person a due time and an expected result.'],['Use the handover','Review preparation evidence and record outstanding commitments.']],
 people:[['Find the employee','Search Team by person, department or role.'],['Review their context','Check the role, supervisor, shift and assigned work.'],['Support practical learning','Attach a relevant learning focus to real work and keep required qualifications separate.'],['Read the update','Review achievements, learning and support needed without inferring unrecorded performance.']],
 purchasing:[['Review requests and low stock','Open the stock exception or purchase request with its source context.'],['Check the required details','Confirm the item, quantity, timing, supplier and responsible approver.'],['Follow the delivery','Keep the request, approval and receiving work connected.'],['Record the result','Update the verified receipt and any difference. Saving a draft does not order from a supplier.']],
 it:[['Open the support issue','Read the affected device or system, location and reported symptoms.'],['Confirm the owner','Give the issue a responsible person and expected result.'],['Record the work','Save findings and evidence; use approved access and change procedures.'],['Review and follow up','Confirm the outcome with the requester. Connection status does not imply a live integration.']]
};

for (const d of DEPARTMENT_GUIDES) {
 if(HELP_TOPICS[d.id]) continue;
 HELP_TOPICS[d.id] = topic(d.name, d.purpose, departmentSteps[d.id].map(([title,body],i)=>[title,body,i===3?'Review & handover':d.lead]),{poster:d.image,entry:d.id==='operations'?'management.html#Park':d.id==='people'?'management.html#Team':'management.html#Business',group:'Departments'});
}

for (const d of DEPARTMENT_GUIDES) HELP_TOPICS[d.id].entry='management.html?department='+encodeURIComponent(d.id)+'#Business';

for (const [key,media] of Object.entries(GUIDE_MEDIA)) {
 if(HELP_TOPICS[key]&&media.video) Object.assign(HELP_TOPICS[key],media);
}
export const GUIDE_KEYS = Object.keys(HELP_TOPICS);

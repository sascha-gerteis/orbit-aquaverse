import {HELP_TOPICS,GUIDE_KEYS} from './catalog.mjs';
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const qs=new URLSearchParams(location.search);
let current=HELP_TOPICS[qs.get('topic')]?qs.get('topic'):'overview',mode=['visual','video'].includes(qs.get('mode'))?qs.get('mode'):'read',step=0,timer=null;
const el=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;};
const groupOrder=['Start here','Daily work','Departments'];
const visualSteps=()=>HELP_TOPICS[current].walkthrough||HELP_TOPICS[current].steps;
function stop(){if(timer){clearInterval(timer);timer=null;}$('#play-walkthrough').textContent=step>=visualSteps().length-1?'Replay walkthrough':'Play walkthrough';}
function navigation(){const query=$('#guide-search').value.toLowerCase().trim();$('.help-sidebar').classList.toggle('searching',Boolean(query));const nav=$('#guide-navigation');nav.replaceChildren();const matches=GUIDE_KEYS.filter(k=>{const t=HELP_TOPICS[k];return [t.title,t.summary,...t.steps.flatMap(s=>[s.title,s.body])].join(' ').toLowerCase().includes(query);});for(const group of groupOrder){const keys=matches.filter(k=>(HELP_TOPICS[k].group||'Departments')===group);if(!keys.length)continue;nav.append(el('h2',group,'help-group'));const links=el('div',undefined,'help-links');for(const k of keys){const b=el('button',HELP_TOPICS[k].title);b.type='button';b.dataset.topic=k;if(k===current)b.setAttribute('aria-current','page');b.addEventListener('click',()=>choose(k,true));links.append(b);}nav.append(links);}if(!matches.length)nav.append(el('p','No guide matches that search. Try a department or task.','no-results'));$('#guide-count').textContent=matches.length+' guides';}
function fillOptions(){const select=$('#guide-select');for(const group of groupOrder){const g=document.createElement('optgroup');g.label=group;for(const k of GUIDE_KEYS.filter(k=>(HELP_TOPICS[k].group||'Departments')===group)){const o=el('option',HELP_TOPICS[k].title);o.value=k;g.append(o);}select.append(g);}}
function showStep(index){
 const t=HELP_TOPICS[current],steps=visualSteps();
 step=Math.max(0,Math.min(steps.length-1,index));const s=steps[step];
 $('#walkthrough-role').textContent=(step+1)+' / '+steps.length+' · '+(s.role||'Your next step');
 $('#walkthrough-title').textContent=s.title;$('#walkthrough-body').textContent=s.body;
 $('#walkthrough-image').src=s.image||t.poster||'models/renders87/whole.jpg';
 $('#walkthrough-image').alt='Actual Aquaverse demo screen: '+s.title;
 $('#walkthrough-expand').href=$('#walkthrough-image').src;
 $('#walkthrough-select').value=String(step);
 $('#walkthrough-stage').replaceChildren(...steps.map((_,i)=>el('span',undefined,i<=step?'active':'')));
 $('#previous-step').disabled=step===0;$('#next-step').disabled=step===steps.length-1;
 if(!timer)$('#play-walkthrough').textContent=step===steps.length-1?'Replay walkthrough':'Play walkthrough';
}
function chooseMode(next,focus=false){stop();$('#guide-video').pause();mode=next==='video'&&!HELP_TOPICS[current].video?'read':next;for(const k of ['read','visual','video']){$('#'+k+'-panel').hidden=k!==mode;const b=$('#'+k+'-tab');b.setAttribute('aria-selected',String(k===mode));b.tabIndex=k===mode?0:-1;if(focus&&k===mode)b.focus();}}
function choose(key,user=false){stop();$('#guide-video').pause();current=HELP_TOPICS[key]?key:'overview';step=0;const t=HELP_TOPICS[current];document.title=t.title+' — ORBIT Aquaverse guide';$('#guide-title').textContent=t.title;$('#guide-summary').textContent=t.summary;$('#guide-group').textContent=t.group||'Departments';$('#guide-select').value=current;$('#guide-entry').href=t.entry||'management.html';$('#read-steps').replaceChildren(...t.steps.map(s=>{const li=el('li');const d=el('div');d.append(el('h3',s.title),el('p',s.body),el('span',s.role,'step-role'));li.append(d);return li;}));$('#walkthrough-select').replaceChildren(...visualSteps().map((s,i)=>{const o=el('option',(i+1)+'. '+s.title);o.value=String(i);return o;}));$('#guide-video-description').textContent=t.videoDescription||'Captioned screen guide using fictional demo data. Pause or scrub to any point.';$('#video-tab').hidden=!t.video;const video=$('#guide-video');video.replaceChildren();if(t.video){video.src=t.video;video.poster=t.poster||'';if(t.captions){const track=document.createElement('track');track.kind='captions';track.srclang='en';track.label='English';track.src=t.captions;video.append(track);}}else{video.removeAttribute('src');video.load();}showStep(0);chooseMode(mode);navigation();if(user){const u=new URL(location.href);u.searchParams.set('topic',current);u.searchParams.delete('mode');history.pushState({topic:current},'',u);if(matchMedia('(max-width:640px)').matches)$('#guide-content').scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'instant':'smooth',block:'start'});}}
$('#walkthrough-select').addEventListener('change',e=>{stop();showStep(Number(e.target.value));});
$('#guide-search').addEventListener('input',navigation);$('#guide-select').addEventListener('change',e=>choose(e.target.value,true));
$$('[data-mode]').forEach(b=>{b.addEventListener('click',()=>chooseMode(b.dataset.mode));b.addEventListener('keydown',e=>{const tabs=$$('[data-mode]').filter(b=>!b.hidden),i=tabs.indexOf(b);let next;if(e.key==='ArrowRight')next=tabs[(i+1)%tabs.length];else if(e.key==='ArrowLeft')next=tabs[(i+tabs.length-1)%tabs.length];else if(e.key==='Home')next=tabs[0];else if(e.key==='End')next=tabs.at(-1);else return;e.preventDefault();chooseMode(next.dataset.mode,true);});});
$('#next-step').addEventListener('click',()=>{stop();showStep(step+1);});$('#previous-step').addEventListener('click',()=>{stop();showStep(step-1);});
$('#play-walkthrough').addEventListener('click',()=>{if(timer){stop();return;}if(step>=visualSteps().length-1)showStep(0);$('#play-walkthrough').textContent='Pause walkthrough';timer=setInterval(()=>{if(step>=visualSteps().length-1){stop();return;}showStep(step+1);if(step>=visualSteps().length-1)stop();},6500);});
document.addEventListener('visibilitychange',()=>{if(document.hidden){stop();$('#guide-video').pause();}});window.addEventListener('pagehide',stop);window.addEventListener('popstate',()=>{const p=new URLSearchParams(location.search);choose(p.get('topic')||'overview');});
fillOptions();choose(current);

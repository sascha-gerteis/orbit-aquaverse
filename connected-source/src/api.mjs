import {seed,resolveActor,visible,execute,uid,iso} from './model.mjs';
const json=(v,status=200)=>new Response(JSON.stringify(v),{status,headers:{'content-type':'application/json; charset=utf-8','cache-control':'no-store','x-content-type-options':'nosniff'}});
export async function api(request,store,env={}){
  const url=new URL(request.url);
  const principal=request.headers.get('oai-authenticated-user-id')||(env.LOCAL_DEMO?'local-demo-owner':null);
  if(!principal)return json({error:'Sign in with ChatGPT to open your workspace.'},401);
  if(!['GET','HEAD'].includes(request.method)){
    const origin=request.headers.get('origin');if(origin&&origin!==url.origin)return json({error:'Use the same ORBIT origin'},403);
  }
  try{
    let s=await store.read();if(!s){await store.initialize(seed(principal));s=await store.read();}
    const actor=resolveActor(s,principal,request.headers.get('x-orbit-actor'));
    const path=url.pathname;
    if(path==='/api/state')return json({...visible(s,actor,principal),storage:store.kind,principal:principal===s.owner?principal:undefined});
    if(path==='/api/command'&&request.method==='POST'){
      if(Number(request.headers.get('content-length'))>200000)return json({error:'Request too large'},413);
      const raw=await request.text();if(raw.length>200000)return json({error:'Request too large'},413);const c=JSON.parse(raw);
      if(c.action==='membership.set'&&principal!==s.owner)return json({error:'Only the site owner can connect an account'},403);
      if(c.action==='membership.set'&&c.payload?.principal===s.owner)return json({error:'The site owner retains their existing access'},403);
      const {state,result}=execute(s,actor,c);if(state!==s&&!await store.write(state,s.version))return json({error:'Someone saved a change first. Refresh and retry.',code:'CONFLICT'},409);
      return json({ok:true,result,state:visible(state,actor,principal)});
    }
    if(path==='/api/upload'&&request.method==='POST'){
      const form=await request.formData(),file=form.get('file');if(!file||typeof file==='string')return json({error:'Choose a file'},400);
      if(file.size>5*1024*1024||!file.size)return json({error:'Use a file between 1 byte and 5 MB'},413);
      const allowed=['image/jpeg','image/png','image/webp','application/pdf','text/plain','text/csv','video/mp4'];if(!allowed.includes(file.type))return json({error:'Upload JPG, PNG, WebP, PDF, TXT, CSV or MP4'},400);
      const id=uid('file'),key='evidence/'+id,meta={id,key,name:file.name.replace(/[\r\n"\\/]/g,'_').slice(0,160),type:file.type,size:file.size,employeeId:actor.id,createdAt:iso()};
      await store.putFile(key,await file.arrayBuffer(),meta);s.files.push(meta);s.version++;
      if(!await store.write(s,s.version-1)){await store.deleteFile(key);return json({error:'Another change arrived; retry the upload'},409);}
      return json({ok:true,file:meta});
    }
    if(path.startsWith('/api/file/')){
      const id=path.split('/').pop();const file=visible(s,actor,principal).files.find(f=>f.id===id);if(!file)return json({error:'File unavailable'},403);const blob=await store.getFile(file.key);if(!blob)return json({error:'File not found'},404);
      return new Response(blob,{headers:{'content-type':file.type,'content-disposition':`attachment; filename="${file.name}"`,'cache-control':'private, no-store','x-content-type-options':'nosniff'}});
    }
    return json({error:'Route not found'},404);
  }catch(e){return json({error:e.message||'Unable to save',code:e.status===409?'CONFLICT':undefined},e.status||400);}
}

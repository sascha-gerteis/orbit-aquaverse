import {api} from '../src/api.mjs';
import {html,css,js,guide,serviceWorker} from '../generated/assets.mjs';
function storage(env){
  return {kind:'Shared database',
    async read(){const r=await env.DB.prepare('SELECT json FROM orbit_state WHERE id = 1').first();return r?JSON.parse(r.json):null;},
    async initialize(s){await env.DB.prepare('INSERT OR IGNORE INTO orbit_state(id,version,json) VALUES(1,?,?)').bind(s.version,JSON.stringify(s)).run();},
    async write(s,v){const r=await env.DB.prepare('UPDATE orbit_state SET version = ?, json = ? WHERE id = 1 AND version = ?').bind(s.version,JSON.stringify(s),v).run();return r.meta.changes===1;},
    async putFile(key,bytes,meta){await env.BUCKET.put(key,bytes,{httpMetadata:{contentType:meta.type}});},
    async getFile(key){return (await env.BUCKET.get(key))?.body;},async deleteFile(key){await env.BUCKET.delete(key);}
  };
}
export default {async fetch(request,env){
  const path=new URL(request.url).pathname;
  if(path.startsWith('/api/')){if(!env.DB)return new Response(JSON.stringify({error:'Database connection unavailable'}),{status:503,headers:{'content-type':'application/json'}});return api(request,storage(env));}
  const entry=path==='/app.js'?[js,'text/javascript']:path==='/style.css'?[css,'text/css']:path==='/sw.js'?[serviceWorker,'text/javascript']:path.startsWith('/guide/')?[guide,'text/html']:['/','/management','/team'].includes(path)?[html,'text/html']:null;
  if(!entry)return new Response('Not found',{status:404});
  return new Response(entry[0],{headers:{'content-type':entry[1]+'; charset=utf-8','cache-control':'no-cache','x-content-type-options':'nosniff','referrer-policy':'same-origin','content-security-policy':"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'self' https://chatgpt.com; base-uri 'self'; form-action 'self'"}});
}};

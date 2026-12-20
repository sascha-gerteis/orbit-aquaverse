import {readFile,writeFile,mkdir,cp,rm} from 'node:fs/promises';
const read=p=>readFile(new URL('../'+p,import.meta.url),'utf8');
await mkdir('generated',{recursive:true});
const a={html:await read('public/index.html'),css:await read('public/style.css'),js:await read('public/app.js'),guide:await read('public/guide.html'),serviceWorker:await read('public/sw.js')};
await writeFile('generated/assets.mjs',Object.entries(a).map(([k,v])=>`export const ${k}=${JSON.stringify(v)};`).join('\n'));
await rm('dist',{recursive:true,force:true});await mkdir('dist/server',{recursive:true});await mkdir('dist/.openai',{recursive:true});
// Bundle the four dependency-free modules into the required single Worker entry.
const files=['src/model.mjs','src/api.mjs','generated/assets.mjs','worker/index.js'];
let bundle='';for(const f of files){let t=await read(f);t=t.replace(/^import .*?;\n/gm,'').replace(/export (?=(const|function|async function)\b)/g,'');bundle+='\n'+t;}
await writeFile('dist/server/index.js',bundle);await cp('.openai/hosting.json','dist/.openai/hosting.json');await cp('drizzle','dist/drizzle',{recursive:true});
console.log('Built ORBIT Aquaverse Worker, database migration and both dashboards.');

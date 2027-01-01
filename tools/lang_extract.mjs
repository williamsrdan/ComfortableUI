// Lists every piece of text in app/index.html as app/lang/en.json, and checks language files against it.
//   node tools/lang_extract.mjs                 writes app/lang/en.json
//   node tools/lang_extract.mjs --check fr.json reports what's missing, extra or broken in a language file
//   node tools/lang_extract.mjs --test out.json writes a made-up right-to-left test language: accented, longer text in ⟦ ⟧
// Needs Node 18+ and acorn (npm install acorn).
import fs from 'node:fs';import path from 'node:path';import {fileURLToPath,pathToFileURL} from 'node:url';import {createRequire} from 'node:module';
const root=path.dirname(path.dirname(fileURLToPath(import.meta.url)));const req=createRequire(process.env.ACORN||path.join(process.cwd(),'x.js'));const acorn=req('acorn');
const src=process.env.APP||path.join(root,'app/index.html');const html=fs.readFileSync(src,'utf8');
const m=html.match(/<script data-cu="">([\s\S]*?)<\/script>/);const js=m[1];const ast=acorn.parse(js,{ecmaVersion:'latest',sourceType:'script',allowAwaitOutsideFunction:true});
const T=new Map();const dec=t=>t.replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/&#10;/g,'\n').replace(/&nbsp;/g,'\u00a0');
const letters=t=>/[A-Za-z]{2,}/.test(t.replace(/\{[^}]*\}/g,''));
function add(t,where){t=dec(t).trim().replace(/\s+/g,' ');if(!letters(t)||t.length>700||/^(ComfortableUI|ComfyUI|Claude|WilliamsRDan|Andy Lo|MediaWiki|Obsidian|GitHub|Blender|Civitai|Hugging Face|VoiceStudio|Ko-fi|Throne)$/.test(t))return;let n=0,w=0;const map=new Map();t=t.replace(/\{(w?)(\d+)\}/g,(_,a,b)=>{const k=a+b;if(!map.has(k)||true){map.set(k,(a||'')+(++n))}return '{'+map.get(k)+'}'});if(!T.has(t))T.set(t,where)}
const strs=n=>{const out=[];(function f(x){if(!x)return;if(x.type==='ConditionalExpression'){f(x.consequent);f(x.alternate)}else if(x.type==='LogicalExpression'){f(x.right);if(x.operator!=='&&')f(x.left)}else if(x.type==='Literal'&&typeof x.value==='string')out.push(x.value);else if(x.type==='TemplateLiteral')out.push(x.quasis.map(q=>q.value.cooked).join('{}'))})(n);return out};
// a template as text with {n} for what's filled in: {s} for a plural ending, {wN} for a choice between words
const flat=n=>{if(n.type==='Literal')return String(n.value);let k=0;return n.quasis.map((q,i)=>{const e=n.expressions[i];if(!e)return q.value.cooked;const v=strs(e);k++;const ph=v.length>1&&v.every(x=>['','s','es'].includes(x))?'{s}':v.some(x=>/<[a-z/]/i.test(x))?'\u0002':v.some(x=>/[A-Za-z]{2,}/.test(x))?`{w${k}}`:`{${k}}`;return q.value.cooked+ph}).join('')};
const isHtml=t=>/<\/?[a-z][^>]*>|<[a-z]+ /i.test(t);
function html1(t){for(const a of t.matchAll(/(?:title|placeholder|aria-label)="([^"]+)"/g))add(a[1],'attr');const body=t.replace(/<(script|style|svg|pre|textarea|code)\b[\s\S]*?<\/\1>/gi,'\u0002').replace(/=("|')(?:(?!\1)[\s\S])*\1/g,'=""').replace(/<\/?(?:b|i|em|strong)>/g,'\u0002').replace(/<[^>]*>?/g,'\u0002').replace(/^[^\u0002<]*>/,'\u0002');for(const x of body.split('\u0002'))add(x,'text')}
const TEXTY=new Set(['label','name','title','hint','ph','one','note','desc','text','about','msg','l','t','head','sub','help','keyHelp','why','tip','what']);
const looks=t=>/^[^A-Za-z]*[A-Z“‘(＋]/.test(t)&&/[a-z]{2}/.test(t)&&!/^[A-Z][a-z]+[A-Z]\w*$/.test(t)&&!/[\\{}=;]|https?:|\.(json|py|md|png|safetensors|gguf)$|^\w+\/\w+/.test(t.replace(/\{[^}]*\}/g,''))||(/ /.test(t)&&/^[a-z“{][\w’'“”, .…·—–(){}-]+$/.test(t)&&t.split(' ').length>1);
(function walk(n,p,key){if(!n||typeof n!=='object')return;if(Array.isArray(n)){n.forEach(x=>walk(x,p,key));return}if(!n.type)return;
 if(n.type==='TemplateLiteral'&&p?.type!=='TaggedTemplateExpression'||n.type==='Literal'&&typeof n.value==='string'){const t=flat(n);const plain=t.replace(/\u0002/g,'');
  if(isHtml(t))html1(t);
  /* words chosen inside a line ("online" or "offline"), when they stand in its text and not in a tag */
  if(n.type==='TemplateLiteral'&&(isHtml(t)||/ /.test(t))){let sofar='';n.expressions.forEach((e,i)=>{sofar+=n.quasis[i].value.cooked;if(sofar.lastIndexOf('<')>sofar.lastIndexOf('>')){return}for(const x of strs(e))if(!isHtml(x)&&letters(x)&&/^[^<>={};\\\/_]+$/.test(x.replace(/\{\}/g,''))&&!/^[a-z]+-[a-z-]+$/.test(x)){let k=0;add(x.replace(/\{\}/g,()=>`{${++k}}`),'word')}})}
  if(!isHtml(t))if(p?.type==='CallExpression'&&['toast','Error','armed','askSure','say'].includes(p.callee?.name)||p?.type==='NewExpression'&&p.callee?.name==='Error')t.split('\u0002').forEach(x=>add(x,'msg'));
  else if(p?.type==='AssignmentExpression'&&/textContent|title|placeholder|innerHTML|msg/.test(p.left?.property?.name||''))t.split('\u0002').forEach(x=>add(x,'set'));
  else if(p?.type==='Property'&&p.value===n&&TEXTY.has(p.key?.name||p.key?.value)&&letters(t)&&t.length<500)t.split('\u0002').forEach(x=>add(x,'prop'));
  else if(looks(plain)&&!(p?.type==='Property'&&p.key===n)&&!(p?.type==='BinaryExpression'&&/==/.test(p.operator))&&!(p?.type==='MemberExpression'))t.split('\u0002').forEach(x=>add(x,'maybe'))}
 for(const k of Object.keys(n))if(k!=='type'&&k!=='start'&&k!=='end')walk(n[k],n,k)})(ast.body,null,'');
html1(html.slice(html.indexOf('<body'),m.index));
const keys=[...T.keys()].sort((a,b)=>a.toLowerCase()<b.toLowerCase()?-1:1);const out=path.join(root,'app/lang');const arg=process.argv.slice(2);
const ph=t=>(t.match(/\{w?\d+\}/g)||[]).sort().join();
if(arg[0]==='--check'){const o=JSON.parse(fs.readFileSync(arg[1],'utf8')).text;const miss=keys.filter(k=>!(k in o)),extra=Object.keys(o).filter(k=>!T.has(k)),bad=Object.entries(o).filter(([k,v])=>(typeof v==='string'?[v]:Object.values(v)).some(x=>ph(x)!==ph(k)));
 console.log(`${keys.length} pieces · ${miss.length} missing · ${extra.length} no longer used · ${bad.length} with a lost or added {placeholder}`);for(const [n,L] of [['missing',miss],['unused',extra],['broken',bad.map(x=>x[0])]])for(const x of L.slice(0,20))console.log(`  ${n}: ${x}`);process.exit(miss.length||bad.length?1:0)}
else if(arg[0]==='--test'){const A={a:'á',e:'é',i:'í',o:'ö',u:'ü',c:'ç',n:'ñ',A:'Å',E:'É',I:'Î',O:'Ø',U:'Û'};const f=k=>'⟦'+k.replace(/\{s\}/g,'').split(/(\{[^}]*\})/).map((x,i)=>i%2?x:x.replace(/[aeioucnAEIOU]/g,c=>A[c])).join('')+(k.length>8?' ~~~':'')+'⟧';fs.writeFileSync(arg[1],JSON.stringify({lang:'en-XA',name:'⟦Tést⟧',dir:'rtl',text:Object.fromEntries(keys.map(k=>[k,f(k)]))}));console.log(keys.length+' pieces')}
else{fs.mkdirSync(out,{recursive:true});fs.writeFileSync(path.join(out,'en.json'),JSON.stringify({lang:'en',name:'English',dir:'ltr',text:Object.fromEntries(keys.map(k=>[k,k]))},null,1)+'\n');console.log(`${keys.length} pieces, ${keys.reduce((a,k)=>a+k.split(/\s+/).length,0)} words → app/lang/en.json`)}

import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {strict as assert} from 'node:assert';

const root = fileURLToPath(new URL('../',import.meta.url));
const read = p => fs.readFileSync(path.join(root,p),'utf8');
const rows = p => read(p).trimEnd().split('\n').slice(1).map(s=>s.split('\t'));
const safe = p => !path.isAbsolute(p) && !p.split('/').some(s=>!s || s==='.' || s==='..' || s.includes('\\'));
const catalog = rows('assets/catalog.tsv');
const names = new Map(), ids = new Set();
for (const [id,kind,p,n,h,...more] of catalog) {
  assert(id && kind && safe(p) && !ids.has(id) && !names.has(p),p);
  assert(/^\d+$/.test(n) && Number(n)>0 && /^[a-f0-9]{64}$/.test(h) && !more.length,p);
  names.set(p,{n:Number(n),h}); ids.add(id);
}
const dir = 'episodes/幕后01/work/';
const shots = rows(dir+'v005/引用镜头.tsv');
let frame = 0;
for(const [i,[number,a,b,mode,src]] of shots.entries()){
  assert(+number===i && +a===frame && +b>frame, 'timeline '+i);
  frame = +b;
  const p=path.join('episodes/幕后01',src);
  assert(names.has(p),p);
  if(p.startsWith('episodes/EP001/'))assert.equal(mode,'手机引用');
}
assert.equal(frame,2820);
const takes=rows(dir+'v006/旁白时间表.tsv');
const selected=JSON.parse(read(dir+'v006/select.json')).picks;
let last=0;
for(const [i,a,b,,,file] of takes){
  assert(+a>=last && +b>+a && +b<89.4334 && file===selected[i],file);
  assert(names.has(dir+'v006/'+file),file);last=+b;
}
assert.equal(takes.length,Object.keys(selected).length);
let links=0;
function walk(d=''){
  for(const e of fs.readdirSync(path.join(root,d),{withFileTypes:true})){
    if(e.name==='.git')continue;
    const p=path.join(d,e.name);
    if(e.isDirectory()){walk(p);continue;}
    if(!p.endsWith('.md')) continue;
    for(const [,link] of read(p).matchAll(/\]\(([^)]+)\)/g)){
      if(/^https?:|^#/.test(link))continue;
      const target=path.join(path.dirname(p),link.split('#')[0]);
      assert(safe(target) && fs.existsSync(path.join(root,target)),p+' -> '+target);
      links++;
    }
  }
}
walk();
console.log({links,assets:names.size,shots:shots.length,frames:frame,voice:takes.length});
if(process.argv.length>2){
  assert(process.argv.length===4 && process.argv[2]==='--media-root','node tools/check.mjs [--media-root PATH]');
  const media=fs.realpathSync(process.argv[3]);
  for(const [p,{n,h}] of names){
    const real=fs.realpathSync(path.join(media,p));
    assert(real.startsWith(media+path.sep) && fs.statSync(real).size===n,p);
    const hash=createHash('sha256');
    for await (const chunk of fs.createReadStream(real))hash.update(chunk);
    assert.equal(hash.digest('hex'),h,p);
  }
  console.log('Local files verified:',names.size);
}

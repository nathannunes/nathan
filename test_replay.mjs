import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import vm from 'node:vm';

const html = readFileSync(new URL('./public/index.html', import.meta.url),'utf8');
const source = html.match(/<script>([\s\S]+?)<\/script>/)[1];
for (const tag of ['script','style']) {
 const content = html.match(new RegExp('<'+tag+'>([\\s\\S]+?)</'+tag+'>'))[1];
 assert(html.includes('sha256-'+createHash('sha256').update(content).digest('base64')));
}
const ids = [...html.matchAll(/\sid="([^"]+)"/g)].map(x=>x[1]);
assert.equal(new Set(ids).size,ids.length);
for (const [,id] of html.matchAll(/href="#([^"]+)"/g)) assert(ids.includes(id));
assert(!/(<script\s+src|<iframe|\bfetch\(|\bXMLHttpRequest|\.innerHTML)/i.test(html));
assert.match(html,/connect-src 'none'/);
const element = () => ({ dataset:{}, attributes:{}, textContent:'', addEventListener(_, cb){this.click=cb;}, setAttribute(k,v){this.attributes[k]=v;} });
const elements=Object.fromEntries(ids.map(id=>[id,element()]));
const steps=Array.from({length:4},(_,i)=>Object.assign(element(),{dataset:{step:String(i)}}));
const motion={matches:false};
let action;
vm.runInNewContext(source,{
 document:{getElementById:id=>elements[id],querySelectorAll:()=>steps},
 window:{matchMedia:()=>motion},
 setInterval(fn){action=fn;return 7;},clearInterval(){action=null;}
});
const counts=()=>[elements.naive.textContent,elements.safe.textContent];
steps[0].click(); assert.deepEqual(counts(),[0,0]);
steps[1].click(); assert.deepEqual(counts(),[1,1]);
steps[2].click(); assert.deepEqual(counts(),[1,1]);
steps[3].click(); assert.deepEqual(counts(),[2,1]);
assert.equal(steps[3].attributes['aria-pressed'],'true');
assert.equal(steps[2].attributes['aria-pressed'],'false');
assert.match(elements.live.textContent,/Without guard: 2. With guard: 1./);
elements.reset.click(); assert.deepEqual(counts(),[0,0]);
elements.play.click(); action(); assert.deepEqual(counts(),[1,1]);
elements.play.click(); assert.equal(action,null);
elements.play.click(); action(); action(); action(); assert.deepEqual(counts(),[2,1]); assert.equal(action,null);
motion.matches=true; elements.play.click(); assert.deepEqual(counts(),[2,1]); assert.equal(action,null);
console.log('PASS: four replay stages, ledger counts, play/pause/reset, reduced motion, accessibility state, anchor targets and CSP hashes.');

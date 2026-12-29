import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import vm from 'node:vm';
const read = (path) => readFileSync(new URL('../'+path,import.meta.url),'utf8');
const asset=read('public/assets/sf26.js');
const page=read('public/index.html');
const pin='sha256-'+createHash('sha256').update(asset).digest('base64');
assert(page.includes("const SF26_INTEGRITY = '"+pin+"'"));
assert(page.match(/script-src [^;]+/)[0].includes(pin));
assert(asset.length<18000,'desktop geometry must stay below 18 KB of source');
const ctx={window:{}};
vm.runInNewContext(asset,ctx);
const mesh=ctx.window.nightshiftBuildSF26();
assert(mesh.length>2000&&mesh.length<4500);
for(const {points,color} of mesh){
  assert(points.length>=3&&points.every(v=>v.length===3&&v.every(Number.isFinite)));
  assert(color.length===3&&color.every(n=>Number.isInteger(n)&&n>=0&&n<=255));
}
assert(mesh.some(f=>f.color[0]>240&&f.color[1]>225),'white engine cover');
assert(mesh.some(f=>f.color[0]>220&&f.color[1]<45),'scarlet bodywork');
console.log('PASS: detailed mesh, bounded size, scarlet/white surfaces, and both integrity pins.');

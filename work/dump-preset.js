const { chromium } = require('playwright'); const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://'+path.resolve(__dirname,'base-original.html'));await p.waitForTimeout(300);
const d=await p.evaluate(()=>{const P=presetPack();return{
 objects:P.objects.filter(o=>!o.deleted).map(o=>({t:o.type,k:o.itemKind||'',f:o.folder||'',n:o.name,pts:o.points,two:!!o.twoHanded,grip:o.gripRole||'',limb:o.limbPart||'',slots:(o.grantsSlots||[]).length})),
 dolls:P.dolls.map(d=>({id:d.id,name:d.name,kind:d.kind,zones:d.zones.length})),
 keywords:P.keywords.map(k=>k.name)};});
console.log(JSON.stringify(d,null,1));await b.close();})();

const { chromium }=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:844}});
await p.goto('file://'+path.resolve(__dirname,'app-fixed.html'));await p.waitForTimeout(400);
await p.evaluate(()=>{if(!pack.characters.length){pack=presetPack();const pr=pack.objects.find(o=>o.type==='profile'&&o.name==='Техножрец');const ch={id:'v',name:'V',profileId:pr.id,dolls:pack.dolls.map(d=>Core.instDoll(d.id,d))};pack.characters.push(ch);curCharId=ch.id;}page='char';curDoll=0;render();});
await p.waitForTimeout(300);
await p.locator('[data-slot="arm#1"]').first().click();await p.waitForTimeout(500);
const r=await p.evaluate(()=>{
 const win=[...document.querySelectorAll('.win')].pop();const body=win.querySelector('.win-body');
 const prev=win.querySelector('#pick-preview');const inst=win.querySelector('.picker-install');const btn=win.querySelector('#pick-equip');
 const cs=e=>{const c=getComputedStyle(e);return{display:c.display,position:c.position,overflow:c.overflow,height:c.height,maxHeight:c.maxHeight,bottom:c.bottom,flexDir:c.flexDirection};};
 const rr=e=>{const b=e.getBoundingClientRect();return{top:Math.round(b.top),bottom:Math.round(b.bottom),h:Math.round(b.height)};};
 // нарушитель
 const off=[];document.querySelectorAll('#main *,.win *').forEach(el=>{const b=el.getBoundingClientRect();if(!b.width)return;if(b.right>innerWidth+2)off.push({tag:el.tagName,cls:String(el.className),txt:el.textContent.trim().slice(0,30),right:Math.round(b.right),parent:el.parentElement?.className});});
 return{win:rr(win),body:{...rr(body),...cs(body),scrollH:body.scrollHeight,clientH:body.clientHeight},
  prev:{...rr(prev),...cs(prev)},inst:inst?{...rr(inst),...cs(inst)}:null,btn:btn?rr(btn):null,off:off.slice(0,6)};});
console.log(JSON.stringify(r,null,1));
await p.screenshot({path:path.resolve(__dirname,'probe-mobile.png')});await b.close();})();

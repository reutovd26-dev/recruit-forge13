// Проверка патча B: прокрутка, геометрия, наложения.Usage: node verify.js <file> <tag>
const { chromium } = require('playwright');
const path = require('path');
const FILE = 'file://' + path.resolve(__dirname, process.argv[2] || 'app-fixed.html');
const TAG = process.argv[3] || 'after';
const SIZES = [[1920,1080],[1366,768],[1024,768],[768,900],[390,844]];

(async () => {
  const browser = await chromium.launch();
  const out = [];
  for (const [w,h] of SIZES) {
    const ctx = await browser.newContext({ viewport:{width:w,height:h} });
    const page = await ctx.newPage();
    const errs=[]; page.on('pageerror',e=>errs.push(String(e)));
    await page.goto(FILE); await page.waitForTimeout(400);
    const setup = await page.evaluate(() => {
      if (!pack.characters.length) {
        pack = presetPack();
        const prof=pack.objects.find(o=>o.type==='profile'&&o.name==='Техножрец');
        const ch={id:'v',name:'V',profileId:prof.id,dolls:pack.dolls.map(d=>Core.instDoll(d.id,d))};
        pack.characters.push(ch); curCharId=ch.id;
      }
      page='char'; curDoll=0; render();
      return { chars:pack.characters.length, objects:pack.objects.filter(o=>!o.deleted).length, slots:document.querySelectorAll('[data-slot]').length };
    });
    await page.waitForTimeout(350);
    await page.screenshot({path:path.resolve(__dirname,`shot-${TAG}-char-${w}x${h}.png`)});

    await page.locator('[data-slot="arm#1"]').first().click();
    await page.waitForTimeout(450);
    const picker = await page.evaluate(async () => {
      const win=[...document.querySelectorAll('.win')].pop();
      if(!win) return {error:'no window'};
      const list=win.querySelector('#pick-list'), prev=win.querySelector('#pick-preview');
      win.querySelectorAll('details.catalog-group').forEach(d=>d.open=true);
      await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
      const wr=win.getBoundingClientRect(), lr=list.getBoundingClientRect();
      const rows=[...list.querySelectorAll('.pick-row')];
      // прокручиваем к самому низу и проверяем достижимость последней строки
      list.scrollTop=999999;
      await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
      const last=rows[rows.length-1], lb=last?.getBoundingClientRect();
      const btn=win.querySelector('#pick-equip'), bb=btn?.getBoundingClientRect();
      const reachedBottom = list.scrollTop>0 && Math.abs(list.scrollTop+list.clientHeight-list.scrollHeight)<3;
      return {
        rows:rows.length,
        list:{clientH:list.clientHeight,scrollH:list.scrollHeight,scrollTop:Math.round(list.scrollTop),
              scrollable:list.scrollHeight>list.clientHeight+1, reachedBottom},
        lastRowReachable: lb ? (lb.bottom<=lr.bottom+2 && lb.top>=lr.top-2) : false,
        win:{top:Math.round(wr.top),bottom:Math.round(wr.bottom),left:Math.round(wr.left),right:Math.round(wr.right)},
        winInsideViewport: wr.bottom<=innerHeight+1 && wr.right<=innerWidth+1 && wr.top>=-1 && wr.left>=-1,
        button:{bottom:bb?Math.round(bb.bottom):null, top:bb?Math.round(bb.top):null},
        buttonVisible: bb ? (bb.bottom<=innerHeight+1 && bb.top>=0 && bb.bottom<=wr.bottom+1) : false,
        previewScrollable: prev.scrollHeight>prev.clientHeight+1,
        viewport:{w:innerWidth,h:innerHeight}
      };
    });
    await page.screenshot({path:path.resolve(__dirname,`shot-${TAG}-picker-${w}x${h}.png`)});

    // реальная установка предмета после прокрутки к последней строке
    const install = await page.evaluate(async () => {
      const win=[...document.querySelectorAll('.win')].pop();
      const rows=[...win.querySelectorAll('.pick-row:not(.bad)')];
      const target=rows[rows.length-1]; if(!target) return {error:'no rows'};
      const name=target.querySelector('.nm')?.textContent.trim();
      target.click();
      await new Promise(r=>requestAnimationFrame(r));
      const btn=win.querySelector('#pick-equip');
      if(!btn||btn.disabled) return {error:'button disabled', name};
      btn.click();
      await new Promise(r=>setTimeout(r,250));
      const ch=pack.characters.find(c=>c.id===curCharId);
      const node=Core.findSlot(ch.dolls[curDoll],'arm#1').node;
      const equipped=node?.item?pack.objects.find(o=>o.id===node.item.itemId)?.name:null;
      return { picked:name, equipped, ok:!!equipped };
    });
    await page.waitForTimeout(250);

    const layout = await page.evaluate(() => {
      const vw=innerWidth,vh=innerHeight;
      const o={overflowX:document.documentElement.scrollWidth>vw+1,offenders:[],tinyText:[],clipped:[]};
      document.querySelectorAll('#main *,.win *').forEach(el=>{
        const b=el.getBoundingClientRect(); if(!b.width||!b.height)return;
        const cs=getComputedStyle(el);
        if(cs.visibility==='hidden'||cs.display==='none')return;
        if((b.right>vw+2||b.left<-2)&&o.offenders.length<10)
          o.offenders.push({tag:el.tagName,cls:String(el.className).slice(0,40),right:Math.round(b.right),left:Math.round(b.left)});
        const fs=parseFloat(cs.fontSize);
        if(fs<11&&el.children.length===0&&el.textContent.trim()&&o.tinyText.length<10)
          o.tinyText.push({tag:el.tagName,cls:String(el.className).slice(0,30),fs});
      });
      return o;
    });
    const tests = await page.evaluate(()=>{const r=runTests();return{pass:r.pass,total:r.total,fails:r.rows.filter(x=>!x.ok).map(x=>x.name+': '+x.err)};});
    out.push({size:`${w}x${h}`,setup,picker,install,layout,tests,pageErrors:errs});
    await ctx.close();
  }
  await browser.close();
  console.log(JSON.stringify(out,null,1));
})();
// Диагностика НЕИЗМЕНЁННОГО base-original.html. Файл приложения не модифицируется.
const { chromium } = require('playwright');
const path = require('path');

const FILE = 'file://' + path.resolve(__dirname, 'base-original.html');
const SIZES = [[1920,1080],[1366,768],[1024,768],[768,900],[390,844]];

(async () => {
  const browser = await chromium.launch();
  const report = [];
  for (const [w,h] of SIZES) {
    const ctx = await browser.newContext({ viewport:{width:w,height:h}, deviceScaleFactor:1 });
    const page = await ctx.newPage();
    const errs = [];
    page.on('pageerror', e => errs.push(String(e)));
    await page.goto(FILE);
    await page.waitForTimeout(500);

    // Данные пресета подставляем ТОЛЬКО в память страницы (файл не меняем),
    // иначе кукол/персонажей нет и слот открыть нечем.
    const setup = await page.evaluate(() => {
      pack = presetPack();
      const prof = pack.objects.find(o => o.type==='profile' && o.name==='Техножрец');
      const ch = { id:'diagch', name:'Диагностика', profileId:prof.id, dolls:pack.dolls.map(d=>Core.instDoll(d.id,d)) };
      pack.characters.push(ch); curCharId = ch.id; page='char'; curDoll=0; render();
      return { dolls: ch.dolls.length, slots: document.querySelectorAll('[data-slot]').length, objects: pack.objects.filter(o=>!o.deleted).length };
    });
    await page.waitForTimeout(300);
    await page.screenshot({ path: path.resolve(__dirname, `shot-before-char-${w}x${h}.png`), fullPage:false });

    // клик по слоту руки -> окно выбора предмета
    const slotSel = '[data-slot="arm#1"]';
    const has = await page.locator(slotSel).count();
    let picker = null;
    if (has) {
      await page.locator(slotSel).first().click();
      await page.waitForTimeout(500);
      picker = await page.evaluate(() => {
        const win = [...document.querySelectorAll('.win')].pop();
        if (!win) return { error:'окно не открылось' };
        const body = win.querySelector('.win-body');
        const list = win.querySelector('#pick-list');
        const prev = win.querySelector('#pick-preview');
        const btn  = win.querySelector('#pick-equip');
        const r = e => { if(!e) return null; const b=e.getBoundingClientRect(); return {top:Math.round(b.top),bottom:Math.round(b.bottom),left:Math.round(b.left),right:Math.round(b.right),h:Math.round(b.height),w:Math.round(b.width)}; };
        const vh = innerHeight, vw = innerWidth;
        const bb = btn ? btn.getBoundingClientRect() : null;
        return {
          viewport:{vw,vh},
          win:r(win), body:r(body), list:r(list), preview:r(prev), button:r(btn),
          winOverflowBottom: Math.round(win.getBoundingClientRect().bottom - vh),
          winScrollable: body.scrollHeight > body.clientHeight + 1,
          listScrollable: list ? list.scrollHeight > list.clientHeight + 1 : null,
          listClientH: list?.clientHeight, listScrollH: list?.scrollHeight,
          buttonVisibleInViewport: bb ? (bb.bottom <= vh && bb.top >= 0) : false,
          buttonReachableInsideWin: bb ? (bb.bottom <= win.getBoundingClientRect().bottom + 1) : false,
          rows: win.querySelectorAll('[data-pick]').length,
          groups: win.querySelectorAll('details.catalog-group').length,
          groupsOpen: win.querySelectorAll('details.catalog-group[open]').length,
        };
      });
      await page.screenshot({ path: path.resolve(__dirname, `shot-before-picker-${w}x${h}.png`), fullPage:false });

      // пробуем реально прокрутить список колесом и добраться до кнопки
      const scrollTest = await page.evaluate(async () => {
        const win=[...document.querySelectorAll('.win')].pop(); const list=win.querySelector('#pick-list');
        if(!list) return null;
        const before=list.scrollTop;
        list.scrollTop = 99999;
        await new Promise(r=>requestAnimationFrame(r));
        const after=list.scrollTop;
        const maxAfter = list.scrollTop;
        // открыли все группы и проверили снова
        win.querySelectorAll('details.catalog-group').forEach(d=>d.open=true);
        await new Promise(r=>requestAnimationFrame(r));
        list.scrollTop=99999;
        await new Promise(r=>requestAnimationFrame(r));
        const btn=win.querySelector('#pick-equip');
        const bb=btn?.getBoundingClientRect();
        return { before, after, maxAfter, scrollableAfterOpen: list.scrollHeight>list.clientHeight+1,
                 scrollH:list.scrollHeight, clientH:list.clientHeight,
                 buttonBottom: bb?Math.round(bb.bottom):null, viewportH: innerHeight,
                 buttonInViewport: bb ? bb.bottom<=innerHeight && bb.top>=0 : false };
      });
      picker.scrollTest = scrollTest;
      await page.screenshot({ path: path.resolve(__dirname, `shot-before-picker-scrolled-${w}x${h}.png`), fullPage:false });
    }

    // общая проверка вылезания за viewport и наложений панелей
    const layout = await page.evaluate(() => {
      const vw=innerWidth, vh=innerHeight;
      const out={ overflowX: document.documentElement.scrollWidth>vw+1, mainScrollW:0, mainClientW:0, offenders:[], tinyText:0 };
      const m=document.querySelector('#main'); out.mainScrollW=m.scrollWidth; out.mainClientW=m.clientWidth;
      document.querySelectorAll('#main *, .win *').forEach(el=>{
        const b=el.getBoundingClientRect(); if(!b.width||!b.height) return;
        if(b.right>vw+2 || b.left<-2) { if(out.offenders.length<12) out.offenders.push({cls:el.className?.toString().slice(0,40), tag:el.tagName, right:Math.round(b.right), left:Math.round(b.left)}); }
        const fs=parseFloat(getComputedStyle(el).fontSize);
        if(el.textContent.trim() && fs<10 && el.children.length===0) out.tinyText++;
      });
      return out;
    });

    const tests = await page.evaluate(() => { const r=runTests(); return { pass:r.pass, total:r.total, fails:r.rows.filter(x=>!x.ok).map(x=>x.name+': '+x.err) }; });
    report.push({ size:`${w}x${h}`, setup, picker, layout, tests, pageErrors:errs });
    await ctx.close();
  }
  await browser.close();
  console.log(JSON.stringify(report,null,2));
})();
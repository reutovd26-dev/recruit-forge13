const { chromium } = require('playwright');
const path = require('path');
const FILE = 'file://' + path.resolve(__dirname, 'base-original.html');
(async () => {
  const b = await chromium.launch();
  const page = await b.newPage({ viewport:{width:1366,height:768} });
  await page.goto(FILE); await page.waitForTimeout(400);
  await page.evaluate(() => {
    pack = presetPack();
    const prof = pack.objects.find(o=>o.type==='profile'&&o.name==='Техножрец');
    const ch={id:'d',name:'D',profileId:prof.id,dolls:pack.dolls.map(d=>Core.instDoll(d.id,d))};
    pack.characters.push(ch); curCharId=ch.id; page='char'; curDoll=0; render();
  });
  await page.locator('[data-slot="arm#1"]').first().click();
  await page.waitForTimeout(400);
  const info = await page.evaluate(() => {
    const win=[...document.querySelectorAll('.win')].pop();
    const list=win.querySelector('#pick-list');
    win.querySelectorAll('details.catalog-group').forEach(d=>d.open=true);
    const cs=getComputedStyle(list);
    const groups=[...list.querySelectorAll('details.catalog-group')].map(g=>{
      const rows=[...g.querySelectorAll('.pick-row')];
      const last=rows[rows.length-1];
      return { name:g.querySelector('summary').textContent.trim().slice(0,30),
        clientH:g.clientHeight, scrollH:g.scrollHeight, rectH:Math.round(g.getBoundingClientRect().height),
        rows:rows.length, overflow:getComputedStyle(g).overflow, flexShrink:getComputedStyle(g).flexShrink,
        lastRowBottom: last?Math.round(last.getBoundingClientRect().bottom):null,
        lastRowVisibleInList: last ? last.getBoundingClientRect().bottom <= list.getBoundingClientRect().bottom+1 : null,
        firstRowH: rows[0]?Math.round(rows[0].getBoundingClientRect().height):null };
    });
    const listRect=list.getBoundingClientRect();
    return { listStyle:{display:cs.display,maxHeight:cs.maxHeight,overflow:cs.overflow,flexDir:cs.flexDirection,height:cs.height},
      list:{clientH:list.clientHeight,scrollH:list.scrollHeight,rectH:Math.round(listRect.height),bottom:Math.round(listRect.bottom)},
      groups,
      rowsTotal: list.querySelectorAll('.pick-row').length,
      rowsFullyVisible: [...list.querySelectorAll('.pick-row')].filter(r=>{const b=r.getBoundingClientRect();return b.top>=listRect.top-1 && b.bottom<=listRect.bottom+1;}).length,
      bodyScroll:{clientH:win.querySelector('.win-body').clientHeight, scrollH:win.querySelector('.win-body').scrollHeight}
    };
  });
  console.log(JSON.stringify(info,null,2));
  await page.screenshot({path:path.resolve(__dirname,'proof-list-clipped.png')});
  await b.close();
})();
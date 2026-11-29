#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Патч B: прокрутка каталога, геометрия окон WM, жёсткий каркас, порог шрифта 11px.
Все изменения помечены v10. Исходник не трогаем: читаем base-original.html, пишем app-fixed.html."""
import re, io, sys, pathlib

SRC = pathlib.Path(__file__).parent / 'base-original.html'
DST = pathlib.Path(__file__).parent / 'app-fixed.html'
s = SRC.read_text(encoding='utf-8')
orig_len = len(s)
log = []

def sub_once(old, new, label):
    global s
    assert s.count(old) == 1, f'{label}: найдено {s.count(old)} вхождений, ожидалось 1'
    s = s.replace(old, new, 1)
    log.append(label)

# ---------------------------------------------------------------- B3: порог шрифта
# Ничего мельче 11px. Меняем и CSS, и инлайновые стили в JS-шаблонах.
n9  = len(re.findall(r'font-size:\s*9px',  s))
n10 = len(re.findall(r'font-size:\s*10px', s))
s = re.sub(r'font-size:(\s*)9px',  r'font-size:\g<1>11px', s)
s = re.sub(r'font-size:(\s*)10px', r'font-size:\g<1>11px', s)
log.append(f'порог шрифта: 9px→11px ({n9} шт), 10px→11px ({n10} шт)')

# fitSheet не должен опускаться ниже порога читаемости
sub_once("while(el.scrollWidth>available+1 && size>8){ size-=0.5; el.style.fontSize=size+'px'; }",
         "while(el.scrollWidth>available+1 && size>11){ size-=0.5; el.style.fontSize=Math.max(11,size)+'px'; }",
         'fitSheet: нижний порог 8px→11px')

# ---------------------------------------------------------------- B2: геометрия окон WM
sub_once("""    let w = this.wins.get(key);
    if (w) { w.body.innerHTML = html; this.focus(key); this.clamp(w); if (opts.onUpdate) opts.onUpdate(w); return w; }
    const el = document.createElement('div'); el.className = 'win'; el.dataset.key = key;""",
"""    let w = this.wins.get(key);
    if (w) { w.body.innerHTML = html; this.focus(key); this.clamp(w); if (opts.onUpdate) opts.onUpdate(w); return w; }
    const el = document.createElement('div'); el.className = 'win' + (opts.cls ? ' ' + opts.cls : ''); el.dataset.key = key;""",
         'WM.open: поддержка opts.cls')

sub_once("    w = { key, el, body: el.querySelector('.win-body'), titleEl: el.querySelector('.wt-text'), title, min: false, max: false };",
         "    w = { key, el, body: el.querySelector('.win-body'), titleEl: el.querySelector('.wt-text'), title, min: false, max: false, fill: !!opts.fill };",
         'WM.open: флаг fill (окно занимает доступную высоту)')

# ResizeObserver: замер ПОСЛЕ наполнения содержимого — корень бага №2
sub_once("""    this.bar();
    return w;
  },
  clamp(w) {""",
"""    this.bar();
    // v10: содержимое рисуется после open() (draw()), поэтому геометрию
    // пересчитываем по факту изменения контента, а не один раз при открытии.
    if (typeof ResizeObserver !== 'undefined') {
      let pending = false;
      w.ro = new ResizeObserver(() => {
        if (pending) return; pending = true;
        requestAnimationFrame(() => { pending = false; if (this.wins.has(w.key)) this.clamp(w); });
      });
      w.ro.observe(w.body);
    }
    return w;
  },
  clamp(w) {""",
         'WM: ResizeObserver на содержимое окна')

sub_once("""  clamp(w) {
    const el=w.el; const vw=innerWidth, vh=innerHeight;
    let r=el.getBoundingClientRect();
    if(r.width>vw-16){ el.style.width=(vw-16)+'px'; r=el.getBoundingClientRect(); }
    if(!w.min && r.height>vh-16){ el.style.height=(vh-16)+'px'; r=el.getBoundingClientRect(); }
    let x=parseFloat(el.style.left)||0, y=parseFloat(el.style.top)||0;
    x=Math.max(8,Math.min(x,vw-r.width-8)); y=Math.max(8,Math.min(y,vh-r.height-8));
    el.style.left=x+'px'; el.style.top=y+'px';
  },""",
"""  clamp(w) {
    // v10: окно всегда целиком внутри экрана; заголовок не уезжает наверх.
    const el=w.el, vw=innerWidth, vh=innerHeight, pad=8;
    let r=el.getBoundingClientRect();
    const maxW=vw-pad*2;
    if(r.width>maxW){ el.style.width=maxW+'px'; r=el.getBoundingClientRect(); }
    let x=parseFloat(el.style.left)||0, y=parseFloat(el.style.top)||0;
    x=Math.max(pad,Math.min(x,Math.max(pad,vw-r.width-pad)));
    y=Math.max(pad,Math.min(y,Math.max(pad,vh-44)));
    el.style.left=x+'px'; el.style.top=y+'px';
    const availH=Math.max(120, vh-y-pad);
    el.style.maxHeight=availH+'px';
    if(w.min){ el.style.height=''; return; }
    if(w.max) return;
    if(w.fill){ el.style.height=availH+'px'; }
    else if(r.height>availH){ el.style.height=availH+'px'; }
    else if(el.style.height && parseFloat(el.style.height)>availH){ el.style.height=availH+'px'; }
  },""",
         'WM.clamp: реальная доступная высота вместо vh вслепую')

sub_once("  close(key, force=false) { const w = this.wins.get(key); if (!w) return false; if(!force&&w.requestClose&&!w.requestClose())return false; w.el.remove(); this.wins.delete(key); this.bar(); return true; },",
         "  close(key, force=false) { const w = this.wins.get(key); if (!w) return false; if(!force&&w.requestClose&&!w.requestClose())return false; if(w.ro)w.ro.disconnect(); w.el.remove(); this.wins.delete(key); this.bar(); return true; },",
         'WM.close: отключение ResizeObserver')

sub_once("    const w = this.wins.get(key); w.max = !w.max;",
         "    const w = this.wins.get(key); w.max = !w.max; if(!w.max) w.el.style.maxHeight='';",
         'WM.toggleMax: сброс maxHeight при выходе из разворота')

# окна выбора предмета/свойства занимают доступную высоту -> внутренний флекс-скролл
sub_once("""${catalogControls(p,{compat:true,grip:true})}<div class="catalog-result-line"><span id="pick-count"></span><span class="mut">Выбор строки — предпросмотр, установка — кнопкой справа</span></div><div class="picker-layout ${p.density==='compact'?'compact':''}"><div class="picker-list" id="pick-list"></div><div class="picker-preview" id="pick-preview"></div></div>`,{width:980});""",
"""${catalogControls(p,{compat:true,grip:true})}<div class="catalog-result-line"><span id="pick-count"></span><span class="mut">Выбор строки — предпросмотр, установка — кнопкой справа</span></div><div class="picker-layout ${p.density==='compact'?'compact':''}"><div class="picker-list" id="pick-list"></div><div class="picker-preview" id="pick-preview"></div></div>`,{width:980,fill:true,cls:'picker-win'});""",
         'openSlotPicker: окно с фиксированной геометрией')

sub_once("""<div class="picker-layout"><div id="tp-list" class="picker-list"></div><div id="tp-preview" class="picker-preview"></div></div>`,{width:900});""",
"""<div class="picker-layout"><div id="tp-list" class="picker-list"></div><div id="tp-preview" class="picker-preview"></div></div>`,{width:900,fill:true,cls:'picker-win'});""",
         'openTraitPicker: окно с фиксированной геометрией')

# ---------------------------------------------------------------- B3: жёсткий каркас панелей
sub_once("function scheduleFit(){\n  requestAnimationFrame(()=>{\n    const sheet=document.querySelector('#datasheet'); fitSheet(sheet);",
"""/* v10: высота колонок персонажа считается от реального места на экране,
   а не от vh — шапка, тулбар и подсказки имеют переменную высоту. */
function fitShell(){
  const main=document.querySelector('#main'), lay=document.querySelector('.charlay');
  if(!main) return;
  if(!lay){ document.documentElement.style.removeProperty('--panel-h'); return; }
  if(innerWidth<1101){ document.documentElement.style.removeProperty('--panel-h'); return; }
  const avail=Math.floor(main.getBoundingClientRect().bottom - lay.getBoundingClientRect().top - 14);
  document.documentElement.style.setProperty('--panel-h', Math.max(260, avail)+'px');
}
function scheduleFit(){
  requestAnimationFrame(()=>{
    fitShell();
    const sheet=document.querySelector('#datasheet'); fitSheet(sheet);""",
         'fitShell: расчёт высоты колонок от реального viewport')

sub_once("addEventListener('resize', () => WM.reflow());",
         "addEventListener('resize', () => { WM.reflow(); fitShell(); });",
         'resize: пересчёт каркаса')

# ---------------------------------------------------------------- CSS v10
CSS = """
/* ============================================================
   v10: прокрутка каталогов, геометрия окон, жёсткий каркас
   ============================================================ */
/* Причина бага: .picker-list был flex-колонкой, дочерние details
   сжимались (flex-shrink:1) вместо переполнения, а .catalog-group
   имел overflow:hidden -> строки обрезались, скроллбар не появлялся. */
.picker-list{display:block;flex:none}
.picker-list>.catalog-group,.picker-list>.pick-row,.picker-list>.empty{flex:none}
.catalog-group{overflow:visible}
.catalog-group>summary{border-radius:6px}
.catalog-group[open]>summary{border-radius:6px 6px 0 0}

/* Окно выбора: фиксированная высота -> внутренний флекс-скролл */
.win.picker-win .win-body{display:flex;flex-direction:column;overflow:hidden;min-height:0}
.win.picker-win .win-body>.hintbox,
.win.picker-win .win-body>.catalog-controls,
.win.picker-win .win-body>.catalog-result-line,
.win.picker-win .win-body>.catalog-view,
.win.picker-win .win-body>.trait-catalog-controls{flex:none}
.win.picker-win .picker-layout{flex:1;min-height:0;grid-template-rows:minmax(0,1fr);align-items:stretch}
.win.picker-win .picker-list,
.win.picker-win .picker-preview{max-height:none;min-height:0;height:100%;overflow:auto;overscroll-behavior:contain}
.win.picker-win .picker-preview{display:flex;flex-direction:column}
.win.picker-win .picker-install{position:sticky;bottom:0;margin-top:auto;background:var(--s2);
  padding:8px 0 2px;border-top:1px solid var(--bd);z-index:2}
.win.picker-win .picker-install button{width:100%}

/* Полосы прокрутки видны всегда там, где есть переполнение */
.picker-list,.picker-preview,.win-body,#slots,#pal,.palette-list,.table-wrap,#main{
  scrollbar-width:thin;scrollbar-color:var(--bd) transparent}
.picker-list::-webkit-scrollbar,.picker-preview::-webkit-scrollbar,.win-body::-webkit-scrollbar,
#slots::-webkit-scrollbar,#pal::-webkit-scrollbar,.palette-list::-webkit-scrollbar,
.table-wrap::-webkit-scrollbar,#main::-webkit-scrollbar{width:10px;height:10px}
.picker-list::-webkit-scrollbar-thumb,.picker-preview::-webkit-scrollbar-thumb,
.win-body::-webkit-scrollbar-thumb,#slots::-webkit-scrollbar-thumb,#pal::-webkit-scrollbar-thumb,
.palette-list::-webkit-scrollbar-thumb,.table-wrap::-webkit-scrollbar-thumb,#main::-webkit-scrollbar-thumb{
  background:var(--bd);border-radius:6px;border:2px solid var(--s1)}
.picker-list::-webkit-scrollbar-thumb:hover,.picker-preview::-webkit-scrollbar-thumb:hover,
.win-body::-webkit-scrollbar-thumb:hover,#main::-webkit-scrollbar-thumb:hover{background:var(--acc)}
.picker-list::-webkit-scrollbar-track,.picker-preview::-webkit-scrollbar-track,
.win-body::-webkit-scrollbar-track,#main::-webkit-scrollbar-track{background:transparent}

/* Жёсткий каркас: на широком экране каждая колонка — своя зона прокрутки */
@media(min-width:1101px){
  .charlay{align-items:stretch}
  .charlay>.card{max-height:var(--panel-h,calc(100dvh - 190px));overflow:auto;min-height:0;
    overscroll-behavior:contain;scrollbar-width:thin;scrollbar-color:var(--bd) transparent}
  .charlay>.card::-webkit-scrollbar{width:10px}
  .charlay>.card::-webkit-scrollbar-thumb{background:var(--bd);border-radius:6px;border:2px solid var(--s1)}
  .charlay>.card::-webkit-scrollbar-thumb:hover{background:var(--acc)}
  #pal,.palette-list{max-height:none}
}
/* Узкий экран: одна зона прокрутки на окно, кнопка установки закреплена */
@media(max-width:760px){
  .win.picker-win .win-body{display:block;overflow:auto}
  .win.picker-win .picker-layout{display:block}
  .win.picker-win .picker-list,
  .win.picker-win .picker-preview{height:auto;max-height:none;overflow:visible}
  .win.picker-win .picker-preview{margin-top:10px}
  .win.picker-win .picker-install{position:sticky;bottom:0}
}
/* Ничего не вылезает за границу экрана */
#main{overflow-x:hidden}
.charlay>.card,.win-body{overflow-wrap:anywhere}
.armor-table{min-width:0}
.table-wrap>table{min-width:min(520px,100%)}
@media(max-width:600px){.table-wrap>table{min-width:min(460px,100%)}}
"""
sub_once('\n</style>', CSS + '\n</style>', 'CSS v10: прокрутка, окна, каркас, скроллбары')

DST.write_text(s, encoding='utf-8')
print('\n'.join('  ✓ ' + x for x in log))
print(f'\n{SRC.name}: {orig_len} байт → {DST.name}: {len(s)} байт (+{len(s)-orig_len})')
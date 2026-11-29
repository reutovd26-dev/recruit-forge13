#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Патч B2: кнопка установки вынесена в закреплённый футер окна (видна всегда),
вкладки листа переносятся на узком экране вместо горизонтального вылезания."""
import pathlib
F = pathlib.Path(__file__).parent / 'app-fixed.html'
s = F.read_text(encoding='utf-8'); n0=len(s); log=[]
def sub_once(old,new,label):
    global s
    assert s.count(old)==1, f'{label}: {s.count(old)} вхождений'
    s=s.replace(old,new,1); log.append(label)

# 1. Футер установки — прямой потомок .win-body, вне области прокрутки списка
sub_once("""<div class="picker-layout ${p.density==='compact'?'compact':''}"><div class="picker-list" id="pick-list"></div><div class="picker-preview" id="pick-preview"></div></div>`,{width:980,fill:true,cls:'picker-win'});""",
"""<div class="picker-layout ${p.density==='compact'?'compact':''}"><div class="picker-list" id="pick-list"></div><div class="picker-preview" id="pick-preview"></div></div><div class="picker-install" id="pick-install-bar"></div>`,{width:980,fill:true,cls:'picker-win'});""",
     'слот-пикер: футер установки вынесен из превью')

sub_once("""<div class="warnbox">${esc(v.why)}</div>`}<div class="picker-install"><button class="pri sm" id="pick-equip" ${v.ok?'':'disabled'}>${replace?'Заменить предмет':'Установить предмет'}</button></div>`;
    q('#pick-equip').onclick=()=>doPick(selected);""",
"""<div class="warnbox">${esc(v.why)}</div>`}`;
    const bar=q('#pick-install-bar');
    if(bar){bar.innerHTML=`<button class="pri sm" id="pick-equip" ${v.ok?'':'disabled'}>${replace?'Заменить предмет':'Установить предмет'}</button><span class="mut pick-install-name">${esc(o.name)}</span>`;
      bar.querySelector('#pick-equip').onclick=()=>doPick(selected);}""",
     'слот-пикер: кнопка рендерится в футере')

sub_once("""    const o=byId(selected);if(!o){q('#pick-preview').innerHTML='<div class="empty">Выберите предмет, чтобы увидеть эффекты и новые слоты.</div>';return;}""",
"""    const o=byId(selected);if(!o){q('#pick-preview').innerHTML='<div class="empty">Выберите предмет, чтобы увидеть эффекты и новые слоты.</div>';const b0=q('#pick-install-bar');if(b0)b0.innerHTML='<span class="mut">Предмет не выбран</span>';return;}""",
     'слот-пикер: пустое состояние футера')

# 2. То же для окна свойств куклы
sub_once("""<div class="picker-layout"><div id="tp-list" class="picker-list"></div><div id="tp-preview" class="picker-preview"></div></div>`,{width:900,fill:true,cls:'picker-win'});""",
"""<div class="picker-layout"><div id="tp-list" class="picker-list"></div><div id="tp-preview" class="picker-preview"></div></div><div class="picker-install" id="tp-install-bar"></div>`,{width:900,fill:true,cls:'picker-win'});""",
     'пикер свойств: футер добавлен')

sub_once("""<button class="pri sm" id="tp-add" ${exists?'disabled':''}>${exists?'Уже на табличке':'+ Добавить на куклу'}</button>`;""",
"""`;
    const tpBar=q('#tp-install-bar');
    if(tpBar)tpBar.innerHTML=`<button class="pri sm" id="tp-add" ${exists?'disabled':''}>${exists?'Уже на табличке':'+ Добавить на куклу'}</button><span class="mut pick-install-name">${esc(x.name)}</span>`;""",
     'пикер свойств: кнопка перенесена в футер')

# 3. CSS: футер вне прокрутки + перенос вкладок на узком экране
CSS = """
/* v10b: футер установки — вне области прокрутки, виден на любом размере */
.win.picker-win .picker-install{flex:none;position:sticky;bottom:0;display:flex;gap:8px;
  align-items:center;flex-wrap:wrap;margin:0;padding:8px 0 2px;background:var(--s2);
  border-top:1px solid var(--bd);z-index:3}
.win.picker-win .picker-install button{width:auto;flex:none}
.win.picker-win .picker-install .pick-install-name{min-width:0;overflow-wrap:anywhere;font-size:11px}
.win.picker-win .picker-preview .picker-install{display:none}
@media(max-width:760px){
  .win.picker-win .win-body{display:flex;flex-direction:column;overflow:auto}
  .win.picker-win .picker-layout{display:block;flex:none}
  .win.picker-win .picker-install{position:sticky;bottom:0;margin-top:8px}
  .win.picker-win .picker-install button{flex:1 1 160px}
}
/* Вкладки листа переносятся, а не вылезают за экран */
@media(max-width:760px){
  .sheet-tabs{flex-wrap:wrap;overflow-x:visible}
  .sheet-tabs button{flex:0 1 auto}
}
"""
sub_once('\n</style>', CSS+'\n</style>', 'CSS v10b: футер и перенос вкладов')
F.write_text(s,encoding='utf-8')
print('\n'.join('  ✓ '+x for x in log)); print(f'\n+{len(s)-n0} байт')
import {COLORS,PRESETS,initial,edit,toggle,invert,undo,view,ink} from './model.mjs?v=477c9c613d2f8d91dbefe443e3c6e1eabf4eaa51b08387177a2b38e742341172';
const $=s=>document.querySelector(s),menu=$('[data-menu]'),nav=$('[data-nav]');menu.hidden=false;menu.addEventListener('click',()=>{const open=menu.getAttribute('aria-expanded')!=='true';menu.setAttribute('aria-expanded',String(open));nav.dataset.open=String(open)});document.addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.dataset.open==='true'){menu.setAttribute('aria-expanded','false');nav.dataset.open='false';menu.focus()}});
const bench=$('[data-bench]');
if(bench){
 let state=initial();const q=new URLSearchParams(location.search);if(q.has('draft')){const preset=edit(state,'draft',q.get('draft'));state={...preset,history:[]}}
 const fields=['draft','warp','weft','repeat'],inputs=fields.map(key=>$('#'+key)),buttons=[...document.querySelectorAll('[data-cell]')],groups=[...document.querySelectorAll('[data-crossing]')],svg=$('[data-proof-svg]'),status=$('[data-status]'),undoButton=$('[data-undo]');
 const name=id=>COLORS.find(c=>c.id===id).title;
 function render(){
  const m=view(state);for(const [i,key] of fields.entries()){if(key==='repeat')inputs[i].checked=state[key];else inputs[i].value=state[key]}
  svg.setAttribute('viewBox','0 0 '+m.size*60+' '+m.size*60);
  for(const [i,button] of buttons.entries()){const on=state.cells[i];button.setAttribute('aria-pressed',String(on));button.setAttribute('aria-label','Row '+(Math.floor(i/6)+1)+', column '+(i%6+1)+': '+(on?'Warp above':'Weft above'));button.textContent=on?'W':'F';button.dataset.top=on?'warp':'weft'}
  for(const group of groups){const row=Number(group.dataset.row),col=Number(group.dataset.col),active=row<m.size&&col<m.size,source=(row%6)*6+col%6,top=state.cells[source],w=group.querySelector('[data-warp-band]'),f=group.querySelector('[data-weft-band]');group.dataset.active=String(active);group.dataset.top=top?'warp':'weft';w.setAttribute('fill',ink(state.warp));f.setAttribute('fill',ink(state.weft));if(top)group.append(f,w);else group.append(w,f)}
  for(const [key,value] of Object.entries({warp:m.warp,weft:m.weft,visible:m.visible,undo:state.history.length}))$('.receipts strong[data-metric-'+key+']').textContent=String(value);
  undoButton.disabled=!state.history.length;$('.receipts strong[data-metric-repeat]').textContent=state.repeat?'2 × 2 copies':'One draft';
  $('[data-summary]').textContent=PRESETS.find(p=>p.id===state.draft).title+' · warp '+name(state.warp)+' · weft '+name(state.weft)+' · 36 editable crossings. '+(state.repeat?'Four identical graphic copies.':'One graphic draft.');
 }
 function update(next,message){state=next;render();status.textContent=message}
 for(const [i,key] of fields.entries())inputs[i].addEventListener('input',()=>update(edit(state,key,key==='repeat'?inputs[i].checked:inputs[i].value),'Draft setting changed.'));
 for(const [i,b] of buttons.entries())b.addEventListener('click',()=>update(toggle(state,i),'Crossing at row '+(Math.floor(i/6)+1)+', column '+(i%6+1)+' changed.'));
 $('[data-invert]').addEventListener('click',()=>update(invert(state),'Every crossing inverted.'));undoButton.addEventListener('click',()=>update(undo(state),'Last edit undone.'));$('[data-reset]').addEventListener('click',()=>update(initial(),'Original draft restored; undo cleared.'));
 render();bench.hidden=false;
}

export const COLORS=Object.freeze([{id:'ink',title:'Ink',hex:'#30413B'},{id:'terra',title:'Terracotta',hex:'#AA4E35'},{id:'sage',title:'Weathered sage',hex:'#74836A'},{id:'ochre',title:'Ochre',hex:'#BC9454'}].map(Object.freeze));
export const PRESETS=Object.freeze([{id:'diagonal',title:'Diagonal register'},{id:'alternate',title:'Alternating field'},{id:'blocks',title:'Four quiet blocks'},{id:'border',title:'Selvedge of a drawing'}].map(Object.freeze));
const known=id=>COLORS.some(c=>c.id===id);
export function pattern(id){if(!PRESETS.some(p=>p.id===id))return null;return Array.from({length:36},(_,i)=>{const r=Math.floor(i/6),c=i%6;if(id==='diagonal')return (r+c)%3!==0;if(id==='alternate')return (r+c)%2===0;if(id==='blocks')return (r<3)===(c<3);return r===0||r===5||c===0||c===5})}
export function initial(){return {draft:'diagonal',cells:pattern('diagonal'),warp:'ink',weft:'terra',repeat:false,history:[]}}
const snapshot=s=>({draft:s.draft,cells:[...s.cells],warp:s.warp,weft:s.weft,repeat:s.repeat});
function commit(s,next){const current=snapshot(s);if(next.draft===current.draft&&next.warp===current.warp&&next.weft===current.weft&&next.repeat===current.repeat&&next.cells.every((v,i)=>v===current.cells[i]))return s;return {...next,history:[...s.history,current].slice(-24)}}
export function edit(s,key,v){const n=snapshot(s);if(key==='draft'){const cells=pattern(v);if(!cells)return s;n.draft=v;n.cells=cells}else if(key==='warp'||key==='weft'){if(!known(v))return s;n[key]=v}else if(key==='repeat')n.repeat=!!v;else return s;return commit(s,n)}
export function toggle(s,index){if(!Number.isInteger(index)||index<0||index>=36)return s;const n=snapshot(s);n.cells[index]=!n.cells[index];return commit(s,n)}
export function invert(s){const n=snapshot(s);n.cells=n.cells.map(v=>!v);return commit(s,n)}
export function undo(s){if(!s.history.length)return s;const n=s.history.at(-1);return {...n,cells:[...n.cells],history:s.history.slice(0,-1)}}
export function view(s){const size=s.repeat?12:6,warp=s.cells.filter(Boolean).length,crossings=Array.from({length:size*size},(_,i)=>{const row=Math.floor(i/size),col=i%size,source=(row%6)*6+col%6;return {row,col,source,warpTop:s.cells[source]}});return {size,warp,weft:36-warp,crossings,visible:size*size}}
export const ink=id=>COLORS.find(c=>c.id===id).hex;

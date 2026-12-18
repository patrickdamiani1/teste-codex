const $=id=>document.getElementById(id);

/* ---------- utilitários de desenho ---------- */
const rnd=seed=>{let s=seed;return()=>(s=s*16807%2147483647)/2147483647};
let gid=0;
const grad=(a,b,vert=true)=>{const id='g'+(++gid);return{id,def:`<linearGradient id="${id}" x1="0" y1="0" x2="${vert?0:1}" y2="${vert?1:0}"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient>`}};
const sky=(a,b)=>{const g=grad(a,b);return`<defs>${g.def}</defs><rect width="1600" height="900" fill="url(#${g.id})"/>`};
const stars=(n,seed,cls='tw',maxY=560)=>{const r=rnd(seed);let o='';for(let i=0;i<n;i++){o+=`<circle cx="${r()*1600|0}" cy="${r()*maxY|0}" r="${(r()*2+.6).toFixed(1)}" fill="#fff" class="${cls}" style="animation-delay:${(r()*3).toFixed(2)}s"/>`}return o};
const birds=(n,seed,y,col='#1b2a2c')=>{const r=rnd(seed);let o='';for(let i=0;i<n;i++){const x=r()*400,yy=y+r()*120,s=.6+r()*.8;o+=`<path d="M${x},${yy} q${10*s},${-10*s} ${20*s},0 q${10*s},${-10*s} ${20*s},0" stroke="${col}" stroke-width="3" fill="none" stroke-linecap="round"/>`}return`<g class="fly">${o}</g>`};

function skyline(seed,y0,col,o={}){
  const r=rnd(seed);let out='',x=-30,i=0;
  const hmin=o.hmin??160,hmax=o.hmax??420;
  while(x<1630){
    const w=70+r()*120,h=hmin+r()*(hmax-hmin),t=y0-h,bc=o.pal?o.pal[r()*o.pal.length|0]:col;
    if(o.broken&&r()<.7){
      out+=`<path d="M${x},${y0}V${t+r()*50}L${x+w*.3},${t}L${x+w*.5},${t+40+r()*80}L${x+w*.75},${t+15}L${x+w},${t+50+r()*90}V${y0}Z" fill="${bc}"/>`;
    }else{
      out+=`<rect x="${x}" y="${t}" width="${w}" height="${h}" fill="${bc}"/>`;
      if(r()<.35)out+=`<rect x="${x+w*.4}" y="${t-30}" width="${w*.2}" height="30" fill="${bc}"/><rect x="${x+w*.5-1.5}" y="${t-70}" width="3" height="40" fill="${bc}"/>`;
    }
    if(o.pal)out+=`<rect x="${x}" y="${t}" width="${w}" height="10" fill="#000" opacity=".12"/>`;
    if(o.light)out+=`<rect x="${x}" y="${t}" width="5" height="${h}" fill="${o.light}"/>`;
    if(o.lit){
      for(let yy=t+22;yy<y0-30;yy+=34)for(let xx=x+12;xx<x+w-16;xx+=26){
        if(r()<o.lit)out+=`<rect x="${xx|0}" y="${yy|0}" width="12" height="18" fill="${o.win}" ${o.off?`class="off" style="animation-delay:${(r()*6).toFixed(2)}s"`:''}/>`;
      }
    }
    if(o.vines){
      const vx=x+10+r()*(w-20);
      out+=`<path class="grow" style="animation-delay:${(r()*2).toFixed(1)}s" d="M${vx},${y0} q-14,-${h*.2} 0,-${h*.4} t0,-${h*.35}" stroke="${o.vines}" stroke-width="9" fill="none" stroke-linecap="round"/>`;
    }
    x+=w+r()*14;i++;
  }
  return out;
}
const PF=['#f6c1b0','#f8dca0','#b4e2d6','#f5b8cf','#cbc2f2','#a9d4f5'],PN=['#ef6f4c','#f4b43a','#2fa596','#e0527f','#6f63d6','#3f8fd8','#f08c3a'],PNn=['#2b2466','#3a2a78','#1f3366','#4a2a6e','#26407a'];
const sun=(x,y,r,c='#ffe27a')=>`<g class="spin" style="transform-origin:${x}px ${y}px">${Array.from({length:12},(_,k)=>`<rect x="${x-5}" y="${y-r*1.8}" width="10" height="${r*.45}" rx="5" fill="${c}" opacity=".75" transform="rotate(${k*30} ${x} ${y})"/>`).join('')}</g><circle cx="${x}" cy="${y}" r="${r*1.3}" fill="${c}" opacity=".25"/><circle cx="${x}" cy="${y}" r="${r}" fill="${c}"/><circle cx="${x-r*.3}" cy="${y-r*.3}" r="${r*.35}" fill="#fff" opacity=".35"/>`;
const clouds=(seed,n,y0,y1,c='#ffffff',sh='#dceaf6')=>{const r=rnd(seed);let o='';for(let k=0;k<n;k++){const y=y0+r()*(y1-y0),s=.5+r()*.8,d=(60+r()*60)|0;o+=`<g class="cloud" style="animation-duration:${d}s;animation-delay:-${(r()*d).toFixed(1)}s"><g transform="translate(0,${y|0}) scale(${s.toFixed(2)})"><ellipse cx="4" cy="16" rx="122" ry="30" fill="${sh}"/><circle cx="-55" cy="-6" r="44" fill="${c}"/><circle cx="5" cy="-30" r="62" fill="${c}"/><circle cx="68" cy="-4" r="42" fill="${c}"/><ellipse cx="0" cy="6" rx="118" ry="30" fill="${c}"/></g></g>`}return o};
const flock=(seed,n,y0,y1,c='#2a3440')=>{const r=rnd(seed);let o='';for(let k=0;k<n;k++){const y=y0+r()*(y1-y0),s=.6+r()*.7,d=(16+r()*14)|0;o+=`<g class="fly" style="animation-duration:${d}s;animation-delay:-${(r()*d).toFixed(1)}s"><g transform="translate(0,${y|0}) scale(${s.toFixed(2)})"><path class="flap" style="animation-delay:-${r().toFixed(2)}s" d="M-30,-4 Q-16,-20 0,0 Q16,-20 30,-4" stroke="${c}" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g></g>`}return o};
const flowers=(seed,y,n,h=30)=>{const r=rnd(seed),C=['#ff5d8f','#ffd23f','#ff8a3d','#b07cff','#ffffff','#4fc3f7'];let o='';for(let k=0;k<n;k++){const x=r()*1600|0,c=C[r()*C.length|0],yy=y+(r()*24|0),s=.7+r()*.7;o+=`<g transform="translate(${x},${yy}) scale(${s.toFixed(2)})"><g class="grow" style="animation-delay:${(r()*2).toFixed(1)}s"><path d="M0,0 V-${h}" stroke="#3f9a3f" stroke-width="4"/>${[0,72,144,216,288].map(a=>`<circle cx="${(Math.cos(a*Math.PI/180)*9).toFixed(1)}" cy="${(-h+Math.sin(a*Math.PI/180)*9).toFixed(1)}" r="7" fill="${c}"/>`).join('')}<circle cx="0" cy="-${h}" r="5" fill="#ffcf3f"/></g></g>`}return o};
const butterflies=(seed,n,x0,x1,y0,y1)=>{const r=rnd(seed),C=['#ff5d8f','#ffd23f','#4fc3f7','#b07cff','#ff8a3d'];let o='';for(let k=0;k<n;k++){const x=x0+r()*(x1-x0),y=y0+r()*(y1-y0),c=C[r()*C.length|0];o+=`<g transform="translate(${x|0},${y|0})"><g class="bob" style="animation-delay:-${(r()*4).toFixed(1)}s"><g class="flutter"><path d="M0,0 C-20,-24 -30,4 0,3 M0,0 C20,-24 30,4 0,3" fill="${c}"/><path d="M0,0 C-14,10 -16,22 0,6 M0,0 C14,10 16,22 0,6" fill="${c}" opacity=".8"/></g><rect x="-1.5" y="-8" width="3" height="16" rx="1.5" fill="#2a2a2a"/></g></g>`}return o};
const fireflies=(seed,n,y0,y1)=>{const r=rnd(seed);let o='';for(let k=0;k<n;k++){o+=`<g transform="translate(${r()*1600|0},${(y0+r()*(y1-y0))|0})"><g class="bob" style="animation-delay:-${(r()*4).toFixed(1)}s"><circle r="10" fill="#e4ff7a" opacity=".25" class="tw" style="animation-delay:-${(r()*3).toFixed(1)}s"/><circle r="3.5" fill="#f4ffb0"/></g></g>`}return o};
const fish=(seed,n)=>{const r=rnd(seed),C=['#ffd23f','#ff8a3d','#ff5d8f','#4fc3f7','#b07cff'];let o='';for(let k=0;k<n;k++){const y=380+r()*320,s=.5+r()*.6,c=C[r()*C.length|0],d=(14+r()*12)|0;o+=`<g class="fly" style="animation-duration:${d}s;animation-delay:-${(r()*d).toFixed(1)}s"><g transform="translate(0,${y|0}) scale(${s.toFixed(2)})"><path d="M0,0 q40,-30 90,0 q-50,30 -90,0z M0,0 l-26,-18 v36z" fill="${c}"/><circle cx="70" cy="-4" r="4" fill="#06202c"/><path d="M40,-14 q6,14 0,28" stroke="#fff" stroke-width="3" fill="none" opacity=".5"/></g></g>`}return o};
const deer=(x,y,s,c)=>`<g transform="translate(${x},${y}) scale(${s})" fill="${c}" stroke="${c}"><ellipse cx="0" cy="-70" rx="44" ry="18" stroke="none"/><path d="M34,-80 L52,-120 L66,-118 L50,-76Z" stroke="none"/><ellipse cx="64" cy="-122" rx="14" ry="9" stroke="none"/><path d="M58,-130 l-6,-26 m3,12 l-12,-8 M66,-130 l8,-24 m-3,10 l12,-8" stroke-width="3" fill="none"/><path d="M-34,-60 v60 M-22,-60 v60 M24,-60 v60 M34,-60 v60" stroke-width="6" fill="none"/></g>`;
function tree(x,y,h,dark,light){return`<g class="grow"><rect x="${x-h*.04}" y="${y-h*.55}" width="${h*.08}" height="${h*.55}" fill="#3b2a1d"/><circle cx="${x}" cy="${y-h*.72}" r="${h*.26}" fill="${dark}"/><circle cx="${x-h*.18}" cy="${y-h*.55}" r="${h*.2}" fill="${dark}"/><circle cx="${x+h*.18}" cy="${y-h*.58}" r="${h*.2}" fill="${dark}"/><circle cx="${x-h*.06}" cy="${y-h*.8}" r="${h*.14}" fill="${light}"/></g>`}
const tufts=(seed,y,col,n=40)=>{const r=rnd(seed);let o='';for(let i=0;i<n;i++){const x=r()*1600,h=20+r()*50;o+=`<path class="grow" style="animation-delay:${(r()*2.5).toFixed(1)}s" d="M${x},${y} q-6,-${h*.6} -14,-${h} M${x},${y} q2,-${h*.7} 6,-${h*1.1} M${x},${y} q8,-${h*.5} 18,-${h*.8}" stroke="${col}" stroke-width="4" fill="none" stroke-linecap="round"/>`}return o};

/* ---------- cenas ---------- */
const sea=(y,a,b,seed=1)=>{const g=grad(a,b);let w='';for(let k=0;k<6;k++){const yy=y+20+k*k*9;w+=`<path d="M0,${yy} q40,-8 80,0 t80,0 t80,0 t80,0 t80,0 t80,0 t80,0 t80,0 t80,0 t80,0 t80,0 t80,0 t80,0 t80,0 t80,0 t80,0 t80,0 t80,0 t80,0 t80,0" stroke="#fff" stroke-opacity="${.18-k*.02}" stroke-width="3" fill="none" class="bob" style="animation-delay:${k*.4}s"/>`}return`<defs>${g.def}</defs><rect y="${y}" width="1600" height="${900-y}" fill="url(#${g.id})"/>${w}`};
const moon=(x,y,r,c='#f1ecd8')=>`<circle cx="${x}" cy="${y}" r="${r*1.9}" fill="${c}" opacity=".08"/><circle cx="${x}" cy="${y}" r="${r*1.35}" fill="${c}" opacity=".1"/><circle cx="${x}" cy="${y}" r="${r}" fill="${c}"/><circle cx="${x-r*.3}" cy="${y-r*.2}" r="${r*.18}" fill="#d6cfb8"/><circle cx="${x+r*.25}" cy="${y+r*.3}" r="${r*.13}" fill="#d6cfb8"/><circle cx="${x+r*.35}" cy="${y-r*.35}" r="${r*.09}" fill="#d6cfb8"/>`;
const beach=(y,c,c2)=>`<path d="M0,${y} Q500,${y-30} 900,${y+10} T1600,${y-10} V900 H0Z" fill="${c}"/><path d="M0,${y+60} Q600,${y+30} 1600,${y+70} V900 H0Z" fill="${c2}"/>`;
const earth=(x,y,r,id)=>{const e=grad('#5fb6d9','#123a6a');return`<defs>${e.def}</defs><circle cx="${x}" cy="${y}" r="${r}" fill="url(#${e.id})"/><path d="M${x-r*.5},${y-r*.55} q${r*.25},-${r*.18} ${r*.5},0 q${r*.15},${r*.2} -${r*.05},${r*.38} q-${r*.25},${r*.05} -${r*.38},-${r*.12}z M${x+r*.05},${y+r*.15} q${r*.28},-${r*.12} ${r*.48},${r*.08} q${r*.04},${r*.24} -${r*.24},${r*.32} q-${r*.2},-${r*.08} -${r*.24},-${r*.4}z" fill="#4f9a5a"/><path d="M${x},${y-r} a${r},${r} 0 0 1 0,${2*r} a${r*.8},${r} 0 0 0 0,-${2*r}z" fill="#000" opacity=".35"/>`};


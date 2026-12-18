/* ---------- elenco ---------- */
const shade=(h,f,t=[20,34,60])=>{const n=parseInt(h.slice(1),16),c=[n>>16,n>>8&255,n&255];return'#'+c.map((v,k)=>Math.round(v*f+t[k]*(1-f)).toString(16).padStart(2,'0')).join('')};
const CAST={
 leo:{skin:'#c98a62',hair:'curly',hc:'#2a1a14',top:'hoodie',tc:'#e8673c',bottom:'pants',bc:'#2f4a6b',shoe:'#f2efe8',bag:'#5a4632',iris:'#5a3a1a'},
 velho:{skin:'#c08260',hair:'curly',hc:'#e9e5dd',beard:'#e9e5dd',glasses:1,top:'hoodie',tc:'#c45a3a',bottom:'pants',bc:'#3a4a5b',shoe:'#d8d2c4',iris:'#5a3a1a'},
 bia:{skin:'#f1c9a5',hair:'long',hc:'#8a4f22',top:'tee',tc:'#2fa596',bottom:'shorts',bc:'#3a4a8a',shoe:'#ffd23f',iris:'#3a7a5a',lips:'#c8505a'},
 davi:{skin:'#6e4430',hair:'short',hc:'#141010',glasses:1,top:'shirt',tc:'#f4b43a',bottom:'pants',bc:'#4a3a2a',shoe:'#f2efe8',iris:'#2a1a10'},
 cida:{skin:'#e0a982',hair:'bun',hc:'#bdb8b0',top:'dress',tc:'#e0527f',apron:'#fff8ec',shoe:'#7a4a3a',iris:'#4a2a1a',lips:'#b8404a'},
 tico:{skin:'#b5784f',hair:'spiky',hc:'#2a1a10',cap:'#e8473c',top:'tee',tc:'#4fc3f7',stripes:'#ffffff',bottom:'shorts',bc:'#5a4a3a',shoe:'#ff5d8f',iris:'#3a2a1a',kid:1},
 raimundo:{skin:'#a8683f',hair:'bald',hc:'#9a948a',hat:'#e8c26a',mustache:'#6a6058',top:'shirt',tc:'#3f8fd8',bottom:'pants',bc:'#e3d6b8',shoe:'#5a3a2a',iris:'#3a2a1a'},
 mae:{skin:'#b87a52',hair:'long',hc:'#1a1210',top:'tee',tc:'#ff8a3d',bottom:'pants',bc:'#5a4a8a',shoe:'#f2efe8',iris:'#3a2a1a',lips:'#b8404a'},
 lucia:{skin:'#8a5a3c',hair:'afro',hc:'#1a1210',glasses:1,top:'blazer',tc:'#6f63d6',bottom:'pants',bc:'#2a2a3a',shoe:'#1a1a1a',iris:'#2a1a10',lips:'#a8404a'}
};
let chN=0;
/* hero(x,y,escala,{who,cast,pose:'stand'|'back'|'sit',mood:'happy'|'sad'|'wow',light,rim,flip,walk:{dx,dur,delay},astro}) */
function hero(x,y,s,o={}){
  const id=o.who||'leo',C0=CAST[o.cast||id]||CAST.leo,f=o.light??1,c={};
  for(const k in C0)c[k]=typeof C0[k]==='string'&&C0[k][0]==='#'&&f<1?shade(C0[k],f):C0[k];
  const kid=!!C0.kid,pose=o.pose||'stand',back=pose==='back',sit=pose==='sit',mood=o.mood||'happy';
  const dk=h=>shade(h,.78,[0,0,0]),skD=shade(c.skin,.82,[70,25,10]);
  const rim=o.rim?` stroke="${o.rim}" stroke-width="1.5" stroke-opacity=".8"`:'';
  const W=o.walk,flip=o.flip??(W&&W.dx<0),n=++chN,blink=(n*1.37%4).toFixed(2);
  const sleeveLong=['hoodie','shirt','blazer'].includes(c.top)||o.astro;
  const topC=o.astro?'#f2f2f2':c.tc,botC=o.astro?'#e6e6e6':c.bc;
  /* perna: grupo com pivô no quadril */
  const leg=(hx,cls,shadeIt)=>{const col=b=>shadeIt?dk(b):b;
    let g=`<path d="M${hx-8},-112 L${hx+8},-112 L${hx+6},-56 L${hx+5},-10 L${hx-5},-10 L${hx-6},-56Z" fill="${col(c.bottom==='pants'||o.astro?botC:c.skin)}"${rim}/>`;
    if(!o.astro&&c.bottom==='shorts')g+=`<path d="M${hx-9},-114 L${hx+9},-114 L${hx+8},-74 L${hx-8},-74Z" fill="${col(c.bc)}"/>`;
    g+=`<path d="M${hx-7},-11 L${hx+6},-11 Q${hx+17},-10 ${hx+18},-2 L${hx+18},1 L${hx-8},1Z" fill="${col(o.astro?'#d0d0d0':c.shoe)}"/><path d="M${hx-8},0 H${hx+18}" stroke="#2a2a2a" stroke-width="2.5"/>`;
    return`<g class="lg ${cls}">${g}</g>`};
  /* braço: grupo com pivô no ombro */
  const arm=(sx,cls,shadeIt)=>{const col=b=>shadeIt?dk(b):b;
    let g=`<path d="M${sx-6},-179 L${sx+6},-179 L${sx+6},-142 L${sx+5},-108 L${sx-4},-108 L${sx-6},-142Z" fill="${col(c.skin)}"/>`;
    const sl=sleeveLong?-110:(c.top==='dress'?-160:-150);
    g+=`<path d="M${sx-7},-181 L${sx+7},-181 L${sx+7},${sl} L${sx-6},${sl}Z" fill="${col(topC)}"${rim}/>`;
    if(sleeveLong)g+=`<rect x="${sx-6}" y="-114" width="12" height="6" rx="2" fill="${col(dk(topC))}"/>`;
    g+=`<ellipse cx="${sx+1}" cy="-101" rx="5.5" ry="7" fill="${col(o.astro?'#d8d8d8':c.skin)}"/>`;
    return`<g class="am ${cls}">${g}</g>`};
  let b='';
  /* cabelo de trás */
  const hairBack=()=>c.hair==='long'?`<path d="M-17,-212 Q-21,-233 0,-230 Q19,-229 17,-212 L20,-166 Q0,-156 -21,-166Z" fill="${c.hc}"/>`
    :c.hair==='afro'?`<circle cx="-2" cy="-214" r="27" fill="${c.hc}"/>`:'';
  if(!sit){b+=leg(-7,'lgB',1)+arm(-21,'amB',1)}
  b+=hairBack();
  if(c.bag&&!o.astro)b+=back?`<rect x="-24" y="-176" width="48" height="58" rx="13" fill="${c.bag}"/>`:`<rect x="-30" y="-172" width="9" height="46" rx="4" fill="${c.bag}"/>`;
  if(o.astro)b+=`<rect x="-30" y="-178" width="60" height="70" rx="12" fill="#bdbdbd"/>`;
  if(sit){
    b+=`<path d="M-58,-4 Q-62,-36 -30,-44 L30,-44 Q62,-36 58,-4 Q0,10 -58,-4Z" fill="${c.bottom==='pants'?c.bc:c.skin}"${rim}/>`+
       (c.bottom==='shorts'?`<path d="M-30,-44 L30,-44 Q40,-40 40,-26 L-40,-26 Q-40,-40 -30,-44Z" fill="${c.bc}"/>`:'')+
       `<ellipse cx="-50" cy="-6" rx="13" ry="7" fill="${c.shoe}"/><ellipse cx="50" cy="-6" rx="13" ry="7" fill="${c.shoe}"/>`;
  }else b+=leg(7,'lgF',0);
  /* tronco */
  const oy=sit?66:0;
  b+=`<g transform="translate(0,${oy})">`;
  if(c.top==='dress'&&!o.astro)b+=`<path d="M-21,-112 L21,-112 L33,-52 Q0,-46 -33,-52Z" fill="${c.tc}"${rim}/>`;
  b+=`<path d="M-23,-181 Q0,-187 23,-181 Q26,-150 21,-108 Q0,-102 -21,-108 Q-26,-150 -23,-181Z" fill="${topC}"${rim}/>`;
  b+=`<path d="M8,-184 Q20,-183 23,-181 Q26,-150 21,-108 Q14,-105 10,-105Z" fill="#000" opacity=".12"/>`;
  if(o.astro)b+=`<rect x="-12" y="-160" width="24" height="18" rx="3" fill="#4fc3f7"/><circle cx="-5" cy="-151" r="2.5" fill="#ff5d5d"/><circle cx="4" cy="-151" r="2.5" fill="#ffd23f"/>`;
  else if(c.top==='hoodie')b+=back?`<path d="M-17,-186 Q0,-198 17,-186 Q12,-164 0,-162 Q-12,-164 -17,-186Z" fill="${dk(c.tc)}"/>`
      :`<path d="M-15,-185 Q0,-196 15,-185 Q0,-177 -15,-185Z" fill="${dk(c.tc)}"/><path d="M-14,-128 L14,-128 L17,-112 L-17,-112Z" fill="${dk(c.tc)}"/><path d="M-5,-180 L-6,-158 M5,-180 L6,-158" stroke="#f2efe8" stroke-width="2" stroke-linecap="round"/>`;
  else if(c.top==='tee'){b+=back?'':`<path d="M-8,-184 Q0,-174 8,-184Z" fill="${c.skin}"/>`;if(c.stripes)b+=[-164,-148,-132,-116].map(y=>`<rect x="-23" y="${y}" width="46" height="5" fill="${c.stripes}" opacity=".8"/>`).join('')}
  else if(c.top==='shirt'&&!back)b+=`<path d="M-9,-185 L0,-174 L9,-185 L4,-170 L0,-174 L-4,-170Z" fill="#fffaf0"/><path d="M0,-172 V-110" stroke="${dk(c.tc)}" stroke-width="1.5"/>`+[-160,-145,-130].map(y=>`<circle cx="0" cy="${y}" r="1.8" fill="#fffaf0"/>`).join('');
  else if(c.top==='blazer'&&!back)b+=`<path d="M-8,-185 L0,-150 L8,-185Z" fill="#fffaf0"/><path d="M-10,-184 L-2,-148 L-16,-170Z M10,-184 L2,-148 L16,-170Z" fill="${dk(c.tc)}"/>`;
  else if(c.top==='dress'&&!back)b+=`<path d="M-8,-184 Q0,-176 8,-184Z" fill="${c.skin}"/>`;
  if(c.apron&&!back)b+=`<path d="M-16,-150 L16,-150 L20,-62 Q0,-58 -20,-62Z" fill="${c.apron}"/><rect x="-8" y="-112" width="16" height="12" rx="3" fill="${shade(c.apron,.9,[0,0,0])}"/>`;
  b+=`<rect x="-5" y="-193" width="10" height="14" fill="${skD}"/>`;
  /* cabeça */
  let h=`<ellipse cx="0" cy="-208" rx="15.5" ry="18.5" fill="${c.skin}"${rim}/><path d="M2,-226 A15.5,18.5 0 0 1 2,-190 A12,18 0 0 0 2,-226Z" fill="#000" opacity=".07"/>`;
  h+=`<ellipse cx="-10" cy="-206" rx="3.6" ry="5" fill="${skD}"/>`;
  const hf={
    curly:`<path d="M-16,-208 Q-18,-229 0,-229 Q17,-229 16,-214 Q8,-221 -2,-219 Q-10,-215 -16,-208Z" fill="${c.hc}"/>`+[[-13,-220,7],[-4,-227,8],[7,-226,7.5],[14,-218,6],[-16,-211,6],[-9,-229,6]].map(([a,bb,r])=>`<circle cx="${a}" cy="${bb}" r="${r}" fill="${c.hc}"/>`).join(''),
    short:`<path d="M-16,-205 Q-17,-229 1,-229 Q16,-228 16,-214 Q10,-221 0,-221 Q-9,-218 -13,-207Z" fill="${c.hc}"/>`,
    long:`<path d="M-16,-204 Q-15,-231 4,-229 Q18,-227 16,-210 Q10,-222 -2,-220 Q-10,-215 -16,-204Z" fill="${c.hc}"/>`,
    bun:`<circle cx="-6" cy="-231" r="9" fill="${c.hc}"/><path d="M-16,-205 Q-17,-229 1,-229 Q16,-228 16,-214 Q10,-221 0,-221 Q-9,-218 -13,-207Z" fill="${c.hc}"/>`,
    spiky:`<path d="M-16,-208 L-15,-224 L-9,-220 L-5,-232 L1,-223 L7,-231 L10,-221 L17,-224 L16,-211 Q8,-220 -4,-218Z" fill="${c.hc}"/>`,
    bald:`<path d="M-16,-212 Q-18,-198 -12,-194 L-9,-208Z" fill="${c.hc}"/>`,
    afro:`<path d="M-16,-206 Q-14,-226 2,-226 Q15,-225 16,-212 Q8,-220 -2,-219Z" fill="${c.hc}"/>`
  };
  if(back){h+=c.hair==='bald'?`<ellipse cx="0" cy="-212" rx="15" ry="14" fill="${c.skin}"/>`:`<path d="M-17,-210 Q-20,-232 0,-232 Q20,-232 17,-210 Q14,-194 0,-192 Q-14,-194 -17,-210Z" fill="${c.hc}"/>`+(c.hair==='curly'?[[-12,-226],[0,-232],[12,-226],[-16,-214],[16,-214]].map(([a,bb])=>`<circle cx="${a}" cy="${bb}" r="7.5" fill="${c.hc}"/>`).join(''):'')}
  else{
    h+=hf[c.hair]||'';
    const sad=mood==='sad',wow=mood==='wow';
    h+=`<path d="M-7,${wow?-219:-216} q3,-2.5 6,0 M4,${wow?-220:-217} q4,${sad?1:-2.5} 8,${sad?2:0}" stroke="${c.hair==='bald'?c.hc:shade(c.hc,.8,[0,0,0])}" stroke-width="2.2" fill="none" stroke-linecap="round"/>`;
    h+=`<g class="eyes" style="animation-delay:-${blink}s"><ellipse cx="-2.5" cy="-209" rx="2.8" ry="2.6" fill="#fff"/><ellipse cx="8" cy="-209" rx="3.4" ry="2.9" fill="#fff"/><circle cx="-1.8" cy="-209" r="1.8" fill="${c.iris}"/><circle cx="8.8" cy="-209" r="2.1" fill="${c.iris}"/><circle cx="-1.6" cy="-209" r=".9" fill="#111"/><circle cx="9" cy="-209" r="1.05" fill="#111"/><circle cx="9.6" cy="-209.8" r=".6" fill="#fff"/></g>`;
    h+=`<path d="M13.5,-207 Q18,-201 13.5,-199.5" stroke="${skD}" stroke-width="1.8" fill="${c.skin}" stroke-linecap="round"/>`;
    h+=`<ellipse cx="11" cy="-200" rx="3.4" ry="1.8" fill="#e86a5a" opacity=".28"/>`;
    h+=`<path class="smile" d="${sad?'M3,-193 Q7,-196.5 11,-193':wow?'M5,-195 a2.4,2.8 0 1 0 4.8,0 a2.4,2.8 0 1 0 -4.8,0':'M2.5,-196 Q7,-191 11.5,-196'}" stroke="#7a2a1e" stroke-width="2" fill="${wow?'#5a1a14':'none'}" stroke-linecap="round"/>`;
    if(c.lips&&!wow)h+=`<path d="M4,-194.5 Q7,-192.5 10,-194.5" stroke="${c.lips}" stroke-width="1.6" fill="none" stroke-linecap="round" class="smile"/>`;
    h+=`<ellipse class="mouth" cx="7" cy="-195" rx="3.8" ry="3" fill="#5a1a14"/>`;
    if(c.mustache)h+=`<path d="M1,-199 Q7,-203 14,-199 Q7,-196 1,-199Z" fill="${c.mustache}"/>`;
    if(c.beard)h+=`<path d="M-12,-204 Q-12,-186 2,-186 Q14,-186 15,-200 Q11,-190 5,-191 Q-2,-188 -9,-200Z" fill="${c.beard}"/>`;
    if(c.glasses)h+=`<g fill="none" stroke="#2a2a2a" stroke-width="1.6"><circle cx="-2.5" cy="-209" r="4.6"/><circle cx="8.5" cy="-209" r="5.2"/><path d="M2,-209.5 H3.4 M-7,-210 L-11,-212"/></g>`;
  }
  if(c.cap)h+=`<path d="M-16,-214 Q-15,-232 2,-232 Q17,-231 16,-214Z" fill="${c.cap}"/>${back?'':`<path d="M14,-216 Q26,-216 28,-212 L15,-211Z" fill="${dk(c.cap)}"/>`}`;
  if(c.hat)h+=`<ellipse cx="0" cy="-222" rx="30" ry="6" fill="${c.hat}"/><path d="M-15,-222 Q-14,-242 0,-242 Q14,-242 15,-222Z" fill="${c.hat}"/><rect x="-15" y="-227" width="30" height="5" fill="#c9563c"/>`;
  if(o.astro)h+=`<circle cx="2" cy="-210" r="27" fill="#bfe8ff" opacity=".28" stroke="#ffffff" stroke-width="3"/><path d="M-12,-228 a22,22 0 0 1 20,-6" stroke="#fff" stroke-width="3" fill="none" opacity=".8"/>`;
  b+=`<g class="hd">${h}</g>`;
  b+=arm(21,'amF',0);
  b+=`</g>`;
  const k=kid?.72:1,sx=s*k*(flip?-1:1),sy=s*k;
  let g=`<g transform="translate(${x},${y}) scale(${sx.toFixed(3)},${sy.toFixed(3)})"><ellipse cx="0" cy="0" rx="${sit?62:40}" ry="7" fill="#000" opacity=".22"/><g class="bodyb" style="animation-delay:-${blink}s">${b}</g></g>`;
  const walkCls=W?' walking':'';
  if(W){const st=.55,nn=Math.max(2,Math.round(W.dur/st));g=`<g class="walkx" style="--dx:${W.dx}px;--wd:${W.delay||0}s;--wt:${W.dur}s;--n:${nn}">${g}</g>`}
  return`<g class="ch ch-${id}${walkCls}${o.cls?' '+o.cls:''}">${g}</g>`;
}

/* ---------- bichos falantes ---------- */
function pet(x,y,s,o={}){ /* cachorro caramelo */
  const c=o.c||'#d9a050',w='#fff4e2',dk=shade(c,.75,[0,0,0]),W=o.walk,flip=o.flip??(W&&W.dx<0);
  const legs=[[-26,1],[-14,0],[16,1],[28,0]].map(([lx,bk],i)=>`<g class="lg ${i%2?'lgF':'lgB'}"><rect x="${lx-4}" y="-32" width="9" height="32" rx="4" fill="${bk?dk:c}"/><ellipse cx="${lx+2}" cy="-1" rx="7" ry="4" fill="${bk?dk:w}"/></g>`).join('');
  let b=legs+`<path class="wag" d="M-34,-40 Q-52,-52 -50,-72" stroke="${c}" stroke-width="8" fill="none" stroke-linecap="round"/>`+
    `<ellipse cx="0" cy="-40" rx="40" ry="19" fill="${c}"/><ellipse cx="10" cy="-32" rx="22" ry="10" fill="${w}"/>`+
    `<g class="hd"><ellipse cx="38" cy="-62" rx="20" ry="18" fill="${c}"/><ellipse cx="54" cy="-56" rx="11" ry="8" fill="${w}"/><ellipse cx="62" cy="-59" rx="4.5" ry="3.5" fill="#2a1a10"/>`+
    `<path d="M24,-74 Q16,-60 24,-48 Q32,-60 30,-74Z" fill="${dk}"/><circle cx="44" cy="-67" r="3.2" fill="#1a1210"/><circle cx="45" cy="-68" r="1" fill="#fff"/>`+
    `<path class="smile" d="M50,-50 Q56,-46 60,-50" stroke="#5a2a1a" stroke-width="2" fill="none"/><ellipse class="mouth" cx="56" cy="-49" rx="4" ry="3" fill="#c84a5a"/>`+
    (o.bow?`<path d="M22,-50 l-8,-6 v12z M22,-50 l8,-6 v12z" fill="${o.bow}"/>`:'')+`</g>`;
  if(o.sleep)b=`<ellipse cx="0" cy="-16" rx="44" ry="16" fill="${c}"/><ellipse cx="34" cy="-20" rx="18" ry="14" fill="${c}"/><path d="M28,-22 q6,3 12,0" stroke="#1a1210" stroke-width="2" fill="none"/><path d="M20,-30 Q14,-20 22,-12" fill="${dk}"/><g class="hd"><text x="50" y="-50" font-family="Inter" font-weight="700" font-size="22" fill="#fff" class="bob">z z</text></g>`;
  let g=`<g transform="translate(${x},${y}) scale(${s*(flip?-1:1)},${s})"><ellipse cx="0" cy="1" rx="46" ry="6" fill="#000" opacity=".2"/><g class="bodyb">${b}</g></g>`;
  if(W){const nn=Math.max(2,Math.round(W.dur/.35));g=`<g class="walkx" style="--dx:${W.dx}px;--wd:${W.delay||0}s;--wt:${W.dur}s;--n:${nn}">${g}</g>`}
  return`<g class="ch ch-${o.who||'pipoca'}${W?' walking trot':''}">${g}</g>`;
}
const pigeon=(x,y,s)=>`<g class="ch ch-pombo"><g transform="translate(${x},${y}) scale(${s})"><g class="bodyb"><path d="M-30,-10 Q-50,-14 -58,-4 Q-40,-2 -30,-4Z" fill="#7a8090"/><ellipse cx="0" cy="-16" rx="30" ry="18" fill="#9aa0b0"/><path d="M-20,-20 Q0,-34 20,-18 Q0,-12 -20,-20Z" fill="#7a8090"/><rect x="-6" y="-2" width="3" height="10" fill="#e86a5a"/><rect x="4" y="-2" width="3" height="10" fill="#e86a5a"/>`+
  `<g class="hd"><circle cx="26" cy="-34" r="12" fill="#8a90a0"/><path d="M20,-26 Q28,-18 36,-26" fill="#5fae8a"/><circle cx="30" cy="-37" r="2.6" fill="#ff8a3d"/><circle cx="30" cy="-37" r="1.2" fill="#111"/><path class="smile" d="M37,-34 L46,-31 L37,-29Z" fill="#e8c26a"/><path class="mouth" d="M37,-34 L47,-36 L37,-29 L46,-26Z" fill="#e8c26a"/></g></g></g></g>`;
const owl=(x,y,s)=>`<g class="ch ch-coruja"><g transform="translate(${x},${y}) scale(${s})"><g class="bodyb"><ellipse cx="0" cy="0" rx="36" ry="46" fill="#8a6240"/><ellipse cx="0" cy="10" rx="24" ry="30" fill="#d9b48a"/>${[0,1,2].map(k=>`<path d="M-12,${2+k*12} q4,5 8,0 M4,${2+k*12} q4,5 8,0" stroke="#8a6240" stroke-width="2" fill="none"/>`).join('')}`+
  `<g class="hd"><path d="M-30,-36 l8,-18 l10,14Z M30,-36 l-8,-18 l-10,14Z" fill="#8a6240"/><circle cx="-13" cy="-22" r="12" fill="#fff6d8"/><circle cx="13" cy="-22" r="12" fill="#fff6d8"/><g class="eyes"><circle cx="-13" cy="-22" r="7" fill="#ffb21f"/><circle cx="13" cy="-22" r="7" fill="#ffb21f"/><circle cx="-12" cy="-22" r="3.5" fill="#111"/><circle cx="14" cy="-22" r="3.5" fill="#111"/></g><path class="smile" d="M-4,-12 L0,-4 L4,-12Z" fill="#e8a23a"/><path class="mouth" d="M-5,-12 L0,-2 L5,-12 L0,-8Z" fill="#e8a23a"/></g></g></g></g>`;
const bat=(x,y,s)=>`<g class="ch ch-morcego"><g transform="translate(${x},${y}) scale(${s})"><g class="bodyb"><path d="M0,-6 V-30" stroke="#2a1a3a" stroke-width="3"/><g transform="rotate(180)"><path d="M0,0 Q-20,-14 -46,-4 Q-36,4 -30,14 Q-22,6 -14,14 Q-8,6 0,10 Q8,6 14,14 Q22,6 30,14 Q36,4 46,-4 Q20,-14 0,0Z" fill="#4a2f6a"/><ellipse cx="0" cy="4" rx="12" ry="16" fill="#5a3a7a"/></g>`+
  `<g class="hd"><circle cx="0" cy="22" r="11" fill="#5a3a7a"/><path d="M-9,28 l-4,10 l8,-6Z M9,28 l4,10 l-8,-6Z" fill="#5a3a7a"/><circle cx="-4" cy="20" r="2.4" fill="#ffe07a"/><circle cx="4" cy="20" r="2.4" fill="#ffe07a"/><path class="smile" d="M-4,14 Q0,11 4,14" stroke="#fff" stroke-width="1.6" fill="none"/><ellipse class="mouth" cx="0" cy="14" rx="3" ry="2" fill="#2a0a1a"/></g></g></g></g>`;
const octopus=(x,y,s)=>`<g class="ch ch-polvo"><g transform="translate(${x},${y}) scale(${s})"><g class="bodyb">${[-42,-26,-10,6,22,38].map((a,k)=>`<path class="sway" style="animation-delay:-${k*.3}s" d="M${a*.6},-20 Q${a},20 ${a*1.3},40 Q${a*1.4},52 ${a*1.1},50" stroke="#ff7a6a" stroke-width="12" fill="none" stroke-linecap="round"/>`).join('')}`+
  `<g class="hd"><ellipse cx="0" cy="-46" rx="40" ry="38" fill="#ff7a6a"/><ellipse cx="-12" cy="-62" rx="10" ry="6" fill="#ffb0a0" opacity=".7"/><g class="eyes"><ellipse cx="-12" cy="-40" rx="7" ry="8" fill="#fff"/><ellipse cx="12" cy="-40" rx="7" ry="8" fill="#fff"/><circle cx="-10" cy="-39" r="3.5" fill="#111"/><circle cx="14" cy="-39" r="3.5" fill="#111"/></g><path class="smile" d="M-8,-24 Q0,-18 8,-24" stroke="#8a2a2a" stroke-width="2.5" fill="none"/><ellipse class="mouth" cx="0" cy="-23" rx="5" ry="3.5" fill="#6a1a1a"/></g></g></g></g>`;
const fishChar=(x,y,s)=>`<g class="ch ch-peixe"><g class="walkx" style="--dx:260px;--wd:0s;--wt:14s;--n:2"><g transform="translate(${x},${y}) scale(${s})"><g class="bodyb"><path d="M0,0 q40,-34 90,0 q-50,34 -90,0z" fill="#2fa596"/><path d="M0,0 l-26,-20 v40z" fill="#2fa596" class="wag"/><path d="M40,-16 q6,16 0,32" stroke="#fff" stroke-width="3" fill="none" opacity=".5"/>`+
  `<g class="hd"><circle cx="66" cy="-6" r="6" fill="#fff"/><circle cx="68" cy="-6" r="3" fill="#06202c"/><path class="smile" d="M78,6 q5,3 9,-1" stroke="#06202c" stroke-width="2" fill="none"/><ellipse class="mouth" cx="83" cy="5" rx="3.5" ry="3" fill="#06202c"/></g></g></g></g></g>`;
const radio=(x,y,s)=>`<g class="ch ch-radio"><g transform="translate(${x},${y}) scale(${s})"><g class="bodyb"><rect x="0" y="-70" width="130" height="70" rx="10" fill="#2f9c8f"/><circle cx="34" cy="-35" r="20" fill="#1c4a52"/>${[0,1,2].map(k=>`<circle cx="34" cy="-35" r="${6+k*5}" fill="none" stroke="#2f9c8f" stroke-width="1.5"/>`).join('')}<rect x="66" y="-52" width="50" height="10" rx="4" fill="#bfefe6"/><circle cx="80" cy="-20" r="7" fill="#ffd23f"/><circle cx="104" cy="-20" r="7" fill="#ff6b4a"/><path d="M110,-70 L150,-170" stroke="#9adbd0" stroke-width="5"/><g class="hd"><circle cx="150" cy="-170" r="6" fill="#ffd23f"/><rect class="mouth" x="66" y="-52" width="50" height="10" rx="4" fill="#ffd23f"/></g></g></g></g>`;
const cart=(x,y,s,W)=>{let g=`<g transform="translate(${x},${y}) scale(${s})"><path d="M0,-90 L20,-90 L34,-30 L120,-30 L132,-80 L26,-80" stroke="#9aa4b0" stroke-width="6" fill="#dfe6ee" fill-opacity=".5" stroke-linejoin="round"/><path d="M40,-80 V-30 M60,-80 V-30 M80,-80 V-30 M100,-80 V-30" stroke="#9aa4b0" stroke-width="3"/><rect x="44" y="-100" width="24" height="28" rx="4" fill="#ff5d8f"/><rect x="72" y="-108" width="18" height="36" rx="4" fill="#ffd23f"/><circle cx="96" cy="-90" r="13" fill="#ff8a3d"/><circle cx="44" cy="-10" r="9" fill="#3a3a3a"/><circle cx="112" cy="-10" r="9" fill="#3a3a3a"/></g>`;if(W)g=`<g class="walkx" style="--dx:${W.dx}px;--wd:${W.delay||0}s;--wt:${W.dur}s;--n:2">${g}</g>`;return g};
const icecart=(x,y,s)=>`<g transform="translate(${x},${y}) scale(${s})"><rect x="0" y="-110" width="150" height="80" rx="12" fill="#fff8ec"/><rect x="0" y="-110" width="150" height="22" rx="10" fill="#4fc3f7"/><text x="75" y="-60" text-anchor="middle" font-family="Archivo Black" font-size="22" fill="#e0527f">PICOLÉ</text><path d="M75,-110 V-190" stroke="#888" stroke-width="5"/><path d="M5,-190 Q75,-240 145,-190Z" fill="#ff5d8f"/><path d="M50,-190 Q75,-236 100,-190Z" fill="#ffd23f"/><circle cx="30" cy="-20" r="16" fill="#3a3a3a"/><circle cx="120" cy="-20" r="16" fill="#3a3a3a"/></g>`;

/* Lua com rosto: moonFace(x,y,r,{sleepy}) */
const moonFace=(x,y,r,o={})=>`<g class="ch ch-lua"><g transform="translate(${x},${y})"><g class="bodyb"><circle r="${r*1.8}" fill="#fff6c8" opacity=".10"/><circle r="${r*1.35}" fill="#fff6c8" opacity=".14"/><g class="hd"><circle r="${r}" fill="#fff3c4"/><circle cx="${-r*.45}" cy="${-r*.5}" r="${r*.13}" fill="#efe0a8"/><circle cx="${r*.55}" cy="${r*.45}" r="${r*.1}" fill="#efe0a8"/>`+
 (o.sleepy?`<path d="M${-r*.5},${-r*.08} q${r*.18},${r*.14} ${r*.36},0 M${r*.14},${-r*.08} q${r*.18},${r*.14} ${r*.36},0" stroke="#5a4a2a" stroke-width="${r*.06}" fill="none" stroke-linecap="round"/>`:
 `<g class="eyes"><circle cx="${-r*.32}" cy="${-r*.1}" r="${r*.1}" fill="#3a2a1a"/><circle cx="${r*.32}" cy="${-r*.1}" r="${r*.1}" fill="#3a2a1a"/><circle cx="${-r*.29}" cy="${-r*.14}" r="${r*.035}" fill="#fff"/><circle cx="${r*.35}" cy="${-r*.14}" r="${r*.035}" fill="#fff"/></g>`)+
 `<circle cx="${-r*.55}" cy="${r*.22}" r="${r*.13}" fill="#ffb3a1" opacity=".7"/><circle cx="${r*.55}" cy="${r*.22}" r="${r*.13}" fill="#ffb3a1" opacity=".7"/>`+
 `<path class="smile" d="M${-r*.28},${r*.22} q${r*.28},${r*.26} ${r*.56},0" stroke="#5a3a1a" stroke-width="${r*.06}" fill="none" stroke-linecap="round"/><ellipse class="mouth" cx="0" cy="${r*.32}" rx="${r*.14}" ry="${r*.12}" fill="#8a3a2a"/></g></g></g></g>`;

/* Nuvem com rosto: cloudFace(x,y,s,{c}) */
const cloudFace=(x,y,s,o={})=>{const c=o.c||'#ffc4dc',d=o.d||'#f59ac0';return`<g class="ch ch-nuvem"><g transform="translate(${x},${y}) scale(${s})"><g class="bodyb"><g class="hd"><ellipse cx="0" cy="38" rx="150" ry="22" fill="${d}" opacity=".5"/><circle cx="-90" cy="10" r="56" fill="${c}"/><circle cx="-20" cy="-30" r="78" fill="${c}"/><circle cx="70" cy="-10" r="66" fill="${c}"/><circle cx="120" cy="20" r="44" fill="${c}"/><rect x="-140" y="0" width="280" height="56" rx="28" fill="${c}"/><circle cx="-40" cy="-60" r="22" fill="#fff" opacity=".45"/>`+
 `<g class="eyes"><circle cx="-34" cy="0" r="11" fill="#3a2a3a"/><circle cx="34" cy="0" r="11" fill="#3a2a3a"/><circle cx="-31" cy="-4" r="4" fill="#fff"/><circle cx="37" cy="-4" r="4" fill="#fff"/></g><circle cx="-62" cy="24" r="13" fill="#ff7aa8" opacity=".6"/><circle cx="62" cy="24" r="13" fill="#ff7aa8" opacity=".6"/>`+
 `<path class="smile" d="M-22,22 q22,22 44,0" stroke="#3a2a3a" stroke-width="5" fill="none" stroke-linecap="round"/><ellipse class="mouth" cx="0" cy="30" rx="13" ry="11" fill="#8a2a4a"/></g></g></g></g>`};

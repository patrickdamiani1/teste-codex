/* sorvetes */
const SAB=['#ff8fb8','#fff3d6','#7a4a2a','#9be07a','#ffd23f','#b07cff','#7fd3ff'];
const scoop=(x,y,s,c,o={})=>`<g transform="translate(${x},${y}) scale(${s})">`+(o.cone===false?'':`<path d="M-22,0 L0,58 L22,0Z" fill="#e0a860"/><path d="M-16,8 L12,8 M-10,22 L8,22 M-14,4 L6,40 M14,4 L-4,40" stroke="#b87a3a" stroke-width="2.5"/>`)+
 `<circle cx="0" cy="-12" r="26" fill="${c}"/><path d="M-26,-6 q8,10 14,0 q8,12 14,0 q8,10 14,0 q6,8 10,0" fill="${c}"/><circle cx="-9" cy="-22" r="7" fill="#fff" opacity=".5"/>`+(o.cherry?`<circle cx="4" cy="-42" r="8" fill="#e8273c"/><path d="M4,-48 q4,-12 12,-14" stroke="#4a7a2a" stroke-width="2.5" fill="none"/>`:'')+`</g>`;
const rain=(seed,n,s=1,cone=true)=>{const r=rnd(seed);let o='';for(let k=0;k<n;k++){const x=r()*1600|0,y=-60-r()*300|0;o+=`<g class="fall" style="--t:${(3+r()*3).toFixed(1)}s;--d:-${(r()*6).toFixed(1)}s">${scoop(x,y,s*(.7+r()*.6),SAB[r()*SAB.length|0],{cone:cone&&r()<.6,cherry:r()<.3})}</g>`}return o};
const sprinkles=(seed,n,y0,y1)=>{const r=rnd(seed),C=['#ff5d8f','#ffd23f','#4fc3f7','#9be07a','#b07cff'];let o='';for(let k=0;k<n;k++)o+=`<rect x="${r()*1600|0}" y="${y0+r()*(y1-y0)|0}" width="14" height="5" rx="2.5" fill="${C[k%5]}" transform="rotate(${r()*180|0} ${r()*1600|0} ${y0})"/>`;return o};
const rainbow=(x,y,r)=>`<g opacity=".85">`+['#ff5d5d','#ff9f3d','#ffd23f','#7bd389','#4fc3f7','#8a7cff'].map((c,k)=>`<path d="M${x-r+k*22},${y} A${r-k*22},${r-k*22} 0 0 1 ${x+r-k*22},${y}" stroke="${c}" stroke-width="22" fill="none"/>`).join('')+`</g>`;
const park=(seed,g='#7fc86a')=>`<path d="M0,690 Q400,640 800,680 T1600,660 V900 H0Z" fill="#a6dd8a"/><rect y="740" width="1600" height="160" fill="${g}"/>`+tree(120,760,300,'#3fae55','#86d870')+tree(1480,770,320,'#2f9a45','#7ad06a')+tufts(seed,742,'#4f9a3f',30)+flowers(seed,760,22,24);
const PIP=(x,y,s,o={})=>pet(x,y,s,{who:'pipoca',c:'#e2a050',bow:'#ff5d8f',...o});
const ART=[
()=>sky('#4fb8f2','#fff1c2')+sun(1300,190,95,'#ffd23f')+clouds(301,5,60,280)+flock(301,5,100,300)+`<g class="cam">`+park(301)+
  `<g transform="translate(1180,760)"><rect x="0" y="-150" width="12" height="150" fill="#8a6a4a"/><circle cx="6" cy="-160" r="18" fill="#ffd23f"/></g>`+
  hero(560,860,1.2,{who:'leo',walk:{dx:160,dur:4}})+hero(900,866,1.15,{who:'bia',flip:1})+PIP(420,872,.95,{walk:{dx:160,dur:4}})+`</g>`,

()=>sky('#4fb8f2','#ffe2ec')+sun(1420,150,70,'#ffd23f')+clouds(302,4,60,260)+`<g class="bob">`+cloudFace(760,230,1.05)+`</g>`+`<g class="cam">`+park(302)+
  hero(500,860,1.2,{who:'leo',mood:'wow'})+hero(1040,866,1.15,{who:'bia',mood:'wow',flip:1})+PIP(760,880,1)+`</g>`,

()=>sky('#7fc8f6','#ffd6e6')+`<g class="bob">`+cloudFace(800,150,1)+`</g>`+rain(303,34,1.2)+`<g class="cam">`+park(303)+sprinkles(303,60,760,880)+
  hero(380,860,1.15,{who:'bia',mood:'wow'})+hero(780,872,1.1,{who:'tico'})+hero(1150,866,1.15,{who:'leo',mood:'wow',flip:1})+PIP(580,884,.95)+`</g>`,

()=>sky('#7fc8f6','#ffe8c8')+rain(304,22,1)+`<g class="cam">`+park(304,'#86cc72')+icecart(1180,860,1.1)+
  `<g transform="translate(640,430)"><rect x="-4" y="60" width="8" height="180" fill="#5a4a3a"/><path d="M0,240 q0,26 -24,26" stroke="#5a4a3a" stroke-width="8" fill="none"/><path d="M-120,0 Q0,110 120,0Z" fill="#ff5d8f"/><path d="M-60,0 Q0,110 60,0" fill="#ffd23f"/>`+scoop(-50,10,1,'#ff8fb8',{cone:false})+scoop(20,20,1,'#9be07a',{cone:false})+scoop(60,6,1,'#7a4a2a',{cone:false})+`</g>`+
  hero(600,880,1.15,{who:'davi'})+hero(1380,870,1.15,{who:'cida',flip:1})+hero(1000,880,1.05,{who:'tico',walk:{dx:-80,dur:3}})+`</g>`,

()=>sky('#6ec2f4','#fff0d8')+rain(305,18,.9)+sun(250,170,70,'#ffd23f')+`<g class="cam">`+park(305)+
  `<g transform="translate(1100,790)"><rect x="-80" y="0" width="160" height="16" rx="6" fill="#c9563c"/><rect x="-70" y="16" width="10" height="60" fill="#8a3a2a"/><rect x="60" y="16" width="10" height="60" fill="#8a3a2a"/></g>`+
  pigeon(1070,780,1.4)+scoop(1150,760,1,'#ffd23f',{cone:false})+PIP(560,880,1.25)+scoop(650,820,.9,'#ff8fb8')+hero(300,866,1.15,{who:'leo'})+`</g>`,

()=>{const hill=`<path d="M0,900 Q300,560 760,600 Q1200,640 1600,900Z" fill="#fff3d6"/><path d="M0,900 Q300,560 760,600 Q1200,640 1600,900" stroke="#ff8fb8" stroke-width="26" fill="none"/>`+[200,500,800,1100,1400].map((x,k)=>`<path d="M${x},${640+Math.abs(800-x)*.25} q20,40 0,80" stroke="${['#ff8fb8','#7a4a2a','#9be07a','#ffd23f','#b07cff'][k]}" stroke-width="22" stroke-linecap="round" fill="none"/>`).join('');
  return sky('#7fc8f6','#fff0f6')+rain(306,10,.9)+clouds(306,4,60,240)+`<g class="cam">`+hill+sprinkles(306,90,640,900)+
  `<g transform="translate(1220,610)"><rect x="-90" y="-150" width="180" height="150" fill="#f4b43a"/><path d="M-110,-150 L0,-230 L110,-150Z" fill="#c9563c"/><path d="M-120,-150 q30,30 60,0 q30,30 60,0 q30,30 60,0 q30,30 60,0" fill="#fff3d6" stroke="#fff3d6" stroke-width="10"/><rect x="-24" y="-70" width="48" height="70" fill="#7a4a2a"/></g>`+
  hero(1060,650,1.05,{who:'raimundo',mood:'wow',flip:1})+hero(560,700,1.1,{who:'leo',mood:'wow',walk:{dx:-240,dur:4}})+hero(300,790,1.1,{who:'bia',mood:'wow',walk:{dx:-160,dur:4}})+PIP(700,690,.9)+`</g>`},

()=>`<style>.shiv{animation:shiv .12s linear infinite alternate}@keyframes shiv{from{transform:translateX(-3px)}to{transform:translateX(3px)}}</style>`+sky('#a8d4f0','#e8f4ff')+`<g class="bob">`+cloudFace(1100,190,.95,{c:'#ffd8e8'})+`</g>`+rain(307,8,.8)+`<g class="cam">`+park(307,'#9ad08a')+sprinkles(307,40,760,880)+
  `<g fill="#3a7ad8" font-family="Archivo Black" font-size="40"><text x="420" y="560" class="bob">brrr</text><text x="760" y="590" class="bob" style="animation-delay:.4s">brrr</text></g>`+
  `<g class="shiv">`+hero(480,870,1.2,{who:'leo',mood:'sad'})+`</g>`+`<g class="shiv" style="animation-delay:-.1s">`+hero(800,876,1.15,{who:'bia',mood:'sad',flip:1})+`</g>`+PIP(640,890,.9)+`</g>`,

()=>sky('#4fb8f2','#fff1c2')+sun(260,180,90,'#ffd23f')+rainbow(800,700,620)+`<g class="bob">`+cloudFace(1250,200,.8)+`</g>`+flock(308,6,100,300)+`<g class="cam">`+park(308)+butterflies(308,6,200,1400,520,720)+
  hero(200,866,1.05,{who:'davi'})+hero(380,876,1.05,{who:'tico'})+hero(620,880,1.2,{who:'leo'})+hero(860,880,1.15,{who:'bia',flip:1})+PIP(740,894,.9)+hero(1100,870,1.05,{who:'cida',flip:1})+hero(1300,866,1.05,{who:'raimundo',flip:1})+pigeon(1460,850,1)+
  scoop(660,770,.8,'#ff8fb8',{cherry:1})+scoop(900,770,.8,'#7a4a2a')+`</g>`
];

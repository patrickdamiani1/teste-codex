const ART=[
()=>sky('#2a2a86','#f08aa8')+stars(70,3,'tw',360)+moon(1100,260,110)+clouds(20,4,380,500,'#ffc2d6','#e89ab8')+
  `<g class="cam">`+sea(560,'#4a5ab8','#22307a')+`<path d="M1040,560 L1160,560 L1260,900 L940,900Z" fill="#f1ecd8" opacity=".14"/>`+beach(780,'#e0b48a','#c8966a')+hero(560,802,1.2,{who:'leo',light:.9,rim:'#ffd0e0'})+hero(120,812,1.15,{who:'bia',light:.9,rim:'#ffd0e0',walk:{dx:300,dur:5}})+`</g>`,

()=>sky('#1c1c66','#b86a9a')+stars(160,3,'tw',520)+`<g class="off">${moon(1100,260,110)}</g><circle cx="1100" cy="260" r="110" fill="none" stroke="#f1ecd8" stroke-width="3" stroke-dasharray="10 14" opacity=".5" class="on"/>`+
  `<g class="cam">`+sea(560,'#3a4aa0','#1a2668')+beach(780,'#c8a07a','#a8805a')+hero(420,802,1.2,{who:'leo',light:.85,rim:'#ffd0e0',mood:'wow'})+hero(780,826,1.15,{who:'bia',light:.85,rim:'#ffd0e0',mood:'wow',flip:1})+hero(1180,836,1.15,{who:'davi',light:.85,rim:'#ffd0e0',mood:'wow',flip:1})+icecart(1430,870,.9)+hero(1720,872,1.1,{who:'cida',light:.85,rim:'#ffd0e0',walk:{dx:-330,dur:5}})+`</g>`,

()=>sky('#0a0a36','#2a1a5a')+`<path d="M-100,600 Q600,60 1700,60 L1700,200 Q700,200 -100,740Z" fill="#c9d4ff" opacity=".1"/>`+stars(320,8,'tw',700)+fireflies(3,26,500,880)+
  `<g class="cam"><path d="M0,700 Q400,640 800,690 T1600,670 V900 H0Z" fill="#0f1a3a"/>`+tree(260,900,420,'#123a4a','#1a5a5a')+tree(1380,900,480,'#123a4a','#1a5a5a')+
  owl(1250,480,1.1)+`<path d="M1180,560 V610" stroke="#123a4a" stroke-width="4"/>`+bat(1180,610,1.2)+
  `<g class="fly"><path d="M0,300 q30,-30 60,0 q30,-30 60,0" stroke="#0e1a26" stroke-width="8" fill="none"/></g></g>`,

()=>sky('#45b6f0','#d8f4ff')+sun(1300,160,75)+clouds(9,6,40,300)+flock(9,6,90,280)+
  `<g class="cam">`+beach(560,'#ffe0a0','#f5c878')+
  `<rect class="ebb" x="0" y="600" width="1600" height="400" fill="#22b8c8" opacity=".9"/><rect class="ebb" x="0" y="600" width="1600" height="6" fill="#d8f2fa"/>`+
  
  `<g transform="translate(1300,720)"><rect x="-3" y="-160" width="6" height="160" fill="#fff"/><path d="M-120,-150 Q0,-250 120,-150Z" fill="#ff5d8f"/><path d="M-40,-150 Q0,-246 40,-150Z" fill="#ffd23f"/></g>`+hero(1460,700,1.05,{who:'leo',mood:'wow',flip:1})+hero(640,660,1.05,{who:'raimundo',walk:{dx:320,dur:5}})+`<g transform="translate(1100,760)"><path d="M0,0 L220,0 L190,40 L30,40Z" fill="#c9563c"/><rect x="100" y="-120" width="8" height="120" fill="#3a2a1d"/><path d="M108,-118 L190,-30 L108,-30Z" fill="#f3e8cf"/></g></g>`,

()=>{const r=rnd(5);let eggs='';for(let k=0;k<70;k++){eggs+=`<circle cx="${r()*1600|0}" cy="${400+r()*420|0}" r="${(3+r()*6).toFixed(1)}" fill="#e8fbff" opacity=".7" class="rise" style="animation-duration:${(6+r()*6).toFixed(1)}s;animation-delay:${(r()*2).toFixed(1)}s"/>`}
  const cor=(x,c,s)=>`<g transform="translate(${x},860) scale(${s})" fill="${c}"><path d="M0,0 C-10,-60 -60,-80 -70,-140 M0,0 C10,-70 60,-90 50,-170 M0,0 C0,-60 0,-120 -10,-200" stroke="${c}" stroke-width="22" fill="none" stroke-linecap="round"/><circle cx="-70" cy="-140" r="20"/><circle cx="50" cy="-170" r="22"/><circle cx="-10" cy="-200" r="22"/></g>`;
  return sky('#1aa6c8','#0a5078')+`<path d="M300,0 L520,0 L760,900 L380,900Z M1000,0 L1120,0 L1300,900 L1060,900Z" fill="#bfefff" opacity=".14"/>`+
  `<g class="cam"><path d="M0,820 Q400,780 800,830 T1600,810 V900 H0Z" fill="#c8b58a"/>`+cor(220,'#ff6b4a',1.2)+cor(520,'#e8c26a',.9)+cor(900,'#ff8a7a',1.3)+cor(1300,'#7a5ea8',1)+cor(1500,'#ff6b4a',.8)+eggs+fish(4,7)+
  fishChar(200,540,1)+octopus(1160,790,1.1)+`</g>`},

()=>sky('#5cc0f2','#dff4ff')+sun(1450,120,60)+clouds(15,6,40,260)+flock(15,4,80,220)+`<g class="cam"><rect y="800" width="1600" height="100" fill="#7fc86a"/>`+flowers(15,812,20,24)+
  `<g transform="translate(440,265) scale(.66)"><rect x="-10" y="-10" width="1000" height="760" rx="28" fill="#e8c26a"/><rect width="980" height="740" rx="22" fill="#fffaf0"/><circle cx="490" cy="-6" r="14" fill="#ff5d8f"/>`+
  `<text x="490" y="110" text-anchor="middle" font-family="Archivo Black" font-size="82" fill="#e0527f">PROCURA-SE</text>`+
  `<text x="490" y="690" text-anchor="middle" font-family="Archivo Black" font-size="70" fill="#2f6fd8">LUA</text>`+
  Array.from({length:14},(_,k)=>`<path d="M${110+(k*137)%780},${170+(k*251)%420} l8,18 20,2 -15,13 5,20 -18,-10 -18,10 5,-20 -15,-13 20,-2z" fill="#ffd23f"/>`).join('')+`</g>`+moonFace(763,505,118)+
  hero(1440,880,1.2,{who:'bia',flip:1})+hero(1720,882,1.2,{who:'tico',walk:{dx:-170,dur:3}})+hero(180,880,1.15,{who:'davi'})+`</g>`,

()=>sky('#071526','#123048')+stars(160,31,'tw',900)+`<g class="cam">`+earth(760,500,250)+
  `<g class="bob">`+moonFace(1260,250,90,{sleepy:1})+`</g><g fill="#eef4ff"><circle cx="1170" cy="372" r="50"/><circle cx="1250" cy="352" r="62"/><circle cx="1340" cy="376" r="48"/><rect x="1130" y="370" width="250" height="52" rx="26"/></g>`+
  `<g font-family="Archivo Black" font-size="40" fill="#cfe0ff" opacity=".8"><text x="1340" y="190" class="bob">z</text><text x="1372" y="150" class="bob" style="animation-delay:.5s">z</text><text x="1400" y="110" font-size="30" class="bob" style="animation-delay:1s">z</text></g></g>`+hero(240,840,1.15,{who:'lucia',astro:1,cls:'bob'}),

()=>sky('#141a5a','#3a4ab8')+stars(140,12,'tw',500)+moonFace(1100,240,115)+
  `<g class="cam">`+sea(600,'#3a4ab0','#1a2670')+`<path d="M1030,600 L1170,600 L1270,900 L930,900Z" fill="#fff3c4" opacity=".16"/>`+beach(790,'#d8b090','#b8906a')+fireflies(8,10,600,880)+
  hero(600,824,1.15,{who:'leo',pose:'sit',light:.9,rim:'#fff3c4',mood:'wow'})+hero(830,830,1.1,{who:'bia',pose:'sit',light:.9,rim:'#fff3c4',flip:1})+hero(260,846,1.05,{who:'davi',light:.9,rim:'#fff3c4'})+hero(1400,856,1.05,{who:'cida',light:.9,rim:'#fff3c4',flip:1})+`</g>`
];

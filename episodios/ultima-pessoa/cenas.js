const ART=[
()=>sky('#5fc0f2','#ffd9a8')+sun(800,600,110,'#ffd76a')+clouds(1,6,90,380)+flock(7,6,120,320)+
  `<g class="cam">`+skyline(11,700,'',{pal:PF,hmin:200,hmax:380,lit:.3,win:'#ffffffa0'})+skyline(5,745,'',{pal:PN,hmin:120,hmax:300,lit:.4,win:'#fff3cf'})+
  `<rect y="740" width="1600" height="160" fill="#5d5f75"/><rect y="740" width="1600" height="14" fill="#d8d0c2"/><path d="M798,790v20m0,30v28m0,40v30" stroke="#ffe08a" stroke-width="8"/>`+tree(110,760,230,'#3fae55','#86d870')+tree(1490,760,250,'#3fae55','#86d870')+flowers(4,756,12,22)+``+
  hero(520,752,1.2,{who:'leo',mood:'wow',walk:{dx:480,dur:5}})+`</g>`,

()=>sky('#45b0ee','#c8eeff')+sun(1460,140,70)+clouds(2,7,50,330)+flock(3,5,110,300)+`<g class="cam">`+skyline(21,640,'',{pal:PF,hmin:200,hmax:420,lit:.3,win:'#ffffffa0'})+skyline(8,700,'',{pal:PN,lit:.35,win:'#fff3cf'})+
  `<rect y="700" width="1600" height="200" fill="#5d5f75"/><rect y="700" width="1600" height="14" fill="#d8d0c2"/>`+flowers(9,712,8,22)+[150,420,1180].map((x,i)=>`<g transform="translate(${x},760)"><rect x="0" y="-46" width="190" height="46" rx="14" fill="${['#c9563c','#e8c26a','#2f6f78'][i]}"/><path d="M30,-46 L60,-80 L130,-80 L160,-46Z" fill="${['#a8432e','#c9a24f','#245860'][i]}"/><path d="M68,-74 L124,-74 L146,-48 L52,-48Z" fill="#cfe6e4"/><circle cx="44" cy="0" r="18" fill="#1a1f20"/><circle cx="148" cy="0" r="18" fill="#1a1f20"/></g>`).join('')+`</g>`+
  pigeon(240,684,1.25)+hero(620,880,1.45,{who:'leo',mood:'wow'}),

()=>{const r=rnd(42);const cols=['#ff6b4a','#e8c26a','#2f9c8f','#d9d2c2','#7a5ea8','#c9563c'];let shelves='';
  [260,470,680].forEach((y,row)=>{shelves+=`<rect x="80" y="${y}" width="1440" height="18" fill="#d99a5b"/><rect x="80" y="${y+18}" width="1440" height="8" fill="#a86a35"/>`;
   for(let x=110;x<1490;x+=58){if(row===1&&x>820)continue;if(r()<.18)continue;const c=cols[r()*cols.length|0],h=row===2?80:100;shelves+=`<rect x="${x}" y="${y-h}" width="46" height="${h}" rx="5" fill="${c}"/><rect x="${x}" y="${y-h}" width="46" height="10" rx="4" fill="#ece6da" opacity=".7"/><rect x="${x+4}" y="${y-h+10}" width="8" height="${h-14}" fill="#fff" opacity=".18"/>`}});
  return sky('#fdf3e3','#f6e2c4')+`<g class="cam"><rect x="60" y="80" width="1480" height="720" fill="#fff8ec"/>`+Array.from({length:26},(_,k)=>`<path d="M${k*64},40 l64,0 l-32,46z" fill="${['#ff5d8f','#ffd23f','#2fa596','#4fc3f7','#ff8a3d'][k%5]}"/>`).join('')+`<path d="M0,40 H1664" stroke="#a86a35" stroke-width="4"/>`+shelves+
  `<g transform="translate(900,400)">`+[0,1,2,3,4].map(i=>`<ellipse cx="${60+i*110}" cy="56" rx="44" ry="20" fill="#c98a4a"/><circle cx="${60+i*110}" cy="40" r="34" fill="${['#ff4d4d','#ff9f1c','#ffd23f','#7bd389','#ff6b9a'][i]}"/><circle cx="${48+i*110}" cy="28" r="8" fill="#fff" opacity=".5"/>`).join('')+`</g>`+
  `<rect y="800" width="1600" height="100" fill="#e9d5b5"/>`+cart(560,830,1.3,{dx:380,dur:6})+hero(530,830,1.25,{who:'leo',walk:{dx:380,dur:6}})+`</g>`},

()=>sky('#62c2f2','#ffe6b8')+sun(300,230,90)+clouds(12,6,60,330)+flock(12,7,100,320)+
  `<g class="cam">`+skyline(41,660,'',{pal:PF,hmin:180,hmax:380,lit:.3,win:'#ffffffa0'})+skyline(14,720,'',{pal:PN,hmin:120,hmax:280,lit:.35,win:'#fff3cf'})+
  `<rect y="720" width="1600" height="180" fill="#7fc86a"/>`+tufts(3,722,'#4f9a3f',30)+flowers(13,740,26,26)+
  butterflies(31,5,200,1400,480,700)+pet(260,884,1.15,{who:'pipoca',c:'#e2a050',bow:'#ff5d8f',walk:{dx:420,dur:5}})+deer(1180,830,1.5,'#b8743a')+hero(900,860,1.1,{who:'leo',mood:'wow',flip:1})+`</g>`,

()=>sky('#4fb8ee','#d8f6e6')+sun(1420,150,70)+clouds(5,7,50,330)+flock(5,6,100,300)+`<g class="cam">`+skyline(51,660,'',{pal:PF,hmin:200,hmax:430,vines:'#3fae55',lit:.25,win:'#ffffffa0'})+skyline(17,720,'',{pal:PN,hmin:140,hmax:320,vines:'#2f9a45',lit:.3,win:'#fff3cf'})+
  `<rect y="720" width="1600" height="180" fill="#6a6c80"/>`+
  tree(1250,900,380,'#3fae55','#86d870')+flowers(18,760,30,30)+tufts(8,722,'#4fae3f',55)+flowers(8,735,30,28)+butterflies(6,9,200,1500,480,720)+hero(300,880,1.15,{who:'leo',walk:{dx:380,dur:6}})+pet(170,890,1,{who:'pipoca',c:'#e2a050',bow:'#ff5d8f',walk:{dx:380,dur:6}})+tree(220,900,320,'#3fae55','#86d870')+`</g>`,

()=>{const g=grad('#ffffff00','#cdd9ff');return sky('#120c3e','#5a2f86')+`<defs>${g.def}</defs><g class="on"><path d="M-100,620 Q600,80 1700,40 L1700,180 Q700,220 -100,760Z" fill="#c9d4ff" opacity=".12"/>`+stars(220,7,'tw',700)+`</g>`+stars(30,99,'tw',300)+
  `<circle cx="1300" cy="160" r="46" fill="#f1ecd8"/><circle cx="1318" cy="148" r="46" fill="#0b1626"/>`+
  `<g class="cam">`+skyline(31,720,'',{pal:PNn,hmin:220,hmax:470,lit:.55,win:'#ffd27a',off:1})+skyline(9,780,'',{pal:['#1c1748','#261a52','#18245a'],hmin:120,hmax:300,lit:.5,win:'#ffc35c',off:1})+`<rect y="780" width="1600" height="120" fill="#151036"/>`+hero(200,792,1,{who:'leo',light:.65,rim:'#ffd27a',mood:'wow',walk:{dx:260,dur:6}})+pet(90,800,.75,{who:'pipoca',c:'#e2a050',bow:'#ff5d8f',light:.65,walk:{dx:260,dur:6}})+`</g>`},

()=>sky('#120f44','#3e2a7e')+`<path d="M-100,500 Q700,60 1700,120 L1700,260 Q700,200 -100,640Z" fill="#cfe0ff" opacity=".1"/>`+stars(200,21,'tw',600)+
  `<g transform="translate(1180,520)"><circle r="300" fill="none" stroke="#7fd3c4" stroke-width="4" class="ring"/><circle r="300" fill="none" stroke="#7fd3c4" stroke-width="4" class="ring" style="animation-delay:1.2s"/><circle r="300" fill="none" stroke="#7fd3c4" stroke-width="4" class="ring" style="animation-delay:2.4s"/></g>`+
  `<g class="cam">`+skyline(61,760,'',{pal:['#221a58','#2a2066','#1c2460'],hmin:200,hmax:460,lit:.08,win:'#ffd27a'})+
  `<rect x="0" y="700" width="1600" height="200" fill="#2a2266"/><rect x="0" y="700" width="1600" height="10" fill="#3d3388"/>`+fireflies(7,14,520,860)+
  `<circle cx="760" cy="780" r="200" fill="#ff9a4a" opacity=".12"/>`+
  `<g transform="translate(760,800)"><path d="M-70,10 L70,-10 M-70,-10 L70,10" stroke="#4a2c1d" stroke-width="16" stroke-linecap="round"/><path class="flick" d="M-46,0 Q-50,-70 0,-130 Q50,-70 46,0Z" fill="#ff6b4a"/><path class="flick" style="animation-delay:.2s" d="M-26,0 Q-28,-50 0,-90 Q28,-50 26,0Z" fill="#ffd27a"/></g>`+
  hero(590,802,1.05,{who:'leo',pose:'sit',light:1,rim:'#ff9a4a'})+pet(420,806,.85,{who:'pipoca',c:'#e2a050',bow:'#ff5d8f'})+
  `</g>`,

()=>sky('#5fc0f2','#fff0c8')+sun(1350,170,80,'#ffd76a')+clouds(77,7,50,330)+flock(77,7,100,300)+
  `<g class="cam">`+skyline(91,700,'',{pal:PF,hmin:200,hmax:380,lit:.3,win:'#ffffffa0'})+skyline(33,745,'',{pal:PN,hmin:120,hmax:300,lit:.4,win:'#fff3cf'})+
  `<rect y="740" width="1600" height="160" fill="#8a8ca0"/><rect y="740" width="1600" height="14" fill="#e8dfcf"/>`+Array.from({length:12},(_,k)=>`<path d="M${k*140},40 l70,0 l-35,40z" fill="${['#ff5d8f','#ffd23f','#2fa596','#4fc3f7','#ff8a3d'][k%5]}"/>`).join('')+`<path d="M0,40 H1680" stroke="#a86a35" stroke-width="4"/>`+
  tree(80,770,220,'#3fae55','#86d870')+flowers(91,756,14,22)+icecart(1330,850,.85)+pigeon(1250,770,1)+
  hero(1500,860,.95,{who:'cida',flip:1})+hero(1120,846,.95,{who:'raimundo',flip:1})+hero(960,880,.9,{who:'tico',walk:{dx:120,dur:4}})+hero(170,858,.95,{who:'davi',walk:{dx:120,dur:5}})+hero(300,880,1,{who:'bia'})+
  hero(560,880,1.2,{who:'leo',mood:'wow'})+hero(760,880,1.25,{who:'mae',flip:1})+pet(660,896,.9,{who:'pipoca',c:'#e2a050',bow:'#ff5d8f'})+`</g>`
];

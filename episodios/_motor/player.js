/* ---------- trilha suave (gerada na página) ---------- */
let ac=null,mg=null,mt=0,nextT=0,beat=0;
const CH=[[60,64,67,71],[57,60,64,67],[53,57,60,64],[55,59,62,67]],PENT=[72,74,76,79,81,84];
const hz=m=>440*2**((m-69)/12);
function note(m,t,d,type,v){const o=ac.createOscillator(),g=ac.createGain();o.type=type;o.frequency.value=hz(m);g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+Math.min(.04,d/4));g.gain.exponentialRampToValueAtTime(.0005,t+d);o.connect(g).connect(mg);o.start(t);o.stop(t+d+.05)}
function sched(){
  while(nextT<ac.currentTime+1.2){
    const bar=Math.floor(beat/8)%4,ch=CH[bar];
    if(beat%8===0){ch.forEach(m=>note(m-12,nextT,4.2,'triangle',.05));note(ch[0]-24,nextT,4,'sine',.09)}
    if(beat%2===0&&Math.random()<.7)note(PENT[Math.random()*PENT.length|0],nextT,.9,'sine',.045);
    if(beat%4===2)note(ch[(beat/2|0)%4]+12,nextT,.5,'triangle',.03);
    nextT+=.5;beat++;
  }
}
function music(on){
  try{
    if(on&&!ac){ac=new (window.AudioContext||window.webkitAudioContext)();mg=ac.createGain();mg.gain.value=0;const lp=ac.createBiquadFilter();lp.type='lowpass';lp.frequency.value=2200;mg.connect(lp).connect(ac.destination);nextT=ac.currentTime+.1}
    if(!ac)return;
    if(on){ac.resume();clearInterval(mt);mt=setInterval(sched,250);sched()}
    mg.gain.cancelScheduledValues(ac.currentTime);mg.gain.setTargetAtTime(on?.5:0,ac.currentTime,.4);
    if(!on){clearInterval(mt)}
  }catch(e){}
}

/* ---------- player ---------- */
const N=scenes.length;let i=0,step=0,playing=false,timer=0,start=0,dur=0,raf=0,sound=true,voice='m';
const art=$('art'),segs=$('segs'),au=$('au'),bubs=$('bubs'),stage=$('stage');
segs.innerHTML=scenes.map(()=>'<i><b></b></i>').join('');
$('chaps').innerHTML=scenes.map((s,k)=>`<li><button data-k="${k}"><small>${s.t}</small>${s.h}</button></li>`).join('');
const steps=s=>1+(s.L?s.L.length:0);
const lenOf=(s,st)=>st===0?Math.max(9000,s.n.length*68):Math.max(2600,s.L[st-1].t.length*75);

function place(d){
  const sr=stage.getBoundingClientRect();let ax,ay;
  const el=d.dataset.who&&art.querySelector('.ch-'+d.dataset.who+' .hd');
  if(el){const r=el.getBoundingClientRect();ax=(r.left+r.width/2-sr.left)/sr.width;ay=(r.top-sr.top)/sr.height}
  else{ax=(+d.dataset.x||800)/1600;ay=(+d.dataset.y||400)/900}
  const hw=(d.offsetWidth/2+6)/sr.width,bx=Math.min(1-hw,Math.max(hw,ax));
  d.style.left=(bx*100)+'%';d.style.top=(Math.max(.2,ay)*100)+'%';
  d.style.setProperty('--tx',Math.max(-120,Math.min(120,(ax-bx)*sr.width))+'px');
}
function bubble(l,quiet){
  const d=document.createElement('div');d.className='bub';
  if(l.who)d.dataset.who=l.who;if(l.x){d.dataset.x=l.x;d.dataset.y=l.y}
  const b=document.createElement('b');b.textContent=l.w;d.append(b,document.createTextNode(l.t));
  if(quiet)d.style.animation='none';
  bubs.append(d);place(d);
}
(function follow(){for(const d of bubs.children)place(d);requestAnimationFrame(follow)})();
function talking(l){
  art.querySelectorAll('.ch.talk').forEach(e=>e.classList.remove('talk'));
  if(l&&l.who)art.querySelectorAll('.ch-'+l.who).forEach(e=>e.classList.add('talk'));
}
function show(k){
  i=(k+N)%N;step=0;gid=0;chN=0;const s=scenes[i];
  art.innerHTML=s.art();bubs.textContent='';
  $('chip').textContent=s.t;$('head').textContent=s.h;$('txt').textContent=s.n;
  if(!playing&&s.L)bubble(s.L[0],true);
  [...segs.children].forEach((el,j)=>{el.classList.toggle('done',j<i);el.firstChild.style.width=j<i?'100%':'0'});
  document.querySelectorAll('.chaps button').forEach(b=>b.classList.toggle('cur',+b.dataset.k===i));
  window.claude?.hot?.snapshot?.(()=>({i,voice,sound}));
  if(playing){bubs.textContent='';run()}
}
function tick(){
  const s=scenes[i],p=sound&&au.duration&&!au.paused?au.currentTime/au.duration:(performance.now()-start)/dur;
  segs.children[i].firstChild.style.width=Math.min(100,(step+Math.min(1,p))/steps(s)*100)+'%';
  if(playing)raf=requestAnimationFrame(tick);
}
function next(){
  if(!playing)return;talking(null);
  if(step+1<steps(scenes[i])){step++;run()}
  else if(i<N-1)show(i+1);
  else{setPlay(false);segs.children[i].firstChild.style.width='100%'}
}
function run(){
  clearTimeout(timer);cancelAnimationFrame(raf);au.pause();
  const s=scenes[i];dur=lenOf(s,step);start=performance.now();
  if(step>0){const l=s.L[step-1];bubs.textContent='';bubble(l);talking(l);$('txt').textContent=l.w+': “'+l.t+'”'}
  else $('txt').textContent=s.n;
  if(sound){
    au.onended=()=>{timer=setTimeout(next,step>0?450:350)};
    au.onerror=()=>{clearTimeout(timer);timer=setTimeout(next,dur)};
    au.src=step>0?`audio/l-${i}-${step-1}.mp3`:`audio/${voice}-${i}.mp3`;
    const p=au.play();if(p)p.catch(()=>{timer=setTimeout(next,dur)});
  }else timer=setTimeout(next,dur);
  tick();
}
const ICON_PLAY='<path d="M6 4l14 8-14 8z" fill="currentColor"/>',ICON_PAUSE='<path d="M6 4h4v16H6zM14 4h4v16h-4z" fill="currentColor"/>';
function setPlay(v){
  playing=v;$('pico').innerHTML=v?ICON_PAUSE:ICON_PLAY;$('play').setAttribute('aria-label',v?'Pausar':'Reproduzir');
  if(v){$('big').hidden=true;bubs.textContent='';step=0;music(sound);run()}else{clearTimeout(timer);cancelAnimationFrame(raf);au.pause();talking(null);music(false)}
}
const jump=k=>{$('big').hidden=true;show(k)};
$('big').addEventListener('click',()=>{if(i===N-1)show(0);else show(i);setPlay(true)});
$('play').addEventListener('click',()=>{if(!playing){show(i===N-1?0:i)}setPlay(!playing)});
$('next').addEventListener('click',()=>jump(i+1));
$('prev').addEventListener('click',()=>jump(i-1));
function labels(){
  const b=$('voice');b.classList.toggle('on',sound);b.setAttribute('aria-pressed',sound);$('vlab').textContent=sound?'Som ligado':'Som desligado';
  $('who').textContent=voice==='m'?'Narrador: Alex':'Narradora: Dora';
}
$('voice').addEventListener('click',()=>{sound=!sound;labels();music(sound&&playing);window.claude?.hot?.snapshot?.(()=>({i,voice,sound}));if(playing)run()});
$('who').addEventListener('click',()=>{voice=voice==='m'?'f':'m';labels();window.claude?.hot?.snapshot?.(()=>({i,voice,sound}));if(playing&&step===0)run()});
$('chaps').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;jump(+b.dataset.k);stage.scrollIntoView({behavior:'smooth',block:'start'})});
addEventListener('keydown',e=>{if(e.target.closest('input,textarea'))return;if(e.key==='ArrowRight')jump(i+1);else if(e.key==='ArrowLeft')jump(i-1);else if(e.key===' '&&e.target===document.body){e.preventDefault();setPlay(!playing)}});


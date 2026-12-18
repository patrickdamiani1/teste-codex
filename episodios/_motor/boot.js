const boot=d=>{if(d?.voice)voice=d.voice;if(d?.sound===false)sound=false;labels();show(d?.i|0)};
window.claude?.hot?.ready?window.claude.hot.ready(boot):boot(window.claude?.hot?.data??{});

(function(){var b=document.getElementById('stk');if(!b)return;var K='cm_stk_closed',start=document.getElementById('s1'),end=document.querySelector('.end'),on=false,tick=false;
function closed(){try{return sessionStorage.getItem(K)==='1'}catch(e){return false}}
function set(v){if(v===on)return;on=v;b.classList.toggle('show',v);document.body.classList.toggle('stk-on',v);b.setAttribute('aria-hidden',!v);b.querySelectorAll('a,button').forEach(function(x){x.tabIndex=v?0:-1})}
function check(){tick=false;if(closed()){set(false);return}var vh=innerHeight,past=start&&start.getBoundingClientRect().top<vh*0.6&&scrollY>200,atEnd=end&&end.getBoundingClientRect().top<vh;set(!!past&&!atEnd)}
addEventListener('scroll',function(){if(!tick){tick=true;requestAnimationFrame(check)}},{passive:true});addEventListener('resize',check);
b.querySelector('.stk-x').addEventListener('click',function(){try{sessionStorage.setItem(K,'1')}catch(e){}set(false)});check();})();
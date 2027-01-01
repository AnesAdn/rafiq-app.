/* Build182: derive a vivid analogous accent palette from app --ac and follow live changes. */
(function(){
 'use strict';
 var root=document.documentElement,hero=null,ro=null,bo=null,media=null;
 function rgb(v){
  var s=String(v||'').trim(),m=s.match(/^#([0-9a-f]{3}|[0-9a-f]{6})$/i);
  if(m){var h=m[1];if(h.length===3)h=h.split('').map(function(x){return x+x}).join('');return[parseInt(h.slice(0,2),16),parseInt(h.slice(2,4),16),parseInt(h.slice(4,6),16)]}
  m=s.match(/^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)/i);return m?[+m[1],+m[2],+m[3]]:null;
 }
 function hsl(c){
  var r=c[0]/255,g=c[1]/255,b=c[2]/255,mx=Math.max(r,g,b),mn=Math.min(r,g,b),d=mx-mn,h=0,s=0,l=(mx+mn)/2;
  if(d){s=d/(1-Math.abs(2*l-1));if(mx===r)h=((g-b)/d+(g<b?6:0))/6;else if(mx===g)h=((b-r)/d+2)/6;else h=((r-g)/d+4)/6}
  return[h*360,s,l]
 }
 function shade(h,s,l){return 'hsl('+Math.round((h+360)%360)+' '+Math.round(Math.max(48,Math.min(94,s*100)))+'% '+Math.round(Math.max(35,Math.min(72,l*100)))+'%)'}
 function lum(c){if(!c)return .18;var a=c.map(function(n){var x=n/255;return x<=.04045?x/12.92:Math.pow((x+.055)/1.055,2.4)});return .2126*a[0]+.7152*a[1]+.0722*a[2]}
 function ratio(a,b){return(Math.max(a,b)+.05)/(Math.min(a,b)+.05)}
 function mode(){var t=root.getAttribute('data-theme');if(t==='dark')return'dark';if(t==='light')return'light';try{return media&&media.matches?'dark':'light'}catch(e){return'light'}}
 function accent(){var a=getComputedStyle(root).getPropertyValue('--ac').trim();if(!a&&document.body)a=getComputedStyle(document.body).getPropertyValue('--ac').trim();return a||'#1f7a5a'}
 function sync(){
  hero=hero||document.querySelector('.q20-hero');if(!hero)return false;
  var c=accent(),v=rgb(c);if(!v)return false;
  var x=hsl(v),dark=mode()==='dark',sat=Math.max(.58,x[1]),baseL=dark?.59:.53;
  var ha=shade(x[0]+27,Math.min(.92,sat+.08),baseL+.045),hb=shade(x[0]-29,Math.min(.94,sat+.12),baseL-.01),deep=shade(x[0],sat+.05,dark?.34:.30);
  var l=lum(v),fg=ratio(l,1)>=ratio(l,lum([23,35,27]))?'#ffffff':'#17231b';
  hero.classList.add('b181-accent-linked','b182-vibrant');
  hero.style.setProperty('--b182-accent',c);hero.style.setProperty('--b182-harmony-a',ha);
  hero.style.setProperty('--b182-harmony-b',hb);hero.style.setProperty('--b182-deep',deep);
  hero.style.setProperty('--b182-accent-ink',fg);
  hero.setAttribute('data-b182-mode',mode());hero.setAttribute('data-b182-accent',root.getAttribute('data-ac')||c);
  hero.setAttribute('data-b182-amoled',root.getAttribute('data-bk')==='on'?'true':'false');
  return true;
 }
 function boot(){
  if(!media&&window.matchMedia){media=window.matchMedia('(prefers-color-scheme: dark)');if(media.addEventListener)media.addEventListener('change',sync);else if(media.addListener)media.addListener(sync)}
  if(!sync()){var n=0,t=setInterval(function(){if(sync()||++n>=20)clearInterval(t)},150)}
  if(typeof MutationObserver==='function'){
   if(!ro){ro=new MutationObserver(sync);ro.observe(root,{attributes:true,attributeFilter:['data-theme','data-ac','data-bk','style','class']})}
   if(document.body&&!bo){bo=new MutationObserver(sync);bo.observe(document.body,{attributes:true,attributeFilter:['data-ac','style','class']})}
  }
  window.__rafiqGetMushafVibrantHealth=function(){
   if(!hero)hero=document.querySelector('.q20-hero');var active=hero&&hero.querySelector('.b173-riwaya-option.is-current');
   return{ready:!!(hero&&hero.classList.contains('b182-vibrant')),accent:accent(),mode:mode(),amoled:root.getAttribute('data-bk')==='on',
    harmonyA:hero?getComputedStyle(hero).getPropertyValue('--b182-harmony-a').trim():null,
    harmonyB:hero?getComputedStyle(hero).getPropertyValue('--b182-harmony-b').trim():null,
    activeRiwaya:active?active.getAttribute('data-b173-riw'):null,source:'live-app-accent'};
  }
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot,{once:true});else boot();
 document.addEventListener('rafiq:theme-changed',sync);
})();

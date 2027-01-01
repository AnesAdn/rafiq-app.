/* Build184: activate premium Mushaf surface and observe current app theme. */
(function(){
 'use strict';
 var root=document.documentElement,hero=null,ro=null,bo=null,media=null;
 function mode(){var v=root.getAttribute('data-theme');if(v==='dark')return'dark';if(v==='light')return'light';try{return media&&media.matches?'dark':'light'}catch(e){return'light'}}
 function apply(){
  hero=hero||document.querySelector('.q20-hero');if(!hero)return false;
  hero.classList.add('b183-background-tint','b184-premium-surface');
  hero.setAttribute('data-b184-mode',mode());
  hero.setAttribute('data-b184-accent',getComputedStyle(hero).getPropertyValue('--b182-accent').trim()||'app-theme');
  hero.setAttribute('data-b184-amoled',root.getAttribute('data-bk')==='on'?'true':'false');
  return true;
 }
 function boot(){
  if(!media&&window.matchMedia){media=window.matchMedia('(prefers-color-scheme: dark)');if(media.addEventListener)media.addEventListener('change',apply);else if(media.addListener)media.addListener(apply)}
  if(!apply()){var n=0,t=window.setInterval(function(){if(apply()||++n>=25)window.clearInterval(t)},140)}
  if(typeof MutationObserver==='function'){
   if(!ro){ro=new MutationObserver(apply);ro.observe(root,{attributes:true,attributeFilter:['data-theme','data-ac','data-bk','style','class']})}
   if(document.body&&!bo){bo=new MutationObserver(apply);bo.observe(document.body,{attributes:true,attributeFilter:['data-ac','style','class']})}
  }
  window.__rafiqGetMushafPremiumCardHealth=function(){if(!hero)hero=document.querySelector('.q20-hero');var s=hero?getComputedStyle(hero):null;return{
   ready:!!(hero&&hero.classList.contains('b184-premium-surface')),mode:mode(),
   accent:s?s.getPropertyValue('--b182-accent').trim():null,background:s?s.backgroundImage:null,amoled:root.getAttribute('data-bk')==='on'}};
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot,{once:true});else boot();
 document.addEventListener('rafiq:theme-changed',apply);
})();

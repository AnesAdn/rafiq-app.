/* Build183: activate card background wash and react to app theme changes. */
(function(){
 'use strict';
 var root=document.documentElement,hero=null,ro=null,bo=null,media=null;
 function mode(){var v=root.getAttribute('data-theme');if(v==='dark')return'dark';if(v==='light')return'light';try{return media&&media.matches?'dark':'light'}catch(e){return'light'}}
 function sync(){
  hero=hero||document.querySelector('.q20-hero');if(!hero)return false;
  hero.classList.add('b182-vibrant','b183-background-tint');
  var s=getComputedStyle(hero);
  hero.setAttribute('data-b183-mode',mode());
  hero.setAttribute('data-b183-accent',s.getPropertyValue('--b182-accent').trim()||'app-theme');
  hero.setAttribute('data-b183-amoled',root.getAttribute('data-bk')==='on'?'true':'false');
  return true;
 }
 function boot(){
  if(!media&&window.matchMedia){media=window.matchMedia('(prefers-color-scheme: dark)');if(media.addEventListener)media.addEventListener('change',sync);else if(media.addListener)media.addListener(sync)}
  if(!sync()){var n=0,t=window.setInterval(function(){if(sync()||++n>=24)window.clearInterval(t)},140)}
  if(typeof MutationObserver==='function'){
   if(!ro){ro=new MutationObserver(sync);ro.observe(root,{attributes:true,attributeFilter:['data-theme','data-ac','data-bk','style','class']})}
   if(document.body&&!bo){bo=new MutationObserver(sync);bo.observe(document.body,{attributes:true,attributeFilter:['data-ac','style','class']})}
  }
  window.__rafiqGetMushafBackgroundHealth=function(){if(!hero)hero=document.querySelector('.q20-hero');var s=hero?getComputedStyle(hero):null;return{
   ready:!!(hero&&hero.classList.contains('b183-background-tint')),mode:mode(),accent:s?s.getPropertyValue('--b182-accent').trim():null,
   background:s?s.backgroundImage:null,topTint:s?s.getPropertyValue('--b183-top').trim():null,amoled:root.getAttribute('data-bk')==='on'}};
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot,{once:true});else boot();
 document.addEventListener('rafiq:theme-changed',sync);
})();

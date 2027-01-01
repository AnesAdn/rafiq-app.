/* Build185: use a gentle live tint from the app's selected accent. */
(function(){
 'use strict';
 var root=document.documentElement,hero=null,observer=null;
 function apply(){hero=hero||document.querySelector('.q20-hero');if(!hero)return false;hero.classList.add('b185-soft-accent');hero.setAttribute('data-b185-theme',root.getAttribute('data-theme')||'system');hero.setAttribute('data-b185-amoled',root.getAttribute('data-bk')==='on'?'true':'false');return true;}
 function boot(){if(!apply()){var n=0,t=setInterval(function(){if(apply()||++n>=25)clearInterval(t)},140)}if(typeof MutationObserver==='function'&&!observer){observer=new MutationObserver(apply);observer.observe(root,{attributes:true,attributeFilter:['data-theme','data-ac','data-bk','style','class']})}document.addEventListener('rafiq:theme-changed',apply)}
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot,{once:true});else boot();
})();

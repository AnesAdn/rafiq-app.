/* Build 180 — attach balanced color layer to the live Mushaf card. */
(function(){
  'use strict';
  var root=document.documentElement;
  var observer=null;
  function apply(){
    var hero=document.querySelector('.q20-hero');
    if(!hero) return false;
    hero.classList.add('b180-balanced-color');
    hero.setAttribute('data-b180-accent',root.getAttribute('data-ac')||'default');
    hero.setAttribute('data-b180-mode',root.getAttribute('data-theme')||'auto');
    hero.setAttribute('data-b180-amoled',root.getAttribute('data-bk')==='on'?'true':'false');
    return true;
  }
  function boot(){
    apply();
    if(typeof MutationObserver==='function'&&!observer){
      observer=new MutationObserver(apply);
      observer.observe(root,{attributes:true,attributeFilter:['data-theme','data-ac','data-bk','style']});
      var host=document.querySelector('main')||document.body;
      if(host) observer.observe(host,{childList:true,subtree:true});
    }
    document.addEventListener('rafiq:theme-changed',apply);
    window.__rafiqGetMushafColorHealth=function(){
      var hero=document.querySelector('.q20-hero');
      if(!hero) return {ready:false};
      var active=hero.querySelector('.b173-riwaya-option.is-current');
      var style=getComputedStyle(hero);
      return {
        ready:hero.classList.contains('b180-balanced-color'),
        mode:root.getAttribute('data-theme')||'auto',
        accent: getComputedStyle(root).getPropertyValue('--ac').trim(),
        gold: getComputedStyle(root).getPropertyValue('--gold').trim(),
        activeRiwaya:active?active.getAttribute('data-b173-riw'):null,
        hasHafs:!!hero.querySelector('[data-b173-riw="hafs"]'),
        hasWarsh:!!hero.querySelector('[data-b173-riw="warsh"]'),
        backgroundImage:style.backgroundImage
      };
    };
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',boot,{once:true});
  else boot();
})();

/* Build 180 — attach balanced colour accents to the currently themed Mushaf card. */
(function(){
  'use strict';
  var root=document.documentElement;
  var hero=null;
  var observer=null;
  function attach(){
    var current=document.querySelector('.q20-hero');
    if(!current) return false;
    if(hero!==current) hero=current;
    hero.classList.add('b178-theme-polish','b179-mode-aware','b180-balanced-colour');
    hero.setAttribute('data-b180-accent',root.getAttribute('data-ac')||'default');
    hero.setAttribute('data-b180-mode',root.getAttribute('data-theme')||'auto');
    hero.setAttribute('data-b180-black',root.getAttribute('data-bk')==='on'?'true':'false');
    return true;
  }
  function boot(){
    if(!attach()){
      var tries=0;
      var timer=setInterval(function(){
        tries++;
        if(attach()||tries>=24) clearInterval(timer);
      },150);
    }
    if(typeof MutationObserver==='function'&&!observer){
      observer=new MutationObserver(function(records){
        var rootChanged=records.some(function(r){return r.target===root;});
        var cardChanged=records.some(function(r){
          return r.type==='childList' || (r.type==='attributes'&&r.target===hero);
        });
        if(rootChanged||cardChanged||!hero||!hero.isConnected) attach();
      });
      observer.observe(root,{attributes:true,attributeFilter:['data-ac','data-theme','data-bk','style']});
      observer.observe(document.body,{childList:true,subtree:true});
    }
    window.__rafiqGetMushafColorBalance=function(){
      attach();
      var style=hero?getComputedStyle(hero):null;
      var active=hero&&hero.querySelector('.b173-riwaya-option.is-current');
      return {
        ready:!!(hero&&hero.classList.contains('b180-balanced-colour')),
        accent: getComputedStyle(root).getPropertyValue('--ac').trim(),
        mode:root.getAttribute('data-theme')||'auto',
        blackBackground:root.getAttribute('data-bk')==='on',
        heroBackground:style?style.backgroundImage:null,
        activeRiwaya:active?active.getAttribute('data-b173-riw'):null,
        hafs:!!(hero&&hero.querySelector('[data-b173-riw="hafs"]')),
        warsh:!!(hero&&hero.querySelector('[data-b173-riw="warsh"]'))
      };
    };
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',boot,{once:true});
  else boot();
  document.addEventListener('rafiq:theme-changed',attach);
})();

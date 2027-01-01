/* Build 180 — calculated accent / gold / jade balance, responsive to live theme. */
(function(){
  'use strict';
  var root=document.documentElement,hero=null,observer=null,media=null;
  function parse(v){
    var s=String(v||'').trim(),m=s.match(/^#([0-9a-f]{3}|[0-9a-f]{6})$/i);
    if(m){var h=m[1];if(h.length===3)h=h.split('').map(function(x){return x+x;}).join('');return [parseInt(h.slice(0,2),16),parseInt(h.slice(2,4),16),parseInt(h.slice(4,6),16)];}
    m=s.match(/^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)/i);
    return m?[+m[1],+m[2],+m[3]]:null;
  }
  function lum(rgb){
    if(!rgb)return .18;
    var c=rgb.map(function(n){var x=Math.max(0,Math.min(255,n))/255;return x<=.04045?x/12.92:Math.pow((x+.055)/1.055,2.4);});
    return .2126*c[0]+.7152*c[1]+.0722*c[2];
  }
  function ratio(a,b){return (Math.max(a,b)+.05)/(Math.min(a,b)+.05);}
  function getMode(){
    var x=root.getAttribute('data-theme');
    if(x==='dark')return 'dark';
    if(x==='light')return 'light';
    try{return media&&media.matches?'dark':'light';}catch(e){return 'light';}
  }
  function sync(){
    hero=hero||document.querySelector('.q20-hero');
    if(!hero)return false;
    hero.classList.add('b178-theme-polish','b179-mode-aware','b180-color-balanced');
    var style=getComputedStyle(root),accent=style.getPropertyValue('--ac').trim()||'#1f7a5a';
    var l=lum(parse(accent)),white=ratio(l,1),dark=ratio(l,lum([17,29,22]));
    hero.style.setProperty('--b180-accent-ink',dark>=white?'#111d16':'#ffffff');
    hero.setAttribute('data-b180-mode',getMode());
    hero.setAttribute('data-b180-accent',root.getAttribute('data-ac')||'default');
    hero.setAttribute('data-b180-amoled',root.getAttribute('data-bk')==='on'?'true':'false');
    return true;
  }
  function boot(){
    if(!media&&typeof window.matchMedia==='function'){
      media=window.matchMedia('(prefers-color-scheme: dark)');
      if(media.addEventListener)media.addEventListener('change',sync);
      else if(media.addListener)media.addListener(sync);
    }
    if(!sync()){
      var tries=0,timer=window.setInterval(function(){tries++;if(sync()||tries>=20)window.clearInterval(timer);},150);
    }
    if(typeof MutationObserver==='function'&&!observer){
      observer=new MutationObserver(sync);
      observer.observe(root,{attributes:true,attributeFilter:['data-theme','data-ac','data-bk','style']});
    }
    window.__rafiqGetMushafColorHealth=function(){
      if(!hero)hero=document.querySelector('.q20-hero');
      var active=hero&&hero.querySelector('.b173-riwaya-option.is-current');
      return{
        ready:!!(hero&&hero.classList.contains('b180-color-balanced')),
        mode:getMode(),
        accent:getComputedStyle(root).getPropertyValue('--ac').trim(),
        gold:getComputedStyle(root).getPropertyValue('--b180-gold').trim(),
        jade:getComputedStyle(root).getPropertyValue('--b180-jade').trim(),
        amoled:root.getAttribute('data-bk')==='on',
        activeRiwaya:active?active.getAttribute('data-b173-riw'):null
      };
    };
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot,{once:true});else boot();
  document.addEventListener('rafiq:theme-changed',sync);
})();

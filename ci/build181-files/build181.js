/* Build 181 — live accent link with theme and contrast tracking. */
(function(){
  'use strict';
  var root=document.documentElement,hero=null,observer=null,bodyObserver=null,media=null;
  function parseColor(value){
    var s=String(value||'').trim(),m=s.match(/^#([0-9a-f]{3}|[0-9a-f]{6})$/i);
    if(m){var h=m[1];if(h.length===3)h=h.split('').map(function(x){return x+x;}).join('');return [parseInt(h.slice(0,2),16),parseInt(h.slice(2,4),16),parseInt(h.slice(4,6),16)];}
    m=s.match(/^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)/i);
    if(m)return [+m[1],+m[2],+m[3]];
    m=s.match(/^hsla?\(\s*([\d.]+)[,\s]+([\d.]+)%[,\s]+([\d.]+)%/i);
    if(m){
      var hsl=(+m[1]%360)/360,sat=+m[2]/100,l=+m[3]/100;
      var q=l<.5?l*(1+sat):l+sat-l*sat,p=2*l-q;
      var hue=function(t){if(t<0)t+=1;if(t>1)t-=1;if(t<1/6)return p+(q-p)*6*t;if(t<1/2)return q;if(t<2/3)return p+(q-p)*(2/3-t)*6;return p;};
      return [hue(hsl+1/3),hue(hsl),hue(hsl-1/3)].map(function(v){return Math.round(v*255);});
    }
    return null;
  }
  function luminance(value){
    var c=parseColor(value);if(!c)return .18;
    c=c.map(function(n){var x=Math.max(0,Math.min(255,n))/255;return x<=.04045?x/12.92:Math.pow((x+.055)/1.055,2.4);});
    return .2126*c[0]+.7152*c[1]+.0722*c[2];
  }
  function contrast(a,b){return (Math.max(a,b)+.05)/(Math.min(a,b)+.05);}
  function mode(){
    var choice=root.getAttribute('data-theme');
    if(choice==='dark')return 'dark';
    if(choice==='light')return 'light';
    try{return media&&media.matches?'dark':'light';}catch(e){return 'light';}
  }
  function getAccent(){
    var value=getComputedStyle(root).getPropertyValue('--ac').trim();
    if(!value&&document.body)value=getComputedStyle(document.body).getPropertyValue('--ac').trim();
    return value||'#1f7a5a';
  }
  function sync(){
    hero=hero||document.querySelector('.q20-hero');
    if(!hero)return false;
    hero.classList.add('b180-color-balanced','b181-accent-linked');
    var accent=getAccent(),lum=luminance(accent);
    var light=contrast(lum,1),dark=contrast(lum,luminance('#17231b'));
    hero.style.setProperty('--b181-accent',accent);
    hero.style.setProperty('--b181-deep','color-mix(in srgb,'+accent+' 78%,#17231b)');
    hero.style.setProperty('--b181-accent-ink',dark>=light?'#17231b':'#ffffff');
    hero.setAttribute('data-b181-mode',mode());
    hero.setAttribute('data-b181-accent',root.getAttribute('data-ac')||accent);
    hero.setAttribute('data-b181-amoled',root.getAttribute('data-bk')==='on'?'true':'false');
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
    if(typeof MutationObserver==='function'){
      if(!observer)observer=new MutationObserver(sync);
      observer.observe(root,{attributes:true,attributeFilter:['data-theme','data-ac','data-bk','style','class']});
      if(document.body){
        if(!bodyObserver)bodyObserver=new MutationObserver(sync);
        bodyObserver.observe(document.body,{attributes:true,attributeFilter:['data-ac','style','class']});
      }
    }
    window.__rafiqGetMushafAccentHealth=function(){
      if(!hero)hero=document.querySelector('.q20-hero');
      var active=hero&&hero.querySelector('.b173-riwaya-option.is-current');
      return{
        ready:!!(hero&&hero.classList.contains('b181-accent-linked')),
        accent:getAccent(),mode:mode(),amoled:root.getAttribute('data-bk')==='on',
        activeRiwaya:active?active.getAttribute('data-b173-riw'):null,
        paletteSource:'live-app-accent',derivedTints:true
      };
    };
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot,{once:true});else boot();
  document.addEventListener('rafiq:theme-changed',sync);
})();

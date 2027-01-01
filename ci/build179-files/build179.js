/* Build 179 — resolve explicit/automatic theme, update accent contrast and expose health. */
(function () {
  'use strict';
  var root = document.documentElement;
  var hero = null;
  var observer = null;
  var media = null;

  function parseColor(value) {
    var v = String(value || '').trim();
    var m = v.match(/^#([0-9a-f]{3}|[0-9a-f]{6})$/i);
    if (m) {
      var h = m[1];
      if (h.length === 3) h = h.split('').map(function (x) { return x + x; }).join('');
      return [parseInt(h.slice(0,2),16),parseInt(h.slice(2,4),16),parseInt(h.slice(4,6),16)];
    }
    m = v.match(/^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)/i);
    return m ? [Number(m[1]),Number(m[2]),Number(m[3])] : null;
  }
  function luminance(rgb) {
    if (!rgb) return 0.18;
    var c = rgb.map(function (n) {
      var x = Math.max(0,Math.min(255,n))/255;
      return x <= .04045 ? x/12.92 : Math.pow((x+.055)/1.055,2.4);
    });
    return .2126*c[0]+.7152*c[1]+.0722*c[2];
  }
  function contrast(a,b) { return (Math.max(a,b)+.05)/(Math.min(a,b)+.05); }
  function mode() {
    var explicit = root.getAttribute('data-theme');
    if (explicit === 'dark') return 'dark';
    if (explicit === 'light') return 'light';
    try { return media && media.matches ? 'dark' : 'light'; }
    catch (e) { return 'light'; }
  }
  function syncTheme() {
    hero = hero || document.querySelector('.q20-hero');
    if (!hero) return false;
    hero.classList.add('b178-theme-polish','b179-mode-aware');
    var styles = getComputedStyle(root);
    var accent = styles.getPropertyValue('--ac').trim() || '#1f7a5a';
    var accentL = luminance(parseColor(accent));
    var whiteContrast = contrast(accentL,1);
    var inkContrast = contrast(accentL,luminance([17,29,22]));
    hero.style.setProperty('--b179-accent-ink',inkContrast >= whiteContrast ? '#111d16' : '#ffffff');
    hero.setAttribute('data-b179-mode',mode());
    hero.setAttribute('data-b179-theme-choice',root.getAttribute('data-theme') || 'auto');
    hero.setAttribute('data-b179-black',root.getAttribute('data-bk') === 'on' ? 'true' : 'false');
    return true;
  }
  function boot() {
    if (!media && typeof window.matchMedia === 'function') {
      media = window.matchMedia('(prefers-color-scheme: dark)');
      if (media.addEventListener) media.addEventListener('change',syncTheme);
      else if (media.addListener) media.addListener(syncTheme);
    }
    if (!syncTheme()) {
      var attempts = 0;
      var timer = window.setInterval(function () {
        attempts++;
        if (syncTheme() || attempts >= 20) window.clearInterval(timer);
      },150);
    }
    if (typeof MutationObserver === 'function' && !observer) {
      observer = new MutationObserver(syncTheme);
      observer.observe(root,{attributes:true,attributeFilter:['data-theme','data-ac','data-bk','style']});
    }
    window.__rafiqGetMushafThemeHealth = function () {
      if (!hero) hero = document.querySelector('.q20-hero');
      var css = hero ? getComputedStyle(hero) : null;
      var active = hero && hero.querySelector('.b173-riwaya-option.is-current');
      return {
        ready:!!(hero && hero.classList.contains('b179-mode-aware')),
        mode:mode(),
        selectedMode:root.getAttribute('data-theme') || 'auto',
        blackBackground:root.getAttribute('data-bk') === 'on',
        accent:getComputedStyle(root).getPropertyValue('--ac').trim(),
        heroBackground:css ? css.backgroundColor : null,
        activeRiwaya:active ? active.getAttribute('data-b173-riw') : null,
        hasBothRiwayas:!!(hero && hero.querySelector('[data-b173-riw="hafs"]') && hero.querySelector('[data-b173-riw="warsh"]'))
      };
    };
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded',boot,{once:true});
  else boot();
  document.addEventListener('rafiq:theme-changed',syncTheme);
})();

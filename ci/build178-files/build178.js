/* Build 178 — keep the Mushaf card in sync with the app's live theme. */
(function () {
  'use strict';

  var root = document.documentElement;
  var hero = null;
  var observer = null;

  function syncTheme() {
    hero = hero || document.querySelector('.q20-hero');
    if (!hero) return false;
    hero.classList.add('b178-theme-polish');
    var styles = getComputedStyle(root);
    hero.setAttribute('data-b178-theme', root.getAttribute('data-theme') || 'auto');
    hero.setAttribute('data-b178-accent', root.getAttribute('data-ac') || 'default');
    hero.style.setProperty('--b178-live-accent', styles.getPropertyValue('--ac').trim() || '#1f7a5a');
    return true;
  }

  function boot() {
    if (!syncTheme()) return;
    if (typeof MutationObserver === 'function' && !observer) {
      observer = new MutationObserver(function (records) {
        if (records.some(function (record) {
          return record.attributeName === 'data-ac' || record.attributeName === 'data-theme' || record.attributeName === 'data-bk';
        })) syncTheme();
      });
      observer.observe(root, { attributes: true, attributeFilter: ['data-ac', 'data-theme', 'data-bk'] });
    }
    window.__rafiqGetMushafDesignHealth = function () {
      var heroStyle = getComputedStyle(hero);
      var active = hero.querySelector('.b173-riwaya-option.is-current');
      return {
        ready: hero.classList.contains('b178-theme-polish'),
        accent: getComputedStyle(root).getPropertyValue('--ac').trim(),
        accentName: hero.getAttribute('data-b178-accent'),
        theme: hero.getAttribute('data-b178-theme'),
        background: heroStyle.backgroundColor,
        activeRiwaya: active ? active.getAttribute('data-b173-riw') : null,
        hasHafs: !!hero.querySelector('[data-b173-riw="hafs"]'),
        hasWarsh: !!hero.querySelector('[data-b173-riw="warsh"]')
      };
    };
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot, { once: true });
  else boot();
  document.addEventListener('rafiq:theme-changed', syncTheme);
})();

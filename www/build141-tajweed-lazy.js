/* Build 141 — optional, lazy-loaded, offline Tajweed display. Quran text is never modified. */
(function (global) {
  'use strict';

  var data = global.RAFIQ_TAJWEED_DATA || null;
  var $ = function (id) { return global.document && global.document.getElementById(id); };
  var appRiwayah = global.RIW === 'warsh' ? 'warsh' : 'hafs';
  var isValidData = function (value) {
    return !!(value && value.version === 1 && value.riwayah === appRiwayah && value.ayahs && value.rules && value.categories);
  };
  var ready = isValidData(data);
  var enabled = false;
  var loading = false;
  var loadFailed = false;
  var waiters = [];
  var panel = null;

  try {
    enabled = typeof st !== 'undefined' && st.get('rd_tajweed', false) === true;
  } catch (_) { enabled = false; }

  function escapeHtml(value) {
    return String(value).replace(/[&<>"']/g, function (ch) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[ch];
    });
  }

  function refreshCurrentPage() {
    if (typeof global.__rafiqReaderRenderCurrent === 'function') {
      var reader = $('rd');
      if (reader && reader.classList && reader.classList.contains('b134-reader-active')) {
        global.__rafiqReaderRenderCurrent();
      }
    }
  }

  function notifyWaiters(ok) {
    var callbacks = waiters.slice();
    waiters = [];
    callbacks.forEach(function (callback) {
      try { callback(ok); } catch (_) {}
    });
  }

  function ensureData(callback) {
    if (ready) { if (callback) callback(true); return; }
    if (callback) waiters.push(callback);
    if (loading) return;
    var doc = global.document;
    if (!doc || !doc.createElement || !doc.head) {
      loading = false;
      loadFailed = true;
      syncToggle();
      notifyWaiters(false);
      return;
    }
    loading = true;
    loadFailed = false;
    syncToggle();
    var script = doc.createElement('script');
    script.async = true;
    script.src = 'tajweed-' + appRiwayah + '.js';
    script.onload = function () {
      data = global.RAFIQ_TAJWEED_DATA || null;
      ready = isValidData(data);
      loading = false;
      loadFailed = !ready;
      syncToggle();
      notifyWaiters(ready);
      if (ready && enabled) refreshCurrentPage();
    };
    script.onerror = function () {
      loading = false;
      loadFailed = true;
      syncToggle();
      notifyWaiters(false);
    };
    doc.head.appendChild(script);
  }

  function getSpans(surah, ayah) {
    if (!ready || !data) return [];
    return data.ayahs[String(surah) + ':' + String(ayah)] || [];
  }

  function decorate(surah, ayah, text) {
    var chars = Array.from(String(text));
    if (!enabled || !ready) return escapeHtml(chars.join(''));
    var spans = getSpans(surah, ayah);
    if (!spans.length) return escapeHtml(chars.join(''));
    var out = '', cursor = 0;
    for (var i = 0; i < spans.length; i++) {
      var start = Math.max(cursor, Math.max(0, Number(spans[i][0]) || 0));
      var end = Math.min(chars.length, Math.max(start, Number(spans[i][1]) || 0));
      var ruleIds = String(spans[i][2] || '').split(',').filter(function (id) {
        return !!(data.rules && data.rules[id]);
      });
      if (end <= start || !ruleIds.length) continue;
      out += escapeHtml(chars.slice(cursor, start).join(''));
      var meta = data.rules[ruleIds[0]];
      var family = meta.category || 'madd';
      out += '<span class="b141-tj b141-tj-' + escapeHtml(family) + '" data-rules="' + escapeHtml(ruleIds.join(',')) + '" tabindex="0" role="button" aria-label="' + escapeHtml(ruleIds.map(function (id) { return data.rules[id].name; }).join('، ')) + '">' + escapeHtml(chars.slice(start, end).join('')) + '</span>';
      cursor = end;
    }
    out += escapeHtml(chars.slice(cursor).join(''));
    return out;
  }

  function syncToggle() {
    var button = $('b141-tajweed-toggle');
    if (!button) return;
    button.disabled = loading;
    button.setAttribute('aria-pressed', enabled ? 'true' : 'false');
    button.textContent = loading ? 'جارٍ تحميل التجويد…' : (loadFailed ? 'إعادة تحميل التجويد' : (enabled ? 'التجويد ✓' : 'التجويد'));
    button.title = loading ? 'يتم تحميل علامات هذه الرواية محلياً' : (loadFailed ? 'تعذر التحميل؛ اضغط للمحاولة مجدداً' : (enabled ? 'إيقاف ألوان أحكام التجويد' : 'إظهار ألوان أحكام التجويد'));
  }

  function closePanel() {
    if (!panel) return;
    panel.hidden = true;
    panel.innerHTML = '';
    panel.setAttribute('aria-hidden', 'true');
  }

  function openPanel(html) {
    if (!panel) panel = $('b141-tajweed-panel');
    if (!panel) return;
    panel.innerHTML = html;
    panel.hidden = false;
    panel.setAttribute('aria-hidden', 'false');
  }

  function showRuleDetailsReady(ruleIds) {
    var unique = Array.from(new Set(String(ruleIds || '').split(',').filter(function (id) { return data.rules[id]; })));
    if (!unique.length) return;
    var html = '<div class="b141-tj-panel-head"><b>حكم التجويد</b><button type="button" class="btn" data-b141-close>إغلاق</button></div>';
    html += unique.map(function (id) {
      var rule = data.rules[id];
      return '<article class="b141-tj-detail"><span class="b141-tj-dot b141-tj-dot-' + escapeHtml(rule.category) + '"></span><div><b>' + escapeHtml(rule.name) + '</b><p>' + escapeHtml(rule.description || '') + '</p></div></article>';
    }).join('');
    html += '<p class="b141-tj-note">توضيح تعليمي مختصر؛ يُرجى اعتماد التلقي من معلّم متقن عند التطبيق.</p>';
    openPanel(html);
  }

  function showRuleDetails(ruleIds) {
    if (!ready) { ensureData(function (ok) { if (ok) showRuleDetailsReady(ruleIds); }); return; }
    showRuleDetailsReady(ruleIds);
  }

  function showLegendReady() {
    var categories = data.categories || {};
    var seen = {};
    Object.keys(data.rules).forEach(function (id) { seen[data.rules[id].category] = true; });
    var html = '<div class="b141-tj-panel-head"><b>مفتاح ألوان التجويد</b><button type="button" class="btn" data-b141-close>إغلاق</button></div>';
    Object.keys(categories).forEach(function (key) {
      if (!seen[key]) return;
      var item = categories[key];
      html += '<div class="b141-tj-legend-row"><span class="b141-tj-dot b141-tj-dot-' + escapeHtml(key) + '"></span><b>' + escapeHtml(item.label) + '</b><span>' + escapeHtml(item.description) + '</span></div>';
    });
    var coverage = data.coverage || {};
    html += '<p class="b141-tj-note">مصدر التحليل: ' + escapeHtml(data.engine || 'محرك التجويد') + ' · مطابقة النص لهذه الرواية: ' + escapeHtml(coverage.percent || 0) + '% · المواضع غير المتطابقة تُترك بلا تلوين.</p>';
    openPanel(html);
  }

  function showLegend() {
    if (!ready) { ensureData(function (ok) { if (ok) showLegendReady(); }); return; }
    showLegendReady();
  }

  function setEnabled(value) {
    if (!value) {
      enabled = false;
      try { if (typeof st !== 'undefined') st.set('rd_tajweed', false); } catch (_) {}
      syncToggle(); closePanel(); refreshCurrentPage(); return false;
    }
    if (!ready) {
      ensureData(function (ok) {
        enabled = !!ok;
        try { if (typeof st !== 'undefined') st.set('rd_tajweed', enabled); } catch (_) {}
        syncToggle(); closePanel(); refreshCurrentPage();
      });
      return false;
    }
    enabled = true;
    try { if (typeof st !== 'undefined') st.set('rd_tajweed', true); } catch (_) {}
    syncToggle(); closePanel(); refreshCurrentPage();
    return true;
  }

  function onReaderOpen() {
    if (enabled && !ready) {
      ensureData(function (ok) {
        if (!ok) {
          enabled = false;
          try { if (typeof st !== 'undefined') st.set('rd_tajweed', false); } catch (_) {}
          syncToggle();
        } else {
          refreshCurrentPage();
        }
      });
    }
  }

  function initialize() {
    panel = $('b141-tajweed-panel');
    var toggle = $('b141-tajweed-toggle');
    var legend = $('b141-tajweed-legend');
    if (toggle) toggle.addEventListener('click', function () { setEnabled(!enabled || !ready); });
    if (legend) legend.addEventListener('click', showLegend);
    if (panel) panel.addEventListener('click', function (event) {
      if (event.target && event.target.closest && event.target.closest('[data-b141-close]')) closePanel();
    });
    if (global.document) global.document.addEventListener('keydown', function (event) {
      if (event.key !== 'Enter' && event.key !== ' ') return;
      var target = event.target;
      if (target && target.classList && target.classList.contains('b141-tj')) {
        event.preventDefault();
        showRuleDetails(target.getAttribute('data-rules'));
      }
    });
    syncToggle();
  }

  global.RafiqTajweed = {
    get ready() { return ready; },
    riwayah: appRiwayah,
    decorate: decorate,
    setEnabled: setEnabled,
    onReaderOpen: onReaderOpen,
    isEnabled: function () { return enabled; },
    showRuleDetails: showRuleDetails,
    showLegend: showLegend,
    closePanel: closePanel,
    getData: function () { return data; }
  };

  if (global.document) {
    if (global.document.readyState === 'loading') global.document.addEventListener('DOMContentLoaded', initialize, { once: true });
    else initialize();
  }
})(window);

/* Build 134: full-screen Mushaf reader, reliable back navigation and clearer Qibla alignment. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var root = $('rd');

  function readerOpen() { return !!(root && root.classList.contains('b134-reader-active')); }
  if (root) {
    var syncReaderClass = function () {
      var visible = root.style.display !== 'none' && getComputedStyle(root).display !== 'none';
      root.classList.toggle('b134-reader-active', visible && root.style.display !== '');
    };
    if (window.MutationObserver) new MutationObserver(syncReaderClass).observe(root, { attributes: true, attributeFilter: ['style'] });
    syncReaderClass();
  }
  document.addEventListener('keydown', function (event) {
    if (readerOpen() && (event.key === 'Escape' || event.key === 'BrowserBack')) {
      event.preventDefault();
      var back = $('rdx');
      if (back) back.click();
    }
  }, true);
  document.addEventListener('backbutton', function (event) {
    if (!readerOpen()) return;
    if (event && event.preventDefault) event.preventDefault();
    var back = $('rdx');
    if (back) back.click();
  }, true);

  var qd = $('qd');
  var qcard = $('b133-qibla-card');
  if (qd && qcard && !$('b134-qibla-metrics')) {
    var metrics = document.createElement('div');
    metrics.id = 'b134-qibla-metrics';
    metrics.className = 'b134-qibla-metrics';
    metrics.innerHTML =
      '<div><small>زاوية القبلة</small><b id="b134-qibla-bearing">—°</b></div>' +
      '<div><small>اتجاه الهاتف</small><b id="b134-phone-heading">غير متصل</b></div>' +
      '<div class="b134-qibla-turn"><small>التوجيه</small><b id="b134-qibla-turn">شغّل البوصلة لبدء التوجيه</b></div>';
    qd.insertAdjacentElement('afterend', metrics);
    var note = $('b130-qibla-note');
    if (note) note.textContent = 'لأفضل قراءة: ضع الهاتف أفقيًا بعيدًا عن المعادن والمغناطيس، ثم حرّكه ببطء على شكل رقم 8 لمعايرة الحساس. أدر جسمك تدريجيًا حتى تصبح زاوية الانحراف قريبة من الصفر. عند عدم توفر قراءة موثوقة يبقى اتجاه القبلة المحسوب ظاهرًا دون ادعاء اتصال البوصلة.';
  }

  function norm(angle) { return ((angle % 360) + 360) % 360; }
  function signedDelta(target, current) { return norm(target - current + 180) - 180; }
  function ar(value) { return String(value).replace(/\d/g, function (digit) { return '٠١٢٣٤٥٦٧٨٩'[Number(digit)]; }); }
  window.__rafiqBuild134CompassMath = { normalize: norm, signedDelta: signedDelta };

  function paintQibla() {
    var bearingEl = $('b134-qibla-bearing');
    var headingEl = $('b134-phone-heading');
    var turnEl = $('b134-qibla-turn');
    if (!bearingEl || !headingEl || !turnEl) return;
    var bearing = Number(window.qb);
    var heading = Number(window.head);
    if (!Number.isFinite(bearing)) {
      bearingEl.textContent = 'غير متاح';
      headingEl.textContent = 'غير متصل';
      turnEl.textContent = 'تحقق من تحديد الموقع أولاً';
      return;
    }
    bearingEl.textContent = ar(Math.round(norm(bearing))) + '°';
    if (!Number.isFinite(heading) || window.compassListening !== true) {
      headingEl.textContent = 'غير متصل';
      turnEl.textContent = 'شغّل البوصلة لبدء التوجيه';
      return;
    }
    headingEl.textContent = ar(Math.round(norm(heading))) + '°';
    var delta = signedDelta(bearing, heading);
    var difference = Math.abs(delta);
    if (difference <= 4) {
      turnEl.textContent = 'أنت باتجاه القبلة ✓';
      turnEl.classList.add('is-aligned');
    } else {
      turnEl.classList.remove('is-aligned');
      var direction = delta > 0 ? 'يمينًا' : 'يسارًا';
      turnEl.textContent = 'أدر الهاتف ' + direction + ' ' + ar(Math.round(difference)) + '°';
    }
  }

  if (typeof window.qdraw === 'function' && !window.__rafiqBuild134QdrawWrapped) {
    var originalDraw = window.qdraw;
    var smoothedHeading = null;
    window.qdraw = function () {
      if (typeof window.head === 'number' && Number.isFinite(window.head)) {
        var incoming = norm(window.head);
        smoothedHeading = smoothedHeading === null ? incoming : norm(smoothedHeading + signedDelta(incoming, smoothedHeading) * 0.22);
        window.head = smoothedHeading;
      } else {
        smoothedHeading = null;
      }
      var result = originalDraw.apply(this, arguments);
      paintQibla();
      return result;
    };
    window.__rafiqBuild134QdrawWrapped = true;
  }
  paintQibla();
  if (qd && window.MutationObserver) new MutationObserver(paintQibla).observe(qd, { childList: true, characterData: true, subtree: true });
  document.addEventListener('visibilitychange', function () {
    if (!document.hidden) {
      if (typeof window.qdraw === 'function') window.qdraw();
      paintQibla();
    }
  });
  document.documentElement.setAttribute('data-build-polish', '134');
})();

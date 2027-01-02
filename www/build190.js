/* Build190: richer reading continuity, page context and accessible resume metadata. */
(function () {
  'use strict';

  var PAGE_COUNT = 604;
  var queued = false;
  var observer = null;
  var lastSignature = '';

  function arabicDigits(value) {
    return String(value).replace(/\d/g, function (digit) { return '٠١٢٣٤٥٦٧٨٩'[Number(digit)]; });
  }

  function readStored(key, fallback) {
    try {
      var raw = localStorage.getItem(key);
      return raw == null ? fallback : JSON.parse(raw);
    } catch (error) { return fallback; }
  }

  function getRiwaya() {
    return window.RIW === 'warsh' ? 'warsh' : 'hafs';
  }

  function getPosition() {
    var value = readStored('b149_reader_position_v1_' + getRiwaya(), null);
    if (!value) return null;
    var surah = Number(value.surah);
    var ayah = Number(value.ayah);
    var page = Number(value.page);
    if (!Number.isInteger(surah) || surah < 1 || surah > 114 ||
        !Number.isInteger(ayah) || ayah < 1 || ayah > 286 ||
        !Number.isInteger(page) || page < 1 || page > PAGE_COUNT ||
        value.riw !== getRiwaya()) return null;
    return { surah: surah, ayah: ayah, page: page };
  }

  function getPage(position) {
    var raw = position ? position.page : Number(readStored('rd_last', 0));
    var page = Number(raw);
    if (!Number.isFinite(page)) page = 0;
    return Math.max(0, Math.min(PAGE_COUNT, Math.floor(page)));
  }

  function getSurahName(surah) {
    try {
      var value = window.__rafiqGetSurahName && window.__rafiqGetSurahName(surah);
      if (typeof value === 'string' && value.trim()) return value.trim();
    } catch (error) { }
    return 'السورة ' + arabicDigits(surah);
  }

  function addPageChip(progress, foot) {
    if (!foot) return null;
    var chip = progress.querySelector('#b190-progress-page');
    if (!chip) {
      chip = document.createElement('span');
      chip.className = 'b190-progress-page';
      chip.id = 'b190-progress-page';
      chip.setAttribute('aria-label', 'رقم الصفحة الحالية');
      foot.insertBefore(chip, progress.querySelector('#b187-progress-remaining'));
    }
    return chip;
  }

  function addSaveNote(progress) {
    var note = progress.querySelector('#b190-progress-save-note');
    if (!note) {
      note = document.createElement('div');
      note.className = 'b190-progress-save-note';
      note.id = 'b190-progress-save-note';
      note.innerHTML = '<span aria-hidden="true">✓</span><span>آخر موضع محفوظ على جهازك</span>';
      progress.appendChild(note);
    }
    return note;
  }

  function update() {
    var card = document.querySelector('.q20-hero');
    var progress = document.getElementById('b187-reading-progress');
    if (!card || !progress) return;

    var position = getPosition();
    var page = getPage(position);
    var started = !progress.hidden && (page > 0 || !!position);
    var current = progress.querySelector('#b187-progress-current');
    var remaining = progress.querySelector('#b187-progress-remaining');
    var foot = progress.querySelector('.b187-progress-foot');
    var track = progress.querySelector('[role="progressbar"]');
    var resume = document.getElementById('q20-resume');
    var pageChip = addPageChip(progress, foot);
    var note = addSaveNote(progress);
    if (!pageChip) return;

    if (!started) {
      pageChip.textContent = 'ابدأ رحلتك';
      note.hidden = true;
      if (track) {
        track.setAttribute('aria-valuenow', '0');
        track.setAttribute('aria-valuetext', 'لم تبدأ القراءة بعد');
      }
      lastSignature = 'not-started';
      return;
    }

    var pageLabel = 'الصفحة ' + arabicDigits(page) + ' من ' + arabicDigits(PAGE_COUNT);
    pageChip.textContent = pageLabel;
    note.hidden = false;
    if (current) {
      current.setAttribute('aria-live', 'polite');
      current.setAttribute('aria-atomic', 'true');
    }
    if (remaining) {
      remaining.setAttribute('aria-label', page >= PAGE_COUNT ? 'اكتملت صفحات المصحف' :
        'عدد الصفحات المتبقية: ' + arabicDigits(PAGE_COUNT - page));
    }

    var percent = Math.max(0, Math.min(100, page / PAGE_COUNT * 100));
    if (track) {
      track.setAttribute('aria-label', 'تقدم القراءة في صفحات المصحف');
      track.setAttribute('aria-valuenow', String(page));
      track.setAttribute('aria-valuetext', pageLabel + '، ' +
        arabicDigits(Math.round(percent)) + ' بالمائة، ' +
        (page >= PAGE_COUNT ? 'أتممت صفحات المصحف' : 'متبقي ' + arabicDigits(PAGE_COUNT - page) + ' صفحة'));
    }

    if (resume) {
      var fullLabel = position
        ? 'استكمال القراءة من سورة ' + getSurahName(position.surah) + '، الآية ' +
          arabicDigits(position.ayah) + '، الصفحة ' + arabicDigits(page)
        : 'استكمال القراءة من الصفحة ' + arabicDigits(page);
      resume.setAttribute('aria-label', fullLabel);
      resume.setAttribute('title', fullLabel);
      resume.setAttribute('aria-describedby', 'b190-progress-save-note');
    }

    progress.setAttribute('aria-label', position
      ? 'موضع القراءة المحفوظ: سورة ' + getSurahName(position.surah) + '، الآية ' +
        arabicDigits(position.ayah) + '، الصفحة ' + arabicDigits(page) + ' من ' + arabicDigits(PAGE_COUNT)
      : 'متابعة القراءة من الصفحة ' + arabicDigits(page) + ' من ' + arabicDigits(PAGE_COUNT));

    var signature = [getRiwaya(), page, position ? position.surah : 0, position ? position.ayah : 0].join(':');
    if (signature !== lastSignature) {
      card.setAttribute('data-b190-reading-state', 'saved');
      card.setAttribute('data-b190-page', String(page));
      card.setAttribute('data-b190-riwaya', getRiwaya());
      lastSignature = signature;
    }
  }

  function schedule() {
    if (queued) return;
    queued = true;
    var run = function () {
      queued = false;
      update();
    };
    if (window.requestAnimationFrame) window.requestAnimationFrame(run);
    else window.setTimeout(run, 24);
  }

  [
    'rafiqmushafpagechange',
    'rafiqriwayachange',
    'rafiqmushafclosed',
    'rafiqmushafayahfocus',
    'rafiqmushafpositionchange'
  ].forEach(function (name) { document.addEventListener(name, schedule); });

  window.addEventListener('storage', schedule);
  window.addEventListener('focus', schedule);
  document.addEventListener('visibilitychange', function () { if (!document.hidden) schedule(); });
  document.addEventListener('rafiq:theme-changed', schedule);

  if (typeof MutationObserver === 'function' && document.body) {
    observer = new MutationObserver(function (records) {
      for (var i = 0; i < records.length; i += 1) {
        var nodes = records[i].addedNodes;
        for (var j = 0; j < nodes.length; j += 1) {
          var node = nodes[j];
          if (node.nodeType !== 1) continue;
          if ((node.matches && (node.matches('.q20-hero') || node.matches('#b187-reading-progress'))) ||
              (node.querySelector && (node.querySelector('.q20-hero') || node.querySelector('#b187-reading-progress')))) {
            schedule();
            return;
          }
        }
      }
    });
    observer.observe(document.body, { childList: true, subtree: true });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', schedule, { once: true });
  } else {
    schedule();
  }

  window.__rafiqGetBuild190ReadingContinuity = function () {
    var progress = document.getElementById('b187-reading-progress');
    var track = progress && progress.querySelector('[role="progressbar"]');
    var pageChip = document.getElementById('b190-progress-page');
    return {
      ready: !!(progress && pageChip),
      page: track ? Number(track.getAttribute('aria-valuenow') || 0) : 0,
      pageLabel: pageChip ? pageChip.textContent : '',
      riwaya: getRiwaya(),
      state: document.querySelector('.q20-hero')?.getAttribute('data-b190-reading-state') || 'none'
    };
  };
})();

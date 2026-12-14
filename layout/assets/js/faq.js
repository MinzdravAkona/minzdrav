/* Аккордеон тем, вкладки тем, поиск и адресная строка — страница «Часто задаваемые вопросы» */
(function () {
  'use strict';

  document.documentElement.classList.add('wselect-anim-native');

  var accs = Array.prototype.slice.call(document.querySelectorAll('[data-acc]'));
  var input = document.querySelector('.fsearch__inp');

  /* ================= раскрытие/сворачивание тем ================= */
  function setOpen(acc, open, silent) {
    var btn = acc.querySelector('.ftopic__head');
    var body = acc.querySelector('.ftopic__body');
    if (!btn || !body) return;
    btn.setAttribute('aria-expanded', String(open));
    body.hidden = !open;
    acc.classList.toggle('is-open', open);
    if (!silent) syncHash(acc, open);
  }

  /* ================= адресная строка ================= */
  function syncHash(acc, open) {
    var id = acc.id;
    if (!id) return;
    var hash = open ? '#' + id : '';
    if (location.hash === hash) return;
    if (history.pushState) {
      history.pushState(null, '', location.pathname + location.search + hash);
    } else {
      location.hash = hash;
    }
    /* при клике страницу не прокручиваем — плашка уже на экране */
  }

  function openFromHash() {
    var id = (location.hash || '').replace('#', '');
    accs.forEach(function (acc) {
      setOpen(acc, acc.id === id, true);
    });
    if (id) {
      var target = document.getElementById(id);
      if (target) {
        setTimeout(function () {
          target.scrollIntoView({ block: 'start' });
        }, 60);
      }
    }
  }

  accs.forEach(function (acc) {
    var btn = acc.querySelector('.ftopic__head');
    if (!btn) return;
    btn.addEventListener('click', function () {
      var isOpen = btn.getAttribute('aria-expanded') === 'true';
      setOpen(acc, !isOpen, false);
    });
  });

  window.addEventListener('hashchange', openFromHash);
  window.addEventListener('popstate', openFromHash);

  /* ================= вопросы (один открытый) ================= */
  var detailsList = Array.prototype.slice.call(document.querySelectorAll('.fitem'));

  detailsList.forEach(function (d) {
    d.addEventListener('toggle', function () {
      if (!d.open) return;
      detailsList.forEach(function (other) {
        if (other !== d && other.open) other.open = false;
      });
    });
  });

  /* ================= вкладки внутри каждой темы ================= */
  function initTabs(panel) {
    var tabs = Array.prototype.slice.call(panel.querySelectorAll('.ftab'));
    var sections = Array.prototype.slice.call(panel.querySelectorAll('.fsec'));
    var miss = panel.querySelector('.fmiss');
    if (!tabs.length) return;

    function applyTopic(topic) {
      sections.forEach(function (sec) {
        var show = topic === 'all' || sec.getAttribute('data-topic') === topic;
        sec.hidden = !show;
      });
      if (input) applySearch(panel, input.value);
    }

    tabs.forEach(function (tab) {
      tab.addEventListener('click', function () {
        tabs.forEach(function (t) { t.setAttribute('aria-selected', 'false'); });
        tab.setAttribute('aria-selected', 'true');
        applyTopic(tab.getAttribute('data-topic') || 'all');
      });
    });

    applyTopic('all');
  }

  /* ================= поиск ================= */
  function applySearch(panel, q) {
    var query = (q || '').trim().toLowerCase();
    var items = panel.querySelectorAll('.fitem');
    var sections = panel.querySelectorAll('.fsec');
    var miss = panel.querySelector('.fmiss');
    var visible = 0;

    Array.prototype.forEach.call(items, function (d) {
      var match = !query || d.textContent.toLowerCase().indexOf(query) !== -1;
      d.hidden = !match;
      if (match) visible++;
    });

    Array.prototype.forEach.call(sections, function (sec) {
      if (sec.hidden) return;
      var list = sec.querySelectorAll('.fitem');
      var any = Array.prototype.some.call(list, function (i) { return !i.hidden; });
      sec.style.display = any ? '' : 'none';
    });

    if (miss) miss.hidden = query ? visible === 0 : false;
  }

  if (input) {
    input.addEventListener('input', function () {
      accs.forEach(function (acc) {
        var body = acc.querySelector('.ftopic__body');
        if (body && !body.hidden) applySearch(acc, input.value);
      });
    });
  }

  /* ================= старт ================= */
  accs.forEach(initTabs);
  if (location.hash) {
    openFromHash();
  } else {
    accs.forEach(function (acc) { setOpen(acc, false, true); });
  }
})();

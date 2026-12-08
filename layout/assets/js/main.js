/* =========================================================
   РКЦЗ СО — интерактив главной
   Без зависимостей. Страница работает и без JS.
   ========================================================= */
(function () {
  'use strict';

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- 1. Меню-бургер (только телефон) ---------- */
  var burger = document.querySelector('[data-burger]');
  var menu = document.getElementById('menu');

  if (burger && menu) {
    function setMenu(open) {
      menu.classList.toggle('is-open', open);
      burger.setAttribute('aria-expanded', String(open));
      burger.setAttribute('aria-label', open ? 'Закрыть меню' : 'Открыть меню');
      document.body.classList.toggle('menu-open', open);
      document.body.classList.toggle('is-locked', open);
    }

    burger.addEventListener('click', function () {
      setMenu(!menu.classList.contains('is-open'));
    });

    menu.addEventListener('click', function (e) {
      if (e.target.closest('a')) setMenu(false);
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && menu.classList.contains('is-open')) {
        setMenu(false);
        burger.focus();
      }
    });

    // На широком экране меню не должно оставаться «открытым»
    window.addEventListener('resize', function () {
      if (window.innerWidth >= 769) setMenu(false);
    });
  }

  /* ---------- 1.5. Поиск на телефоне: тап раскрывает поле ---------- */
  var searchForm = document.querySelector('.search');
  var topRight = document.querySelector('.top__right');

  if (searchForm && topRight) {
    var searchInput = searchForm.querySelector('input');

    function closeSearch() {
      searchForm.classList.remove('is-open');
      topRight.classList.remove('search-open');
    }

    searchForm.addEventListener('click', function (e) {
      if (window.innerWidth >= 769) {
        // на десктопе поле всегда на виду: клик по нему (в том числе по иконке)
        // ставит курсор в поле, а пустой запрос не отправляем
        if (!searchInput.value.trim()) e.preventDefault();
        searchInput.focus();
        return;
      }
      if (!searchForm.classList.contains('is-open')) {
        e.preventDefault();
        searchForm.classList.add('is-open');
        topRight.classList.add('search-open');
        searchInput.focus();
      }
    });

    // сворачиваем, если ушли из пустого поля
    searchInput.addEventListener('blur', function () {
      if (!searchInput.value.trim()) closeSearch();
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && searchForm.classList.contains('is-open')) {
        closeSearch();
        searchInput.blur();
      }
    });

    window.addEventListener('resize', function () {
      if (window.innerWidth >= 769) closeSearch();
    });
  }

  /* ---------- 1.6. Тень у зафиксированной шапки ---------- */
  var topBarEl = document.querySelector('.top');
  if (topBarEl) {
    var onScroll = function () {
      topBarEl.classList.toggle('is-stuck', window.scrollY > 4);
    };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
  }

  /* ---------- 2. Слайдер баннеров ---------- */
  var track = document.querySelector('[data-slider]');
  var dotsWrap = document.querySelector('[data-slider-dots]');

  if (track && dotsWrap) {
    var slides = Array.prototype.slice.call(track.children);
    var current = 0;
    var timer = null;

    slides.forEach(function (_, i) {
      var dot = document.createElement('button');
      dot.type = 'button';
      dot.setAttribute('aria-label', 'Анонс ' + (i + 1));
      dot.addEventListener('click', function () { go(i); restart(); });
      dotsWrap.appendChild(dot);
    });

    function paint() {
      Array.prototype.forEach.call(dotsWrap.children, function (d, i) {
        d.classList.toggle('is-active', i === current);
        d.setAttribute('aria-current', i === current ? 'true' : 'false');
      });
    }

    function go(i) {
      current = (i + slides.length) % slides.length;
      var slide = slides[current];
      track.scrollTo({
        left: slide.offsetLeft - track.offsetLeft,
        behavior: reduceMotion ? 'auto' : 'smooth'
      });
      paint();
    }

    var tick;
    track.addEventListener('scroll', function () {
      clearTimeout(tick);
      tick = setTimeout(function () {
        var idx = 0, min = Infinity;
        slides.forEach(function (s, i) {
          var d = Math.abs(s.offsetLeft - track.offsetLeft - track.scrollLeft);
          if (d < min) { min = d; idx = i; }
        });
        if (idx !== current) { current = idx; paint(); }
      }, 90);
    }, { passive: true });

    function restart() {
      clearInterval(timer);
      if (reduceMotion || slides.length < 2) return;
      timer = setInterval(function () { go(current + 1); }, 7000);
    }

    document.addEventListener('visibilitychange', function () {
      if (document.hidden) { clearInterval(timer); } else { restart(); }
    });

    paint();
    restart();
  }

  /* ---------- 3. Плавные якоря ---------- */
  document.addEventListener('click', function (e) {
    var link = e.target.closest('a[href^="#"]');
    if (!link) return;
    var id = link.getAttribute('href');
    if (!id || id === '#') return;
    var target = document.querySelector(id);
    if (!target) return;
    e.preventDefault();
    // учитываем высоту зафиксированной шапки, иначе блок уезжает под неё
    var topBar = document.querySelector('.top');
    var offset = (topBar ? topBar.offsetHeight : 0) + 8;
    var top = target.getBoundingClientRect().top + window.scrollY - offset;
    window.scrollTo({ top: top, behavior: reduceMotion ? 'auto' : 'smooth' });
    try { history.replaceState(null, '', id); } catch (err) { /* file:// и подобные */ }
  });

  /* ---------- 4. Активный пункт меню ---------- */
  // Несколько пунктов ведут на одну секцию (#support), поэтому подсвечиваем
  // выбранный пункт, а не «текущий по скроллу» — иначе горит сразу пять.
  var navLinks = [].slice.call(document.querySelectorAll('.nav-row a[href^="#"]'));

  function setCurrent(hash) {
    navLinks.forEach(function (a) {
      var on = !!hash && a.getAttribute('href') === hash;
      a.classList.toggle('is-current', on);
      if (on) { a.setAttribute('aria-current', 'true'); } else { a.removeAttribute('aria-current'); }
    });
  }

  setCurrent(location.hash);
  document.addEventListener('click', function (e) {
    var link = e.target.closest('.nav-row a[href^="#"]');
    if (link) setCurrent(link.getAttribute('href'));
  });
})();

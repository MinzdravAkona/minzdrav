/* =========================================================
   Страница «Вебинары»
   1) плавное раскрытие фильтров
   2) листание архива — слайдер как в Swiper
   ========================================================= */
(function () {
  var details = document.querySelectorAll('details.wselect');
  if (!details.length) return;

  // Если браузер умеет плавно анимировать ::details-content — отдаём всё CSS
  var native = typeof CSS !== 'undefined' && CSS.supports &&
    CSS.supports('interpolate-size', 'allow-keywords');

  if (native) {
    document.documentElement.classList.add('wselect-anim-native');
    return;
  }

  var DURATION = 260;
  var EASING = 'cubic-bezier(0.4, 0, 0.2, 1)';

  details.forEach(function (item) {
    var head = item.querySelector('.wselect__head');
    var list = item.querySelector('.wselect__list');
    if (!head || !list) return;

    var busy = false;

    head.addEventListener('click', function (event) {
      event.preventDefault();
      if (busy) return;
      busy = true;

      if (item.open) {
        var startHeight = list.offsetHeight;
        list.style.overflow = 'clip';
        list.style.height = startHeight + 'px';
        list.style.opacity = '1';

        requestAnimationFrame(function () {
          list.style.transition = 'height ' + DURATION + 'ms ' + EASING +
            ', opacity ' + Math.round(DURATION * 0.5) + 'ms ' + EASING;
          list.style.height = '0px';
          list.style.opacity = '0';
        });

        setTimeout(function () {
          item.open = false;
          list.style.cssText = '';
          busy = false;
        }, DURATION);
      } else {
        item.open = true;
        var endHeight = list.scrollHeight;

        list.style.overflow = 'clip';
        list.style.height = '0px';
        list.style.opacity = '0';

        requestAnimationFrame(function () {
          list.style.transition = 'height ' + DURATION + 'ms ' + EASING +
            ', opacity ' + Math.round(DURATION * 0.6) + 'ms ' + EASING;
          list.style.height = endHeight + 'px';
          list.style.opacity = '1';
        });

        setTimeout(function () {
          list.style.cssText = '';
          busy = false;
        }, DURATION);
      }
    });
  });
})();

/* =========================================================
   Архив вебинаров: слайдер на 14 страниц по 3 записи
   ========================================================= */
(function () {
  var slider = document.getElementById('archive-slider');
  if (!slider) return;

  var track = slider.querySelector('.wslider__track');
  var prevBtn = document.querySelector('.wpager__btn--prev');
  var nextBtn = document.querySelector('.wpager__btn--next');
  var counter = document.querySelector('.wpager__now');
  if (!track || !prevBtn || !nextBtn || !counter) return;

  var TOTAL = 14;
  var PER_PAGE = 3;

  var TITLES = [
    'Название длинное достаточно',
    'Наставничество в медицинской организации',
    'Как подготовить кадровый резерв',
    'Профессиональное развитие среднего персонала',
    'Аттестация: отвечаем на частые вопросы',
    'Работа с молодыми специалистами',
    'Развитие команд в медицинских учреждениях',
    'Практика наставничества: разбор кейсов'
  ];
  var TIMES = ['58:20', '41:10', '1:12:05', '27:44'];

  var items = [];
  for (var i = 0; i < TOTAL * PER_PAGE; i++) {
    items.push({
      time: TIMES[i % TIMES.length],
      date: '20.11.2026',
      title: TITLES[i % TITLES.length],
      speaker: 'Спикер'
    });
  }

  function card(item) {
    var li = document.createElement('li');

    var link = document.createElement('a');
    link.className = 'wcard';
    link.href = '#';

    var thumb = document.createElement('span');
    thumb.className = 'wcard__thumb';

    var img = document.createElement('img');
    img.src = 'assets/img/webinars/thumb.webp';
    img.alt = '';
    img.width = 345;
    img.height = 218;
    img.loading = 'lazy';
    img.draggable = false;

    var play = document.createElement('span');
    play.className = 'wcard__play';
    play.innerHTML = '<svg viewBox="0 0 39 44"><path d="M8 8 31 22 8 36Z" fill="currentColor" stroke="currentColor" stroke-width="10" stroke-linejoin="round"/></svg>';

    thumb.appendChild(img);
    thumb.appendChild(play);

    var meta = document.createElement('span');
    meta.className = 'wcard__meta';
    var t = document.createElement('span');
    t.textContent = item.time;
    var d = document.createElement('span');
    d.textContent = item.date;
    meta.appendChild(t);
    meta.appendChild(d);

    var title = document.createElement('span');
    title.className = 'wcard__t';
    title.textContent = item.title;

    var speaker = document.createElement('span');
    speaker.className = 'wcard__s';
    speaker.textContent = item.speaker;

    link.appendChild(thumb);
    link.appendChild(meta);
    link.appendChild(title);
    link.appendChild(speaker);
    li.appendChild(link);
    return li;
  }

  // пересобираем ленту: количество карточек в слайде зависит от раскладки
  // (десктоп — 3 в ряд, планшет/бургер — 4 карточки: 2×2, телефон — 3)
  var ITEMS_COUNT = 42;

  function perPage() {
    var mq = window.matchMedia('(min-width: 601px) and (max-width: 1199px)');
    return mq.matches ? 4 : 3;
  }

  var pages = 0;
  var currentPerPage = 0;

  function buildSlides() {
    var pp = perPage();
    currentPerPage = pp;
    pages = Math.ceil(ITEMS_COUNT / pp);

    track.textContent = '';
    for (var p = 0; p < pages; p++) {
      var slide = document.createElement('div');
      slide.className = 'wslider__slide';
      var ul = document.createElement('ul');
      ul.className = 'wgrid' + (pp === 4 ? ' wgrid--quad' : '');
      for (var k = p * pp; k < (p + 1) * pp; k++) {
        if (items[k]) ul.appendChild(card(items[k]));
      }
      slide.appendChild(ul);
      track.appendChild(slide);
    }

    index = 0;
    apply(false);
  }

  var index = 0;

  function apply(animate) {
    track.style.transition = animate ? '' : 'none';
    track.style.transform = 'translate3d(' + (-index * 100) + '%, 0, 0)';
    if (!animate) {
      // возвращаем CSS-переход после мгновенного перескока
      void track.offsetWidth;
      track.style.transition = '';
    }
    counter.textContent = (index + 1) + '/' + pages;
    prevBtn.disabled = index === 0;
    nextBtn.disabled = index === pages - 1;
    slider.setAttribute('data-index', String(index));
  }

  function go(delta) {
    var next = index + delta;
    if (next < 0 || next > pages - 1) return;
    index = next;
    apply(true);
  }

  prevBtn.addEventListener('click', function () { go(-1); });
  nextBtn.addEventListener('click', function () { go(1); });

  // свайп мышью/пальцем
  var startX = 0;
  var startY = 0;
  var dragging = false;
  var moved = 0;
  var width = 0;

  slider.addEventListener('pointerdown', function (e) {
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    dragging = true;
    moved = 0;
    startX = e.clientX;
    startY = e.clientY;
    width = slider.clientWidth || 1;
    track.style.transition = 'none';
  });

  slider.addEventListener('pointermove', function (e) {
    if (!dragging) return;
    var dx = e.clientX - startX;
    var dy = e.clientY - startY;
    if (!moved && Math.abs(dx) < 6) return;       // короткое движение — это клик
    if (!moved && Math.abs(dy) > Math.abs(dx)) {  // вертикальный жест — пусть скроллит страницу
      dragging = false;
      track.style.transition = '';
      apply(true);
      return;
    }
    moved = dx;
    var percent = (-index * 100) + (dx / width) * 100;
    track.style.transform = 'translate3d(' + percent + '%, 0, 0)';
    e.preventDefault();
  });

  function endDrag() {
    if (!dragging) return;
    dragging = false;
    track.style.transition = '';
    if (Math.abs(moved) > width * 0.12) {
      go(moved < 0 ? 1 : -1);
    } else {
      apply(true);
    }
    moved = 0;
  }

  slider.addEventListener('pointerup', endDrag);
  slider.addEventListener('pointercancel', endDrag);
  slider.addEventListener('pointerleave', endDrag);

  // карточки ведут «в никуда» — чтобы клик не прыгал в начало страницы
  document.addEventListener('click', function (event) {
    var link = event.target.closest('a.wcard');
    if (link && link.getAttribute('href') === '#') event.preventDefault();
  });

  // поддержка клавиатуры
  slider.setAttribute('tabindex', '0');
  slider.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowRight') { go(1); e.preventDefault(); }
    if (e.key === 'ArrowLeft') { go(-1); e.preventDefault(); }
  });

  // при смене раскладки пересобираем ленту (3 карточки ↔ 4 карточки)
  var resizeTimer = null;
  var mqTablet = window.matchMedia('(min-width: 601px) and (max-width: 1199px)');

  function onBreakpointChange() {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(function () {
      if (perPage() !== currentPerPage) buildSlides();
    }, 150);
  }

  if (mqTablet.addEventListener) mqTablet.addEventListener('change', onBreakpointChange);
  else if (mqTablet.addListener) mqTablet.addListener(onBreakpointChange);

  buildSlides();
})();

/* =========================================================
   Модальное окно с видео (открывается по клику на превью)
   ========================================================= */
(function () {
  var modal = document.getElementById('video-modal');
  if (!modal) return;

  var video = modal.querySelector('.wmodal__video');
  var closeBtn = modal.querySelector('.wmodal__close');
  var lastFocused = null;

  function open() {
    lastFocused = document.activeElement;
    modal.hidden = false;
    document.body.classList.add('is-locked');
    if (video) {
      try { video.currentTime = 0; } catch (e) {}
      var playPromise = video.play();
      if (playPromise && playPromise.catch) playPromise.catch(function () {});
    }
    if (closeBtn) closeBtn.focus();
  }

  function close() {
    modal.hidden = true;
    document.body.classList.remove('is-locked');
    if (video) video.pause();
    if (lastFocused && lastFocused.focus) lastFocused.focus();
  }

  // клик по любой карточке с превью открывает окно
  document.addEventListener('click', function (event) {
    var card = event.target.closest('a.wcard');
    if (!card) return;
    event.preventDefault();
    open();
  });

  modal.addEventListener('click', function (event) {
    if (event.target.closest('[data-close]')) close();
  });

  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape' && !modal.hidden) close();
  });
})();

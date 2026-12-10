/* =========================================================
   Плавное раскрытие фильтров на странице «Вебинары»
   Современные браузеры анимируют через CSS (::details-content),
   остальные — через этот скрипт (анимация высоты списка)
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
   Листание архива вебинаров (14 страниц по 3 записи)
   ========================================================= */
(function () {
  var grid = document.getElementById('archive-grid');
  if (!grid) return;

  var prevBtn = document.querySelector('.wpager__btn--prev');
  var nextBtn = document.querySelector('.wpager__btn--next');
  var counter = document.querySelector('.wpager__now');
  if (!prevBtn || !nextBtn || !counter) return;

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

  // готовим 14 страниц по 3 записи
  var items = [];
  for (var i = 0; i < TOTAL * PER_PAGE; i++) {
    items.push({
      time: TIMES[i % TIMES.length],
      date: '20.11.2026',
      title: TITLES[i % TITLES.length],
      speaker: 'Спикер'
    });
  }

  var page = 1;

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

    var play = document.createElement('span');
    play.className = 'wcard__play';
    play.innerHTML = '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M18 12.5v23l19-11.5z" fill="#fff"/></svg>';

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

  function render(animate, dir) {
    var start = (page - 1) * PER_PAGE;

    function paint() {
      grid.textContent = '';
      for (var k = start; k < start + PER_PAGE; k++) {
        if (items[k]) grid.appendChild(card(items[k]));
      }
      counter.textContent = page + '/' + TOTAL;
      prevBtn.disabled = page === 1;
      nextBtn.disabled = page === TOTAL;
    }

    if (!animate) {
      paint();
      return;
    }

    // листание: старая страница уезжает, новая приезжает с другой стороны
    var shift = 44;
    var OUT = 190;
    var IN = 300;

    grid.style.transition = 'opacity ' + OUT + 'ms ease, transform ' + OUT + 'ms ease';
    grid.style.opacity = '0';
    grid.style.transform = 'translateX(' + (dir > 0 ? -shift : shift) + 'px)';

    setTimeout(function () {
      paint();
      grid.style.transition = 'none';
      grid.style.transform = 'translateX(' + (dir > 0 ? shift : -shift) + 'px)';

      // карточки въезжают по очереди
      grid.classList.remove('is-entering');
      void grid.offsetWidth;
      grid.classList.add('is-entering');

      requestAnimationFrame(function () {
        grid.style.transition = 'opacity ' + IN + 'ms ease, transform ' + IN + 'ms cubic-bezier(0.2, 0.7, 0.3, 1)';
        grid.style.opacity = '1';
        grid.style.transform = 'translateX(0)';
      });

      setTimeout(function () {
        grid.classList.remove('is-entering');
      }, IN + 200);
    }, OUT);
  }

  prevBtn.addEventListener('click', function () {
    if (page > 1) {
      page -= 1;
      render(true, -1);
    }
  });

  nextBtn.addEventListener('click', function () {
    if (page < TOTAL) {
      page += 1;
      render(true, 1);
    }
  });

  // карточки ведут «в никуда» — чтобы клик не прыгал в начало страницы
  document.addEventListener('click', function (event) {
    var link = event.target.closest('a.wcard');
    if (link && link.getAttribute('href') === '#') event.preventDefault();
  });

  render(false);
})();

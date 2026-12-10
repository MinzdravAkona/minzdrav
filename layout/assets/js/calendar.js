/* =========================================================
   Страница «Календарь мероприятий»: листание архивов по 2 превью
   ========================================================= */
(function () {
  var sliders = document.querySelectorAll('.cslider');
  if (!sliders.length) return;

  var PER_PAGE = 2;
  var TOTAL = 14;

  var TITLES = [
    'Длинное название мероприятия предстоящего',
    'Наставничество в медицинской организации',
    'Как подготовить кадровый резерв',
    'Профессиональное развитие среднего персонала',
    'Аттестация: отвечаем на частые вопросы'
  ];
  var DATES = [
    '12 декабря 2026, 10:00–15:00',
    '18 января 2027, 11:00–16:00',
    '3 февраля 2027, 09:30–14:00',
    '21 марта 2027, 10:00–13:00',
    '7 апреля 2027, 10:00–15:00'
  ];

  function card(title, date) {
    var li = document.createElement('li');
    li.className = 'citem citem--archive';

    var art = document.createElement('article');
    art.className = 'ccard';

    var h = document.createElement('h4');
    h.className = 'ccard__t';
    h.textContent = title;

    var d = document.createElement('p');
    d.className = 'ccard__date';
    d.textContent = date;

    var actions = document.createElement('div');
    actions.className = 'cactions';
    ['Материалы', 'Запись'].forEach(function (label) {
      var a = document.createElement('a');
      a.className = 'cbtn cbtn--oncard';
      a.href = '#';
      a.textContent = label;
      actions.appendChild(a);
    });

    art.appendChild(h);
    art.appendChild(d);
    art.appendChild(actions);
    li.appendChild(art);
    return li;
  }

  sliders.forEach(function (slider, sIndex) {
    var track = slider.querySelector('.cslider__track');
    var pager = slider.querySelector('.wpager');
    if (!track || !pager) return;

    var prevBtn = pager.querySelector('.wpager__btn--prev');
    var nextBtn = pager.querySelector('.wpager__btn--next');
    var counter = pager.querySelector('.wpager__now');

    // пересобираем ленту: 14 слайдов по 2 карточки
    track.textContent = '';
    for (var p = 0; p < TOTAL; p++) {
      var slide = document.createElement('div');
      slide.className = 'cslider__slide';
      var ul = document.createElement('ul');
      ul.className = 'cgrid';
      for (var k = 0; k < PER_PAGE; k++) {
        var n = p * PER_PAGE + k + sIndex * 3;
        ul.appendChild(card(TITLES[n % TITLES.length], DATES[n % DATES.length]));
      }
      slide.appendChild(ul);
      track.appendChild(slide);
    }

    var index = 0;

    function apply(animate) {
      track.style.transition = animate ? '' : 'none';
      track.style.transform = 'translate3d(' + (-index * 100) + '%, 0, 0)';
      if (!animate) {
        void track.offsetWidth;
        track.style.transition = '';
      }
      counter.textContent = (index + 1) + '/' + TOTAL;
      prevBtn.disabled = index === 0;
      nextBtn.disabled = index === TOTAL - 1;
    }

    function go(delta) {
      var next = index + delta;
      if (next < 0 || next > TOTAL - 1) return;
      index = next;
      apply(true);
    }

    prevBtn.addEventListener('click', function () { go(-1); });
    nextBtn.addEventListener('click', function () { go(1); });

    // свайп
    var startX = 0, startY = 0, dragging = false, moved = 0, width = 0;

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
      if (!moved && Math.abs(dx) < 6) return;
      if (!moved && Math.abs(dy) > Math.abs(dx)) {
        dragging = false;
        track.style.transition = '';
        apply(true);
        return;
      }
      moved = dx;
      track.style.transform = 'translate3d(' + ((-index * 100) + (dx / width) * 100) + '%, 0, 0)';
      e.preventDefault();
    });

    function endDrag() {
      if (!dragging) return;
      dragging = false;
      track.style.transition = '';
      if (Math.abs(moved) > width * 0.12) go(moved < 0 ? 1 : -1);
      else apply(true);
      moved = 0;
    }

    slider.addEventListener('pointerup', endDrag);
    slider.addEventListener('pointercancel', endDrag);
    slider.addEventListener('pointerleave', endDrag);

    apply(false);
  });

  // карточки ведут «в никуда»
  document.addEventListener('click', function (event) {
    var link = event.target.closest('a.cbtn[href="#"]');
    if (link) event.preventDefault();
  });
})();

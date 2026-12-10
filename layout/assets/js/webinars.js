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

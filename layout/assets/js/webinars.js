/* =========================================================
   Плавное раскрытие фильтров на странице «Вебинары»
   ========================================================= */
(function () {
  var details = document.querySelectorAll('details.wselect');
  if (!details.length) return;

  var DURATION = 320;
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
        // закрываем: от текущей высоты к нулю
        var startHeight = list.offsetHeight;
        list.style.overflow = 'hidden';
        list.style.height = startHeight + 'px';
        list.style.opacity = '1';

        requestAnimationFrame(function () {
          list.style.transition = 'height ' + DURATION + 'ms ' + EASING +
            ', opacity ' + Math.round(DURATION * 0.7) + 'ms ' + EASING;
          list.style.height = '0px';
          list.style.opacity = '0';
        });

        setTimeout(function () {
          item.open = false;
          list.style.cssText = '';
          busy = false;
        }, DURATION);
      } else {
        // раскрываем: сначала открываем, затем анимируем высоту
        item.open = true;
        var endHeight = list.scrollHeight;

        list.style.overflow = 'hidden';
        list.style.height = '0px';
        list.style.opacity = '0';

        requestAnimationFrame(function () {
          list.style.transition = 'height ' + DURATION + 'ms ' + EASING +
            ', opacity ' + Math.round(DURATION * 0.8) + 'ms ' + EASING;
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

/* Интерактивная карта Яндекса в подвале.
   Настройки приходят из CMS через data-атрибуты контейнера.
   Внешние скрипты и реклама виджета не используются — только JS API. */
(function () {
    function parseCoords(value) {
        return String(value || "")
            .split(",")
            .map(function (part) {
                return parseFloat(part.trim().replace(",", "."));
            });
    }

    function init() {
        var el = document.getElementById("yandex-map");
        if (!el || !window.ymaps) {
            return;
        }

        var center = parseCoords(el.dataset.center);
        if (center.length < 2 || isNaN(center[0]) || isNaN(center[1])) {
            return;
        }
        var marker = parseCoords(el.dataset.marker || el.dataset.center);
        var zoom = parseInt(el.dataset.zoom, 10) || 17;

        window.ymaps.ready(function () {
            var map = new window.ymaps.Map(el, {
                center: [center[1], center[0]],
                zoom: zoom,
                controls: ["zoomControl"]
            }, {
                suppressMapOpenBlock: true,
                yandexMapDisablePoiInteractivity: true
            });

            map.geoObjects.add(new window.ymaps.Placemark([marker[1], marker[0]], {}, {
                preset: "islands#redIcon"
            }));

            if (el.dataset.link) {
                map.events.add("click", function () {
                    window.open(el.dataset.link, "_blank", "noopener");
                });
            }
        });
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", init);
    } else {
        init();
    }
})();

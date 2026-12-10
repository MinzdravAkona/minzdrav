/* Интерактивная карта Яндекса в подвале.
   Настройки приходят из CMS через data-атрибуты контейнера.
   Если JS API не загрузился (нет сети, неверный ключ, ограничение по referer),
   автоматически подставляется статическая карта — без рекламы и внешних виджетов. */
(function () {
    function parseCoords(value) {
        return String(value || "")
            .split(",")
            .map(function (part) {
                return parseFloat(part.trim().replace(",", "."));
            });
    }

    function useStaticFallback(el) {
        if (!el || !el.dataset.staticSrc || el.dataset.fallbackDone) {
            return;
        }
        el.dataset.fallbackDone = "1";
        var img = document.createElement("img");
        img.className = "map";
        img.src = el.dataset.staticSrc;
        img.width = 508;
        img.height = 301;
        img.alt = el.getAttribute("aria-label") || "Карта";
        img.loading = "lazy";
        if (el.parentNode) {
            el.parentNode.replaceChild(img, el);
        }
    }

    function init() {
        var el = document.getElementById("yandex-map");
        if (!el) {
            return;
        }

        var center = parseCoords(el.dataset.center);
        if (center.length < 2 || isNaN(center[0]) || isNaN(center[1])) {
            return;
        }
        var marker = parseCoords(el.dataset.marker || el.dataset.center);
        var zoom = parseInt(el.dataset.zoom, 10) || 17;

        if (!window.ymaps) {
            useStaticFallback(el);
            return;
        }

        var ready = false;
        window.setTimeout(function () {
            if (!ready) {
                useStaticFallback(el);
            }
        }, 8000);

        window.ymaps.ready(function () {
            ready = true;
            var map = new window.ymaps.Map(el, {
                center: [center[1], center[0]],
                zoom: zoom,
                controls: ["zoomControl"]
            }, {
                suppressMapOpenBlock: true,
                yandexMapDisablePoiInteractivity: true
            });

            map.events.add("error", function () {
                useStaticFallback(el);
            });

            var placemarkOptions = el.dataset.markerIcon
                ? {
                    iconLayout: "default#image",
                    iconImageHref: el.dataset.markerIcon,
                    iconImageSize: [44, 52],
                    iconImageOffset: [-22, -52]
                }
                : { preset: "islands#redIcon" };

            map.geoObjects.add(new window.ymaps.Placemark([marker[1], marker[0]], {}, placemarkOptions));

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

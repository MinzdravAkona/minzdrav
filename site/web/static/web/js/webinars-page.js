/* Страница «Вебинары».
   1) фильтры и сортировка архива (данные приходят из CMS через data-атрибуты)
   2) лента архива: слайдер по 3–4 карточки, как в макете
   3) модальное окно с видео конкретного вебинара */

/* ---------- 1. плавное раскрытие фильтров ---------- */
(function () {
    var details = document.querySelectorAll("details.wselect");
    if (!details.length) {
        return;
    }

    var native = typeof CSS !== "undefined" && CSS.supports &&
        CSS.supports("interpolate-size", "allow-keywords");
    if (native) {
        document.documentElement.classList.add("wselect-anim-native");
        return;
    }

    var DURATION = 260;
    var EASING = "cubic-bezier(0.4, 0, 0.2, 1)";

    Array.prototype.forEach.call(details, function (item) {
        var head = item.querySelector(".wselect__head");
        var list = item.querySelector(".wselect__list");
        if (!head || !list) {
            return;
        }

        var busy = false;

        head.addEventListener("click", function (event) {
            event.preventDefault();
            if (busy) {
                return;
            }
            busy = true;

            if (item.open) {
                var startHeight = list.offsetHeight;
                list.style.overflow = "clip";
                list.style.height = startHeight + "px";
                list.style.opacity = "1";
                requestAnimationFrame(function () {
                    list.style.transition = "height " + DURATION + "ms " + EASING +
                        ", opacity " + Math.round(DURATION * 0.5) + "ms " + EASING;
                    list.style.height = "0px";
                    list.style.opacity = "0";
                });
                window.setTimeout(function () {
                    item.open = false;
                    list.style.cssText = "";
                    busy = false;
                }, DURATION);
            } else {
                item.open = true;
                var endHeight = list.scrollHeight;
                list.style.overflow = "clip";
                list.style.height = "0px";
                list.style.opacity = "0";
                requestAnimationFrame(function () {
                    list.style.transition = "height " + DURATION + "ms " + EASING +
                        ", opacity " + Math.round(DURATION * 0.6) + "ms " + EASING;
                    list.style.height = endHeight + "px";
                    list.style.opacity = "1";
                });
                window.setTimeout(function () {
                    list.style.cssText = "";
                    busy = false;
                }, DURATION);
            }
        });
    });
})();

/* ---------- 2. архив: фильтры, сортировка, слайдер ---------- */
(function () {
    var slider = document.getElementById("archive-slider");
    if (!slider) {
        return;
    }

    var track = slider.querySelector(".wslider__track");
    var prevBtn = document.querySelector(".wpager__btn--prev");
    var nextBtn = document.querySelector(".wpager__btn--next");
    var counter = document.querySelector(".wpager__now");
    var cardsList = document.querySelector("[data-cards]");
    if (!track || !prevBtn || !nextBtn || !counter || !cardsList) {
        return;
    }

    var allCards = Array.prototype.slice.call(cardsList.querySelectorAll("li.wcard"));
    var state = { query: "", topic: "", year: "", audience: "", sort: "new" };
    var index = 0;
    var pages = 0;

    function perPage() {
        var tablet = window.matchMedia("(min-width: 601px) and (max-width: 1199px)");
        return tablet.matches ? 4 : 3;
    }

    function value(card, name) {
        return (card.getAttribute("data-" + name) || "").toLowerCase();
    }

    function matches(card) {
        if (state.topic && value(card, "topic") !== state.topic.toLowerCase()) {
            return false;
        }
        if (state.year && value(card, "year") !== state.year.toLowerCase()) {
            return false;
        }
        if (state.audience && value(card, "audience") !== state.audience.toLowerCase()) {
            return false;
        }
        if (state.query) {
            var haystack = [value(card, "title"), value(card, "speaker"), value(card, "topic")].join(" ");
            if (haystack.indexOf(state.query.toLowerCase()) === -1) {
                return false;
            }
        }
        return true;
    }

    function sorted(cards) {
        var list = cards.slice();
        list.sort(function (a, b) {
            if (state.sort === "old") {
                return value(a, "date").localeCompare(value(b, "date"));
            }
            if (state.sort === "title") {
                return value(a, "title").localeCompare(value(b, "title"), "ru");
            }
            if (state.sort === "duration") {
                return (parseInt(value(b, "duration"), 10) || 0) - (parseInt(value(a, "duration"), 10) || 0);
            }
            return value(b, "date").localeCompare(value(a, "date"));
        });
        return list;
    }

    function applyPosition(animate) {
        track.style.transition = animate ? "" : "none";
        track.style.transform = "translate3d(" + (-index * 100) + "%, 0, 0)";
        if (!animate) {
            void track.offsetWidth;
            track.style.transition = "";
        }
    }

    function render(animate) {
        var visible = sorted(allCards.filter(matches));
        var pp = perPage();
        pages = Math.ceil(visible.length / pp);
        if (!pages) {
            pages = 1;
        }
        index = 0;

        track.textContent = "";
        for (var page = 0; page < pages; page++) {
            var slide = document.createElement("div");
            slide.className = "wslider__slide";
            var list = document.createElement("ul");
            list.className = "wgrid" + (pp === 4 ? " wgrid--quad" : "");
            for (var i = page * pp; i < (page + 1) * pp; i++) {
                if (visible[i]) {
                    list.appendChild(visible[i]);
                }
            }
            slide.appendChild(list);
            track.appendChild(slide);
        }

        updatePager();
        applyPosition(animate);
    }

    function updatePager() {
        counter.textContent = (pages ? index + 1 : 0) + "/" + pages;
        prevBtn.disabled = index <= 0;
        nextBtn.disabled = index >= pages - 1;
    }

    prevBtn.addEventListener("click", function () {
        if (index > 0) {
            index -= 1;
            updatePager();
            applyPosition(true);
        }
    });

    nextBtn.addEventListener("click", function () {
        if (index < pages - 1) {
            index += 1;
            updatePager();
            applyPosition(true);
        }
    });

    /* фильтры и сортировка */
    document.addEventListener("click", function (event) {
        var filterLink = event.target.closest("[data-filter]");
        if (filterLink) {
            event.preventDefault();
            var field = filterLink.dataset.filter;
            state[field] = filterLink.dataset.value || "";
            var details = filterLink.closest("details");
            var head = details && details.querySelector(".wselect__head");
            if (head) {
                head.firstChild.textContent = filterLink.textContent.trim() + " ";
            }
            if (details) {
                details.open = false;
            }
            render(true);
            return;
        }

        var sortLink = event.target.closest("[data-sort]");
        if (sortLink) {
            event.preventDefault();
            state.sort = sortLink.dataset.sort;
            var details2 = sortLink.closest("details");
            var head2 = details2 && details2.querySelector(".wselect__head");
            if (head2) {
                head2.firstChild.textContent = sortLink.textContent.trim() + " ";
            }
            if (details2) {
                details2.open = false;
            }
            render(true);
        }
    });

    /* поиск */
    var search = document.querySelector("[data-search]");
    if (search) {
        var timer = null;
        search.addEventListener("input", function () {
            window.clearTimeout(timer);
            timer = window.setTimeout(function () {
                state.query = search.value.trim();
                render(true);
            }, 150);
        });
    }

    var lastPerPage = perPage();
    window.addEventListener("resize", function () {
        var current = perPage();
        if (current !== lastPerPage) {
            lastPerPage = current;
            render(false);
        }
    });

    render(false);

    /* ---------- 3. модальное окно с видео ---------- */
    var modal = document.getElementById("video-modal");
    if (!modal) {
        return;
    }

    var video = modal.querySelector("video");
    var closeBtn = modal.querySelector(".wmodal__close");
    var lastFocused = null;

    function open(src) {
        if (!video || !src) {
            return;
        }
        var source = video.querySelector("source");
        if (source) {
            source.src = src;
        } else {
            video.src = src;
        }
        video.load();
        modal.hidden = false;
        document.body.classList.add("is-locked");
        var playPromise = video.play();
        if (playPromise && playPromise.catch) {
            playPromise.catch(function () {});
        }
        if (closeBtn) {
            closeBtn.focus();
        }
    }

    function close() {
        modal.hidden = true;
        document.body.classList.remove("is-locked");
        if (video) {
            video.pause();
        }
        if (lastFocused && lastFocused.focus) {
            lastFocused.focus();
        }
    }

    document.addEventListener("click", function (event) {
        var card = event.target.closest("a.wcard");
        if (!card) {
            return;
        }
        var li = card.closest("li.wcard");
        event.preventDefault();
        lastFocused = card;
        open(li ? li.dataset.video : "");
    });

    modal.addEventListener("click", function (event) {
        if (event.target.closest("[data-close]")) {
            close();
        }
    });

    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape" && !modal.hidden) {
            close();
        }
    });
})();

/* Страница «Календарь мероприятий».
   1) анимация фильтров
   2) фильтрация списка и архива
   3) «Показать ещё» для предстоящих
   4) архив — слайдер по 2 карточки со свайпом */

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

/* ---------- 2–4. фильтры, «показать ещё», архив-слайдер ---------- */
(function () {
    var state = { query: "", type: "", format: "", audience: "" };
    var STEP = 4;
    var PER_PAGE = 2;
    var limit = STEP;

    function headingOf(list, attribute) {
        var prev = list.previousElementSibling;
        return prev && prev.hasAttribute(attribute) ? prev : null;
    }

    function matches(item) {
        var haystack = (item.getAttribute("data-title") || "").toLowerCase();
        if (state.query && haystack.indexOf(state.query) === -1) {
            return false;
        }
        if (state.type && item.getAttribute("data-type") !== state.type) {
            return false;
        }
        if (state.format && item.getAttribute("data-format") !== state.format) {
            return false;
        }
        if (state.audience && item.getAttribute("data-audience") !== state.audience) {
            return false;
        }
        return true;
    }

    /* предстоящие: группы по месяцам */
    var upcoming = Array.prototype.map.call(
        document.querySelectorAll("[data-group]"),
        function (list) {
            return {
                heading: headingOf(list, "data-group-heading"),
                items: Array.prototype.slice.call(list.children)
            };
        }
    );

    var moreWrap = document.querySelector("[data-more-wrap]");
    var moreButton = document.querySelector("[data-more]");

    function renderUpcoming() {
        var shown = 0;
        upcoming.forEach(function (group) {
            var shownHere = 0;
            group.items.forEach(function (item) {
                item.hidden = true;
            });
            group.items.forEach(function (item) {
                if (!matches(item)) {
                    return;
                }
                if (shown < limit) {
                    item.hidden = false;
                    shown += 1;
                    shownHere += 1;
                }
            });
            if (group.heading) {
                group.heading.hidden = shownHere === 0;
            }
        });

        var totalVisible = upcoming.reduce(function (total, group) {
            return total + group.items.filter(matches).length;
        }, 0);
        if (moreWrap) {
            moreWrap.hidden = totalVisible <= limit;
        }
    }

    /* архив: слайдер по 2 карточки */
    var sliders = Array.prototype.map.call(
        document.querySelectorAll("[data-archive-slider]"),
        function (slider) {
            var track = slider.querySelector(".cslider__track");
            var pager = slider.querySelector(".wpager");
            var firstList = slider.querySelector("[data-archive-group]");
            var heading = slider.previousElementSibling;
            return {
                slider: slider,
                track: track,
                pager: pager,
                heading: heading && heading.hasAttribute("data-archive-heading") ? heading : null,
                items: firstList ? Array.prototype.slice.call(firstList.children) : [],
                index: 0,
                pages: 1,
                visible: []
            };
        }
    );

    function buildSlides(group) {
        var visible = group.items.filter(matches);
        group.visible = visible;
        group.pages = Math.max(1, Math.ceil(visible.length / PER_PAGE));
        if (group.index > group.pages - 1) {
            group.index = group.pages - 1;
        }

        group.track.textContent = "";
        for (var page = 0; page < group.pages; page++) {
            var slide = document.createElement("div");
            slide.className = "cslider__slide";
            var list = document.createElement("ul");
            list.className = "cgrid";
            for (var i = page * PER_PAGE; i < (page + 1) * PER_PAGE; i++) {
                if (visible[i]) {
                    list.appendChild(visible[i]);
                }
            }
            slide.appendChild(list);
            group.track.appendChild(slide);
        }

        if (group.heading) {
            group.heading.hidden = visible.length === 0;
        }
        if (group.pager) {
            group.pager.hidden = group.pages <= 1;
        }
        updatePager(group);
    }

    function updatePager(group) {
        if (!group.pager) {
            return;
        }
        var counter = group.pager.querySelector(".wpager__now");
        var prev = group.pager.querySelector(".wpager__btn--prev");
        var next = group.pager.querySelector(".wpager__btn--next");
        if (counter) {
            counter.textContent = (group.index + 1) + "/" + group.pages;
        }
        if (prev) {
            prev.disabled = group.index <= 0;
        }
        if (next) {
            next.disabled = group.index >= group.pages - 1;
        }
    }

    function apply(group, animate) {
        group.track.style.transition = animate ? "" : "none";
        group.track.style.transform = "translate3d(" + (-group.index * 100) + "%, 0, 0)";
        if (!animate) {
            void group.track.offsetWidth;
            group.track.style.transition = "";
        }
    }

    function go(group, delta) {
        var next = group.index + delta;
        if (next < 0 || next > group.pages - 1) {
            return;
        }
        group.index = next;
        updatePager(group);
        apply(group, true);
    }

    sliders.forEach(function (group) {
        if (!group.track) {
            return;
        }

        if (group.pager) {
            var prev = group.pager.querySelector(".wpager__btn--prev");
            var next = group.pager.querySelector(".wpager__btn--next");
            if (prev) {
                prev.addEventListener("click", function () {
                    go(group, -1);
                });
            }
            if (next) {
                next.addEventListener("click", function () {
                    go(group, 1);
                });
            }
        }

        /* свайп */
        var startX = 0;
        var startY = 0;
        var dragging = false;
        var moved = 0;
        var width = 0;

        group.slider.addEventListener("pointerdown", function (event) {
            if (event.pointerType === "mouse" && event.button !== 0) {
                return;
            }
            dragging = true;
            moved = 0;
            startX = event.clientX;
            startY = event.clientY;
            width = group.slider.clientWidth || 1;
            group.track.style.transition = "none";
        });

        group.slider.addEventListener("pointermove", function (event) {
            if (!dragging) {
                return;
            }
            var dx = event.clientX - startX;
            var dy = event.clientY - startY;
            if (!moved && Math.abs(dx) < 6) {
                return;
            }
            if (!moved && Math.abs(dy) > Math.abs(dx)) {
                dragging = false;
                group.track.style.transition = "";
                apply(group, true);
                return;
            }
            moved = dx;
            group.track.style.transform = "translate3d(" + ((-group.index * 100) + (dx / width) * 100) + "%, 0, 0)";
            event.preventDefault();
        });

        function endDrag() {
            if (!dragging) {
                return;
            }
            dragging = false;
            group.track.style.transition = "";
            if (Math.abs(moved) > width * 0.12) {
                go(group, moved < 0 ? 1 : -1);
            } else {
                apply(group, true);
            }
            moved = 0;
        }

        group.slider.addEventListener("pointerup", endDrag);
        group.slider.addEventListener("pointercancel", endDrag);
        group.slider.addEventListener("pointerleave", endDrag);
    });

    function renderArchive() {
        sliders.forEach(function (group) {
            buildSlides(group);
            apply(group, false);
        });
    }

    /* фильтры */
    document.addEventListener("click", function (event) {
        var link = event.target.closest("[data-filter]");
        if (!link) {
            return;
        }
        event.preventDefault();
        var field = link.dataset.filter;
        state[field] = link.dataset.value || "";
        var details = link.closest("details");
        var head = details && details.querySelector(".wselect__head");
        if (head && head.firstChild) {
            head.firstChild.textContent = link.textContent.trim() + " ";
        }
        if (details) {
            details.open = false;
        }
        limit = STEP;
        sliders.forEach(function (group) {
            group.index = 0;
        });
        renderUpcoming();
        renderArchive();
    });

    /* поиск */
    var search = document.querySelector("[data-search]");
    if (search) {
        var timer = null;
        search.addEventListener("input", function () {
            window.clearTimeout(timer);
            timer = window.setTimeout(function () {
                state.query = search.value.trim().toLowerCase();
                limit = STEP;
                sliders.forEach(function (group) {
                    group.index = 0;
                });
                renderUpcoming();
                renderArchive();
            }, 150);
        });
    }

    /* показать ещё */
    if (moreButton) {
        moreButton.addEventListener("click", function () {
            limit += STEP;
            renderUpcoming();
        });
    }

    renderUpcoming();
    renderArchive();
})();

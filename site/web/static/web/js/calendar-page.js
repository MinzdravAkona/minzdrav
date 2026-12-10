/* Страница «Календарь мероприятий».
   1) анимация раскрытия фильтров
   2) фильтрация списка и архива
   3) «Показать ещё» для предстоящих и пагинация архива */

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

/* ---------- 2. фильтры, «показать ещё», пагинация архива ---------- */
(function () {
    var state = { query: "", type: "", format: "", audience: "" };
    var STEP = 4;
    var ARCHIVE_PAGE_SIZE = 4;
    var limit = STEP;

    function headingOf(list, attribute) {
        var prev = list.previousElementSibling;
        return prev && prev.hasAttribute(attribute) ? prev : null;
    }

    var upcoming = Array.prototype.map.call(
        document.querySelectorAll("[data-group]"),
        function (list) {
            return {
                list: list,
                heading: headingOf(list, "data-group-heading"),
                items: Array.prototype.slice.call(list.children)
            };
        }
    );

    var archive = Array.prototype.map.call(
        document.querySelectorAll("[data-archive-group]"),
        function (list) {
            var pager = null;
            var node = list.nextElementSibling;
            while (node && !pager) {
                if (node.hasAttribute && node.hasAttribute("data-pager")) {
                    pager = node;
                }
                node = node.nextElementSibling;
            }
            return {
                list: list,
                heading: headingOf(list, "data-archive-heading"),
                pager: pager,
                page: 0,
                items: Array.prototype.slice.call(list.children)
            };
        }
    );

    var moreWrap = document.querySelector("[data-more-wrap]");
    var moreButton = document.querySelector("[data-more]");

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

    function updatePager(group, pages) {
        if (!group.pager) {
            return;
        }
        var counter = group.pager.querySelector(".wpager__now");
        var prev = group.pager.querySelector(".wpager__btn--prev");
        var next = group.pager.querySelector(".wpager__btn--next");
        if (counter) {
            counter.textContent = (group.page + 1) + "/" + pages;
        }
        if (prev) {
            prev.disabled = group.page <= 0;
        }
        if (next) {
            next.disabled = group.page >= pages - 1;
        }
    }

    function render() {
        var shown = 0;
        upcoming.forEach(function (group) {
            var visible = group.items.filter(matches);
            group.items.forEach(function (item) {
                item.hidden = true;
            });
            var shownHere = 0;
            visible.forEach(function (item) {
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

        archive.forEach(function (group) {
            var visible = group.items.filter(matches);
            var pages = Math.max(1, Math.ceil(visible.length / ARCHIVE_PAGE_SIZE));
            if (group.page > pages - 1) {
                group.page = pages - 1;
            }
            group.items.forEach(function (item) {
                item.hidden = true;
            });
            visible.forEach(function (item, position) {
                var page = Math.floor(position / ARCHIVE_PAGE_SIZE);
                item.hidden = page !== group.page;
            });
            if (group.heading) {
                group.heading.hidden = visible.length === 0;
            }
            if (group.pager) {
                group.pager.hidden = pages <= 1;
            }
            updatePager(group, pages);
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
        archive.forEach(function (group) {
            group.page = 0;
        });
        render();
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
                archive.forEach(function (group) {
                    group.page = 0;
                });
                render();
            }, 150);
        });
    }

    /* показать ещё */
    if (moreButton) {
        moreButton.addEventListener("click", function () {
            limit += STEP;
            render();
        });
    }

    /* пагинация архива */
    archive.forEach(function (group) {
        if (!group.pager) {
            return;
        }
        var prev = group.pager.querySelector(".wpager__btn--prev");
        var next = group.pager.querySelector(".wpager__btn--next");
        if (prev) {
            prev.addEventListener("click", function () {
                if (group.page > 0) {
                    group.page -= 1;
                    render();
                }
            });
        }
        if (next) {
            next.addEventListener("click", function () {
                var visible = group.items.filter(matches).length;
                var pages = Math.max(1, Math.ceil(visible / ARCHIVE_PAGE_SIZE));
                if (group.page < pages - 1) {
                    group.page += 1;
                    render();
                }
            });
        }
    });

    render();
})();

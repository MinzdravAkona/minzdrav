/* Страница «Часто задаваемые вопросы».
   Аккордеон тем, вкладки, поиск по ВСЕМ темам сразу и подсветка совпадений.
   Основа — скрипт дизайнера (faq.js), переработан поиск. */
(function () {
    "use strict";

    document.documentElement.classList.add("wselect-anim-native");

    var accs = Array.prototype.slice.call(document.querySelectorAll("[data-acc]"));
    var input = document.querySelector(".fsearch__inp");
    var originalHtml = new WeakMap();
    var savedOpen = [];
    var savedTabs = [];
    var searchActive = false;

    /* ================= раскрытие/сворачивание тем ================= */
    function setOpen(acc, open, silent) {
        var btn = acc.querySelector(".ftopic__head");
        var body = acc.querySelector(".ftopic__body");
        if (!btn || !body) {
            return;
        }
        btn.setAttribute("aria-expanded", String(open));
        body.hidden = !open;
        acc.classList.toggle("is-open", open);
        if (!silent) {
            syncHash(acc, open);
        }
    }

    function syncHash(acc, open) {
        var id = acc.id;
        if (!id) {
            return;
        }
        var hash = open ? "#" + id : "";
        if (location.hash === hash) {
            return;
        }
        if (history.pushState) {
            history.pushState(null, "", location.pathname + location.search + hash);
        } else {
            location.hash = hash;
        }
    }

    function openFromHash() {
        var id = (location.hash || "").replace("#", "");
        accs.forEach(function (acc) {
            setOpen(acc, acc.id === id, true);
        });
        if (id) {
            var target = document.getElementById(id);
            if (target) {
                window.setTimeout(function () {
                    target.scrollIntoView({ block: "start" });
                }, 60);
            }
        }
    }

    accs.forEach(function (acc) {
        var btn = acc.querySelector(".ftopic__head");
        if (!btn) {
            return;
        }
        btn.addEventListener("click", function () {
            var isOpen = btn.getAttribute("aria-expanded") === "true";
            setOpen(acc, !isOpen, false);
        });
    });

    window.addEventListener("hashchange", openFromHash);
    window.addEventListener("popstate", openFromHash);

    /* ================= вопросы: открыт только один ================= */
    var detailsList = Array.prototype.slice.call(document.querySelectorAll(".fitem"));
    detailsList.forEach(function (item) {
        item.addEventListener("toggle", function () {
            if (!item.open) {
                return;
            }
            detailsList.forEach(function (other) {
                if (other !== item && other.open) {
                    other.open = false;
                }
            });
        });
    });

    /* ================= вкладки внутри темы ================= */
    function applyTopic(acc, topic) {
        var sections = acc.querySelectorAll(".fsec");
        Array.prototype.forEach.call(sections, function (section) {
            var show = topic === "all" || section.getAttribute("data-topic") === topic;
            if (!show) {
                section.hidden = true;
            } else {
                section.hidden = false;
            }
        });
    }

    function initTabs(acc) {
        var tabs = Array.prototype.slice.call(acc.querySelectorAll(".ftab"));
        if (!tabs.length) {
            return;
        }
        tabs.forEach(function (tab) {
            tab.addEventListener("click", function () {
                /* клик по вкладке отменяет поиск */
                if (searchActive) {
                    if (input) {
                        input.value = "";
                    }
                    clearSearch();
                }
                tabs.forEach(function (other) {
                    other.setAttribute("aria-selected", "false");
                });
                tab.setAttribute("aria-selected", "true");
                applyTopic(acc, tab.getAttribute("data-topic") || "all");
            });
        });
        applyTopic(acc, "all");
    }

    /* ================= подсветка совпадений ================= */
    function remember(el) {
        if (!originalHtml.has(el)) {
            originalHtml.set(el, el.innerHTML);
        }
    }

    function restore(el) {
        if (originalHtml.has(el)) {
            el.innerHTML = originalHtml.get(el);
        }
    }

    function markText(root, query) {
        var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
        var nodes = [];
        while (walker.nextNode()) {
            nodes.push(walker.currentNode);
        }

        nodes.forEach(function (node) {
            var text = node.nodeValue || "";
            var lower = text.toLowerCase();
            var index = lower.indexOf(query);
            if (index === -1) {
                return;
            }
            var fragment = document.createDocumentFragment();
            var position = 0;
            while (index !== -1) {
                if (index > position) {
                    fragment.appendChild(document.createTextNode(text.slice(position, index)));
                }
                var mark = document.createElement("mark");
                mark.className = "fmark";
                mark.textContent = text.substr(index, query.length);
                fragment.appendChild(mark);
                position = index + query.length;
                index = lower.indexOf(query, position);
            }
            if (position < text.length) {
                fragment.appendChild(document.createTextNode(text.slice(position)));
            }
            node.parentNode.replaceChild(fragment, node);
        });
    }

    function clearHighlights(acc) {
        var items = acc.querySelectorAll(".fitem");
        Array.prototype.forEach.call(items, function (item) {
            var question = item.querySelector(".fitem__q span");
            var answer = item.querySelector(".fitem__a");
            if (question) {
                remember(question);
                restore(question);
            }
            if (answer) {
                remember(answer);
                restore(answer);
            }
        });
    }

    function highlight(acc, query) {
        clearHighlights(acc);
        var items = acc.querySelectorAll(".fitem");
        Array.prototype.forEach.call(items, function (item) {
            if (item.hidden) {
                return;
            }
            var question = item.querySelector(".fitem__q span");
            var answer = item.querySelector(".fitem__a");
            if (question) {
                remember(question);
                markText(question, query);
            }
            if (answer) {
                remember(answer);
                markText(answer, query);
            }
        });
    }

    /* ================= поиск по всем темам ================= */
    function runSearch() {
        var query = (input.value || "").trim().toLowerCase();

        if (!query) {
            clearSearch();
            return;
        }

        if (!searchActive) {
            savedOpen = accs
                .filter(function (acc) {
                    var body = acc.querySelector(".ftopic__body");
                    return body && !body.hidden;
                })
                .map(function (acc) {
                    return acc.id;
                });
            savedTabs = accs.map(function (acc) {
                var active = acc.querySelector('.ftab[aria-selected="true"]');
                return active ? active.getAttribute("data-topic") || "all" : "all";
            });
        }
        searchActive = true;

        /* при поиске вкладки показывают «Все»: ищем по всем разделам */
        accs.forEach(function (acc) {
            var tabs = acc.querySelectorAll(".ftab");
            Array.prototype.forEach.call(tabs, function (tab) {
                tab.setAttribute("aria-selected", String(tab.getAttribute("data-topic") === "all"));
            });
        });

        accs.forEach(function (acc) {
            clearHighlights(acc);

            var sections = acc.querySelectorAll(".fsec");
            Array.prototype.forEach.call(sections, function (section) {
                section.hidden = false;
            });

            var matches = 0;
            var items = acc.querySelectorAll(".fitem");
            Array.prototype.forEach.call(items, function (item) {
                var found = (item.textContent || "").toLowerCase().indexOf(query) !== -1;
                item.hidden = !found;
                if (found) {
                    matches += 1;
                }
            });

            Array.prototype.forEach.call(sections, function (section) {
                var any = Array.prototype.some.call(
                    section.querySelectorAll(".fitem"),
                    function (item) {
                        return !item.hidden;
                    }
                );
                section.hidden = !any;
            });

            var miss = acc.querySelector(".fmiss");
            if (miss) {
                miss.hidden = matches > 0;
            }

            setOpen(acc, matches > 0, true);
            if (matches > 0) {
                highlight(acc, query);
            }
        });
    }

    function clearSearch() {
        searchActive = false;
        accs.forEach(function (acc) {
            clearHighlights(acc);

            var items = acc.querySelectorAll(".fitem");
            Array.prototype.forEach.call(items, function (item) {
                item.hidden = false;
            });

            var sections = acc.querySelectorAll(".fsec");
            Array.prototype.forEach.call(sections, function (section) {
                section.hidden = false;
            });

            var index = accs.indexOf(acc);
            var topic = savedTabs[index] || "all";
            var tabs = acc.querySelectorAll(".ftab");
            Array.prototype.forEach.call(tabs, function (tab) {
                tab.setAttribute("aria-selected", String((tab.getAttribute("data-topic") || "all") === topic));
            });
            applyTopic(acc, topic);

            var miss = acc.querySelector(".fmiss");
            if (miss) {
                miss.hidden = false;
            }

            setOpen(acc, savedOpen.indexOf(acc.id) !== -1, true);
        });
        savedOpen = [];
        savedTabs = [];
    }

    if (input) {
        var timer = null;
        input.addEventListener("input", function () {
            window.clearTimeout(timer);
            timer = window.setTimeout(runSearch, 120);
        });
        input.addEventListener("search", function () {
            if (!input.value) {
                clearSearch();
            }
        });
    }

    /* ================= старт ================= */
    accs.forEach(initTabs);
    if (location.hash) {
        openFromHash();
    } else {
        accs.forEach(function (acc) {
            setOpen(acc, false, true);
        });
    }
})();

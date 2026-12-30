# -*- coding: utf-8 -*-
"""
Единые шапка, меню и подвал для всех страниц сайта.

Берёт <header>…</header> и <footer>…</footer> из index.html (главная — эталон)
и раскладывает их по всем остальным страницам с поправкой ссылок:
  • href="#anchor"  →  href="index.html#anchor"
  • логотип ведёт на index.html
  • пункт меню текущей страницы получает class="is-current" и aria-current="page"

Запуск:  python tools/sync_layout.py
"""
import io
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"

# страница -> пункт меню, который считается текущим
CURRENT = {
    "mentoring.html": "Наставничество",
    "professional.html": "Профессиональное развитие",
    "webinars.html": "Профессиональное развитие",
    "calendar.html": "Профессиональное развитие",
    "faq.html": "Профессиональное развитие",
    "attestation.html": "Профессиональное развитие",
    "reserve.html": "Кадровый резерв",
    "vacancies.html": "Вакансии",
    "school.html": "Школьникам и абитуриентам",
    "students.html": "Студентам и выпускникам",
}

# пункт меню -> куда он ведёт с внутренних страниц
LINKS = {
    "Новости": "index.html#news",
    "Профессиональное развитие": "professional.html",
    "Развитие команд": "index.html#support",
    "Кадровый резерв": "reserve.html",
    "Наставничество": "mentoring.html",
    "Контакты": "index.html#contacts",
    "Вакансии": "vacancies.html",
    "Аналитика": "index.html#about",
    "Школьникам и абитуриентам": "school.html",
    "Студентам и выпускникам": "students.html",
    "Медицинским работникам": "index.html#about",
    "Кадровым службам": "index.html#about",
    "Партнёры": "index.html#about",
}


def block(text, tag):
    m = re.search(r"<%s[ >].*?</%s>" % (tag, tag), text, re.S)
    if not m:
        raise SystemExit("не найден блок <%s>" % tag)
    return m.group(0)


def to_inner(block_html, current_label):
    # ссылки на якоря главной (пустые href="#" не трогаем)
    block_html = re.sub(r'href="#(?=[^"])', 'href="index.html#', block_html)
    # логотип — на главную
    block_html = block_html.replace(
        '<a class="brand" href="/"', '<a class="brand" href="index.html"'
    ).replace(
        '<a class="brand brand--footer" href="/"',
        '<a class="brand brand--footer" href="index.html"',
    )
    # пункты меню ведут на реальные страницы, а не на якоря главной
    for label, url in LINKS.items():
        block_html = re.sub(
            r'<li><a href="[^"]*"(>%s</a>)</li>' % re.escape(label),
            r'<li><a href="%s"\1</li>' % url,
            block_html,
        )

    # текущий пункт меню
    if current_label:
        block_html = re.sub(
            r'<li><a href="([^"]*)"(>%s</a>)</li>' % re.escape(current_label),
            r'<li><a href="\1" class="is-current" aria-current="page"\2</li>',
            block_html,
        )
    return block_html


def main():
    index_html = io.open(INDEX, encoding="utf-8").read()
    header = block(index_html, "header")
    footer = block(index_html, "footer")

    changed = 0
    for path in sorted(ROOT.glob("*.html")):
        if path.name == "index.html":
            continue
        s = io.open(path, encoding="utf-8").read()
        label = CURRENT.get(path.name)
        new_header = to_inner(header, label)
        new_footer = to_inner(footer, None)

        s = re.sub(r"<header[ >].*?</header>", lambda m: new_header, s, count=1, flags=re.S)
        s = re.sub(r"<footer[ >].*?</footer>", lambda m: new_footer, s, count=1, flags=re.S)

        io.open(path, "w", encoding="utf-8", newline="\n").write(s)
        changed += 1
        print("обновлена:", path.name)

    print("шапка и подвал синхронизированы с index.html:", changed, "стр.")


if __name__ == "__main__":
    main()

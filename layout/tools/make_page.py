# -*- coding: utf-8 -*-
"""
Создать новую страницу с едиными шапкой, меню, хлебными крошками, H1 и подвалом.

Шапка и подвал берутся из index.html (главная — эталон), поэтому новая страница
сразу выглядит так же, как остальные.

Пример:
    python tools/make_page.py --name docs --title "Документы" --h1 "Документы" ^
        --css docs.css --content content.html ^
        --crumb "Профессиональное развитие|professional.html"

Файл content.html (необязательно) — готовый HTML основного содержимого страницы.
Страницы-разделы (профессиональное развитие, наставничество, кадровый резерв)
подсвечиваются в меню: см. CURRENT в tools/sync_layout.py.
"""
import argparse
import io
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
TEMPLATE = Path(__file__).resolve().parent / "page_template.html"


def block(text, tag):
    m = re.search(r"<%s[ >].*?</%s>" % (tag, tag), text, re.S)
    if not m:
        raise SystemExit("не найден блок <%s> в index.html" % tag)
    return m.group(0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True, help="имя файла без .html")
    ap.add_argument("--title", required=True, help="title страницы")
    ap.add_argument("--description", default="", help="meta description")
    ap.add_argument("--h1", required=True, help="заголовок H1")
    ap.add_argument("--css", default="", help="дополнительный CSS (assets/css/…)")
    ap.add_argument("--content", default="", help="файл с HTML содержимого")
    ap.add_argument("--crumb", default="",
                    help='крошка раздела: "Название|professional.html"')
    args = ap.parse_args()

    index_html = io.open(INDEX, encoding="utf-8").read()
    header = block(index_html, "header")
    footer = block(index_html, "footer")

    page = io.open(TEMPLATE, encoding="utf-8").read()

    if args.css:
        css = args.css if args.css.endswith(".css") else args.css + ".css"
        page = page.replace('<link rel="stylesheet" href="assets/css/{{PAGE_CSS}}">',
                            '<link rel="stylesheet" href="assets/css/%s">' % css)
    else:
        page = page.replace('<link rel="stylesheet" href="assets/css/{{PAGE_CSS}}">\n', "")

    content = ""
    if args.content:
        content = io.open(args.content, encoding="utf-8").read()
    page = page.replace("{{CONTENT}}", content)

    crumb_href, crumb_title = "", ""
    if args.crumb:
        crumb_title, _, crumb_href = args.crumb.partition("|")

    page = (page
            .replace("{{HEADER}}", header)
            .replace("{{FOOTER}}", footer)
            .replace("{{TITLE}}", args.title)
            .replace("{{DESCRIPTION}}", args.description)
            .replace("{{H1}}", args.h1)
            .replace("{{CRUMB_TITLE}}", crumb_title)
            .replace("{{CRUMB_HREF}}", crumb_href))

    if not crumb_title:
        # убрать пустую вторую крошку вместе с разделителем
        page = re.sub(r'\n\s*<a class="crumbs__current"[^>]*></a>\s*\n\s*'
                      r'<img class="crumbs__sep"[^>]*>', "", page)

    out = ROOT / (args.name if args.name.endswith(".html") else args.name + ".html")
    io.open(out, "w", encoding="utf-8", newline="\n").write(page)
    print("создана страница:", out.name)
    print("шапка и подвал взяты из index.html")


if __name__ == "__main__":
    main()

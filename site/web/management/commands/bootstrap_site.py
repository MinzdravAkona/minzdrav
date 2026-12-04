"""Создание главной страницы и базовой структуры сайта.

Команда идемпотентна: повторный запуск ничего не ломает и не дублирует страницы.
Стандартную страницу-заглушку Wagtail («Welcome to your new Wagtail site!»)
удаляем, потому что она занимает слаг «home».
"""
from django.core.management.base import BaseCommand

from wagtail.models import Page, Site

from web.models import FlexPage


class Command(BaseCommand):
    help = "Создаёт главную страницу, раздел «О Центре» и запись сайта, если их ещё нет"

    def handle(self, *args, **options):
        root = Page.get_first_root_node()

        home = FlexPage.objects.descendant_of(root).filter(slug="home").first()
        if home is None:
            placeholder = root.get_children().filter(slug="home").first()
            if placeholder is not None and not placeholder.get_children().exists():
                # Служебная заглушка Wagtail, освобождаем слаг.
                placeholder.delete()

            home = root.add_child(
                instance=FlexPage(
                    title="Главная",
                    slug="home",
                    intro=(
                        "Региональный кадровый центр здравоохранения Свердловской области: "
                        "обучение, развитие, кадровый резерв и вакансии медицинских организаций."
                    ),
                    body=[
                        {
                            "type": "heading",
                            "value": {"text": "Каркас страницы собран", "level": "h2"},
                        },
                        {
                            "type": "rich_text",
                            "value": (
                                "<p>Это демонстрационная страница Wagtail. Всё содержимое ниже "
                                "собрано из блоков StreamField — их можно менять местами, "
                                "удалять и добавлять в админке.</p>"
                            ),
                        },
                        {
                            "type": "quote",
                            "value": {
                                "text": "Каждый блок — отдельный StructBlock с собственным шаблоном.",
                                "author": "Проверка каркаса",
                            },
                        },
                        {
                            "type": "cta",
                            "value": {"text": "Открыть админку", "url": "/admin/"},
                        },
                    ],
                )
            )
            home.save_revision().publish()
            self.stdout.write(self.style.SUCCESS("создана главная страница"))

        about = FlexPage.objects.child_of(home).filter(slug="o-centre").first()
        if about is None:
            about = home.add_child(
                instance=FlexPage(
                    title="О Центре",
                    slug="o-centre",
                    intro="Общая информация, цели, задачи и документы центра.",
                    body=[
                        {
                            "type": "rich_text",
                            "value": "<p>Раздел «О Центре» наполняется в админке.</p>",
                        },
                        {
                            "type": "accordion",
                            "value": {
                                "items": [
                                    {"title": "Цели", "content": "Текст о целях центра."},
                                    {"title": "Задачи", "content": "Текст о задачах центра."},
                                ]
                            },
                        },
                    ],
                )
            )
            about.save_revision().publish()
            self.stdout.write(self.style.SUCCESS("создан раздел «О Центре»"))

        site = Site.objects.filter(is_default_site=True).first()
        if site is None:
            Site.objects.create(
                hostname="localhost",
                port=80,
                site_name="РКЦЗ СО",
                root_page=home,
                is_default_site=True,
            )
            self.stdout.write(self.style.SUCCESS("создана запись сайта"))
        elif site.root_page_id != home.id:
            site.root_page = home
            site.save(update_fields=["root_page"])
            self.stdout.write(self.style.SUCCESS("запись сайта переключена на главную"))

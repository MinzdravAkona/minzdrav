"""Создание главной страницы, настроек сайта и базового наполнения.

Команда идемпотентна: повторный запуск ничего не дублирует.
Картинки из присланной вёрстки импортируются в медиатеку, чтобы страница
сразу выглядела как макет, а редактор мог заменить их в админке.
"""
from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand

from wagtail.images import get_image_model
from wagtail.models import Page, Site

from web.models import FlexPage, HomePage, SiteSettings, Vacancy, VacancyIndexPage

MAP_URL = (
    "https://yandex.ru/map-widget/v1/org/"
    "uralskiy_institut_upravleniya_zdravookhraneniyem_imeni_a_b_blokhina/73360750255/"
    "?ll=60.612853%2C56.836953&z=17"
)


def ensure_image(title: str, rel_path: str):
    Image = get_image_model()
    existing = Image.objects.filter(title=title).first()
    if existing:
        return existing
    path = Path(settings.STATIC_ROOT) / rel_path
    if not path.exists():
        return None
    with path.open("rb") as handle:
        image = Image(title=title)
        image.file.save(path.name, File(handle), save=True)
    return image


def ensure_image_id(title: str, rel_path: str):
    """StreamField хранит идентификатор картинки, а не объект модели."""
    image = ensure_image(title, rel_path)
    return image.id if image else None


class Command(BaseCommand):
    help = "Создаёт главную страницу, настройки сайта и демонстрационное наполнение"

    def handle(self, *args, **options):
        root = Page.get_first_root_node()

        home = HomePage.objects.descendant_of(root).filter(slug="home").first()
        if home is None:
            legacy_home = root.get_children().filter(slug="home").first()
            if legacy_home is not None:
                specific = legacy_home.specific
                stale_site = Site.objects.filter(root_page=specific).first()
                if stale_site is not None:
                    stale_site.root_page = root
                    stale_site.save(update_fields=["root_page"])
                # Освобождаем слаг «home», старую страницу убираем ниже.
                specific.slug = "legacy-home"
                specific.save_revision().publish()

            home = root.add_child(
                instance=HomePage(
                    title="Главная",
                    slug="home",
                    hero_image=ensure_image("hero-bg", "assets/img/hero-bg.webp"),
                    hero_title="Заряжаем кадры",
                    hero_subtitle="Региональный кадровый центр\nздравоохранения Свердловской области",
                    hotline_label="Горячая линия:",
                    hotline_phone="+7 (411) 009-45-78",
                    hotline_phone_link="+74110094578",
                    hotline_schedule="Пн-Пт с 9:00 до 18:00",
                    banners=[
                        {
                            "type": "banner",
                            "value": {
                                "image": ensure_image_id("banner-career", "assets/img/banner-career.webp"),
                                "link": "",
                                "alt": "Вакансии медучреждений Свердловской области",
                            },
                        },
                        {
                            "type": "banner",
                            "value": {
                                "image": ensure_image_id("banner-contest", "assets/img/banner-contest.webp"),
                                "link": "",
                                "alt": "Конкурс детского рисунка",
                            },
                        },
                        {
                            "type": "banner",
                            "value": {
                                "image": ensure_image_id("banner-holiday", "assets/img/banner-holiday.webp"),
                                "link": "",
                                "alt": "С Днём аллерголога-иммунолога",
                            },
                        },
                    ],
                    body=[
                        {
                            "type": "section",
                            "value": {
                                "variant": "about",
                                "heading": "Об организации",
                                "side_label": "РКЦЗ СО",
                                "lead": "Региональный кадровый центр здравоохранения Свердловской области —",
                                "note": (
                                    "здесь краткое и ёмкое описание деятельности буквально "
                                    "в нескольких предложениях, для понимания с первого раза пользователем."
                                ),
                                "text": (
                                    "<p>Описание более развернутое, также подкрепленное визуализацией "
                                    "или фотографией, возможно чуть длинее первого, но не слишком.</p>"
                                ),
                                "image": ensure_image_id("photo-doc", "assets/img/photo-doc.webp"),
                                "image_alt": "Коллектив медицинских работников",
                            },
                        },
                        {
                            "type": "section",
                            "value": {
                                "variant": "support",
                                "heading": "Поддержка",
                                "text": (
                                    "<p>Описание более развернутое, также подкрепленное визуализацией "
                                    "или фотографией, возможно чуть длинее первого, но не слишком, "
                                    "еще немного символов.</p>"
                                ),
                                "image": ensure_image_id("photo-team", "assets/img/photo-team.webp"),
                                "image_alt": "Медицинская команда",
                            },
                        },
                        {
                            "type": "section",
                            "value": {
                                "variant": "trust",
                                "heading": "Доверие",
                                "text": (
                                    "<p>Описание более развернутое, также подкрепленное визуализацией "
                                    "или фотографией, возможно чуть длинее первого, но не слишком, "
                                    "еще немного символов.</p>"
                                ),
                                "image": ensure_image_id("photo-hands", "assets/img/photo-hands.webp"),
                                "image_alt": "Протянутые навстречу руки",
                            },
                        },
                        {
                            "type": "section",
                            "value": {
                                "variant": "development",
                                "heading": "Развитие",
                                "text": (
                                    "<p>Описание более развернутое, также подкрепленное визуализацией "
                                    "или фотографией, возможно чуть длинее первого, но не слишком.</p>"
                                ),
                            },
                        },
                        {
                            "type": "section",
                            "value": {
                                "variant": "traditions",
                                "heading": "Традиции",
                                "text": (
                                    "<p>Описание более развернутое, также подкрепленное визуализацией "
                                    "или фотографией, возможно чуть длинее первого, но не слишком.</p>"
                                ),
                                "image": ensure_image_id("photo-traditions", "assets/img/photo-traditions.webp"),
                                "image_alt": "Встреча ветеранов здравоохранения",
                                "button_text": "Перейти в раздел",
                                "button_url": "#",
                            },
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

        legacy = root.get_children().filter(slug="legacy-home").first()
        if legacy is not None:
            legacy.delete()
            self.stdout.write(self.style.SUCCESS("удалена старая страница-заглушка"))

        vacancies_page = VacancyIndexPage.objects.child_of(home).filter(slug="vacancies").first()
        if vacancies_page is None:
            vacancies_page = home.add_child(
                instance=VacancyIndexPage(
                    title="Вакансии",
                    slug="vacancies",
                    intro="Актуальные вакансии медицинских организаций Свердловской области.",
                    per_page=10,
                )
            )
            vacancies_page.save_revision().publish()
            self.stdout.write(self.style.SUCCESS("создана страница вакансий"))

        if home.vacancies_page_id != vacancies_page.id:
            home.vacancies_page = vacancies_page
            home.save_revision().publish()
            self.stdout.write(self.style.SUCCESS("раздел вакансий на главной связан со страницей"))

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

        settings_obj = SiteSettings.for_site(site) if site else None
        if settings_obj is not None and not settings_obj.socials:
            settings_obj.footer_heading = "Как добраться?"
            settings_obj.socials = [
                {"type": "social", "value": {"network": "vk", "url": "#", "label": "ВКонтакте"}},
                {"type": "social", "value": {"network": "max", "url": "#", "label": "MAX"}},
            ]
            settings_obj.footer_contacts = [
                {
                    "type": "contact",
                    "value": {
                        "icon": ensure_image_id("icon-pin", "assets/img/icons/pin.png"),
                        "text": "Свердловская обл., г. Екатеринбург, ул. Карла Либкнехта, 8Б",
                        "link": "",
                    },
                },
                {
                    "type": "contact",
                    "value": {
                        "icon": ensure_image_id("icon-phone", "assets/img/icons/phone.png"),
                        "text": "+7 (343) 287-57-36 (доб. 5040)",
                        "link": "tel:+73432875736",
                    },
                },
                {
                    "type": "contact",
                    "value": {
                        "icon": ensure_image_id("icon-mail", "assets/img/icons/mail.png"),
                        "text": "umsep@mail.ru",
                        "link": "mailto:umsep@mail.ru",
                    },
                },
                {
                    "type": "contact",
                    "value": {
                        "icon": ensure_image_id("icon-clock", "assets/img/icons/clock.png"),
                        "text": "Пн-Пт с 9:00 до 18:00",
                        "link": "",
                    },
                },
            ]
            settings_obj.map_embed_url = MAP_URL
            settings_obj.save()
            self.stdout.write(self.style.SUCCESS("заполнены настройки сайта"))

        demo_vacancies = [
            {
                "title": "Врач-педиатр участковый",
                "salary": "108 000 - 120 000 ₽",
                "organization": "Детская городская больница № 9",
                "city": "Екатеринбург",
                "specialty": "Педиатрия",
                "employment_type": Vacancy.EmploymentType.FULL,
                "address": "Свердловская обл., г. Екатеринбург, Решётская ул., 51, жилой район Семь Ключей",
                "schedule": "Полный рабочий день",
                "experience": "От 2 лет",
                "education": "Высшее",
                "external_url": "https://medical-rabota66.ru/",
            },
            {
                "title": "Медицинская сестра",
                "salary": "62 000 - 74 000 ₽",
                "organization": "Городская поликлиника № 14",
                "city": "Екатеринбург",
                "specialty": "Сестринское дело",
                "employment_type": Vacancy.EmploymentType.FULL,
                "address": "Свердловская обл., г. Екатеринбург, ул. Сулимова, 31",
                "schedule": "Сменный график",
                "experience": "Без опыта",
                "education": "Среднее профессиональное",
                "external_url": "https://medical-rabota66.ru/",
            },
            {
                "title": "Фельдшер скорой помощи",
                "salary": "78 000 - 92 000 ₽",
                "organization": "Станция скорой медицинской помощи",
                "city": "Нижний Тагил",
                "specialty": "Скорая медицинская помощь",
                "employment_type": Vacancy.EmploymentType.PART,
                "address": "Свердловская обл., г. Нижний Тагил, ул. Ленина, 40",
                "schedule": "Сутки через двое",
                "experience": "От 1 года",
                "education": "Среднее профессиональное",
                "external_url": "https://medical-rabota66.ru/",
            },
        ]
        for data in demo_vacancies:
            vacancy = Vacancy.objects.filter(title=data["title"]).first()
            if vacancy is None:
                Vacancy.objects.create(**data)
                continue
            # Дополняем только пустые поля, ручные правки не перезаписываем.
            changed = []
            for field in ("city", "specialty", "employment_type"):
                if not getattr(vacancy, field) and data.get(field):
                    setattr(vacancy, field, data[field])
                    changed.append(field)
            if changed:
                vacancy.save(update_fields=changed)
        self.stdout.write(self.style.SUCCESS("вакансии готовы"))

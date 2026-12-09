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

from web.models import (
    FlexPage,
    HomePage,
    MentoringPage,
    ProfessionalPage,
    SiteSettings,
    Vacancy,
    VacancyIndexPage,
)

MAP_CENTER = "60.612853,56.836953"
MAP_ZOOM = 17
MAP_LINK = (
    "https://yandex.ru/maps/org/"
    "uralskiy_institut_upravleniya_zdravookhraneniyem_imeni_a_b_blokhina/73360750255/"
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
                    hero_title="Заряжаем кадры\nв медицине",
                    hero_subtitle="Региональный кадровый центр\nздравоохранения Свердловской области",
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
                                "lead": "Мы верим, что сильное здравоохранение начинается с людей.",
                                "note": "",
                                "text": (
                                    "<p>Региональный кадровый центр здравоохранения Свердловской области "
                                    "помогает медикам находить свой профессиональный путь, а медицинским "
                                    "организациям — формировать команды, способные менять качество жизни "
                                    "жителей региона. Мы развиваем наставничество, поддерживаем специалистов "
                                    "и создаем условия для их роста.</p>"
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
                                    "<p><strong>— это уверенность в профессиональном пути.</strong> "
                                    "Мы помогаем медицинским работникам на каждом этапе: от первого шага "
                                    "в профессию до новых карьерных возможностей. Центр сопровождает "
                                    "школьников, студентов, молодых специалистов, развивает наставничество "
                                    "и помогает организациям формировать сильные, мотивированные команды.</p>"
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
                                    "<p><strong>— это основа настоящего партнерства.</strong> "
                                    "Мы выстраиваем честный диалог между специалистами, медицинскими "
                                    "организациями и образовательными учреждениями. Когда понятны ожидания, "
                                    "возможности и цели, появляется основа для долгосрочного и эффективного "
                                    "сотрудничества.</p>"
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
                                    "<p><strong>— это возможность становиться сильнее.</strong> "
                                    "Мы создаем условия для профессионального роста: обучения, обмена опытом, "
                                    "наставничества и карьерного продвижения. Наша задача — помочь каждому "
                                    "специалисту раскрыть потенциал и найти свое место в здравоохранении региона.</p>"
                                ),
                            },
                        },
                        {
                            "type": "section",
                            "value": {
                                "variant": "traditions",
                                "heading": "Традиции",
                                "text": (
                                    "<p><strong>— это связь поколений и живая история медицины.</strong> "
                                    "Мы опираемся на накопленный опыт регионального здравоохранения, "
                                    "поддерживаем преемственность поколений и сохраняем верность высоким "
                                    "стандартам медицинской этики и служения людям.</p>"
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

        mentoring_page = MentoringPage.objects.child_of(home).filter(slug="mentoring").first()
        if mentoring_page is None:
            mentoring_page = home.add_child(
                instance=MentoringPage(
                    title="Наставничество",
                    slug="mentoring",
                    hero_image=ensure_image("mentoring-hero", "assets/img/mentoring/hero.webp"),
                    hero_alt="Медицинские работники в отделении больницы",
                    links=[
                        {"type": "link", "value": {"text": "Нормативные документы", "url": "#"}},
                        {"type": "link", "value": {"text": "Лучшие практики", "url": "#"}},
                        {
                            "type": "link",
                            "value": {"text": 'Пары "наставник-наставляемый"', "url": "#"},
                        },
                    ],
                    body=[
                        {
                            "type": "hotline",
                            "value": {
                                "heading": "Горячая\nлиния",
                                "text": (
                                    "<p>В региональном кадровом центре здравоохранения Свердловской "
                                    "области заработала горячая линия по вопросам наставничества "
                                    "в сфере здравоохранения</p>"
                                ),
                                "phone": "+7 (343) 287-57-36 доб. 5025",
                                "phone_tel": "+73432875736",
                                "email": "nastavnik_ural@umsep.ru",
                            },
                        },
                        {
                            "type": "list_section",
                            "value": {
                                "heading": "На «горячую линию» могут обратиться:",
                                "heading_weight": "ink",
                                "top_gap": True,
                                "items": [
                                    {
                                        "title": "Молодые специалисты",
                                        "description": (
                                            "для которых наставничество является обязательным "
                                            "элементом карьерного развития"
                                        ),
                                    },
                                    {
                                        "title": "Потенциальные наставники",
                                        "description": (
                                            "заинтересованные в ознакомлении со своими правами "
                                            "и обязанностями, согласно новому законодательству"
                                        ),
                                    },
                                    {
                                        "title": "Другие медицинские специалисты",
                                        "description": (
                                            "заинтересованные в информировании о мерах социальной "
                                            "и материальной поддержки со стороны работодателя"
                                        ),
                                    },
                                ],
                            },
                        },
                        {
                            "type": "text_section",
                            "value": {
                                "lead": (
                                    "Институт наставничества является ключевым элементом кадрового "
                                    "развития системы здравоохранения."
                                ),
                                "text": (
                                    "<p>Он не ограничивается трансляцией профессиональных знаний, "
                                    "а направлен на формирование у молодых специалистов осознанного "
                                    "и ответственного отношения к профессии.</p>"
                                    "<p>Наставничество призвано стать связующим звеном между "
                                    "теоретической подготовкой и практической деятельностью, "
                                    "обеспечивая преемственность поколений и сохранение традиций "
                                    "отечественной медицины.</p>"
                                    "<p>Наставник помогает начинающему врачу освоить навыки принятия "
                                    "решений в нестандартных клинических ситуациях, соблюдать "
                                    "профессиональную этику, эффективно взаимодействовать с коллективом "
                                    "и пациентами. Такая поддержка способствует предотвращению "
                                    "эмоционального выгорания и укрепляет кадровый потенциал медицинской "
                                    "отрасли в целом.</p>"
                                ),
                            },
                        },
                        {
                            "type": "list_section",
                            "value": {
                                "heading": "Возможности для молодых специалистов",
                                "heading_weight": "normal",
                                "top_gap": False,
                                "items": [
                                    {
                                        "title": "Безопасный старт",
                                        "description": (
                                            "Помощь в адаптации к клиническим рекомендациям и протоколам, "
                                            "работе с ЕМИАС и правильному оформлению документов - без штрафов "
                                            "и претензий."
                                        ),
                                    },
                                    {
                                        "title": "Отработка навыков",
                                        "description": (
                                            "Освоение практических навыков (например, катетеризация, "
                                            "перевязки, венепункция) и ассистирование на операциях под "
                                            "контролем наставника."
                                        ),
                                    },
                                    {
                                        "title": "Клиническое мышление",
                                        "description": (
                                            "Умение действовать при дефиците времени, распознавать "
                                            "нетипичные симптомы и разбирать ошибки в безопасной среде."
                                        ),
                                    },
                                    {
                                        "title": "Карьерный рост",
                                        "description": (
                                            "Рекомендация наставника для получения новых компетенций, "
                                            "участия в конкурсах и стажировках."
                                        ),
                                    },
                                    {
                                        "title": "Психологическая поддержка",
                                        "description": (
                                            "Снижение тревожности и выгорания, помощь в общении с тяжелыми "
                                            "пациентами и их родственниками."
                                        ),
                                    },
                                    {
                                        "title": "Юридическая защита",
                                        "description": (
                                            "Разделение ответственности на старте и обучение правильному "
                                            "оформлению отказов, согласий - чтобы избежать судебных рисков."
                                        ),
                                    },
                                ],
                            },
                        },
                        {
                            "type": "cards_section",
                            "value": {
                                "heading": "Ключевые нововведения:",
                                "cards": [
                                    {"title": "Обязательность и сроки", "icon": "clock"},
                                    {"title": "Требования к наставнику", "icon": "list"},
                                    {"title": "Оплата и стимулирование", "icon": "wallet"},
                                    {"title": "Упрощение для сельской местности", "icon": "house"},
                                ],
                            },
                        },
                        {
                            "type": "text_section",
                            "value": {
                                "lead": "",
                                "is_last": True,
                                "text": (
                                    "<p>В условиях медицинского прогресса наставничество требует нового "
                                    "осмысления. Оно становится высшим искусством управления: не просто "
                                    "научить приемам, а зажечь интерес к профессии и раскрыть потенциал "
                                    "молодого врача.</p>"
                                ),
                            },
                        },
                    ],
                )
            )
            mentoring_page.save_revision().publish()
            self.stdout.write(self.style.SUCCESS("создана страница «Наставничество»"))

        if mentoring_page.hero_mobile_image_id is None:
            mobile_image = ensure_image("mentoring-hero-mobile", "assets/img/mentoring/hero-mobile.webp")
            if mobile_image is not None:
                mentoring_page.hero_mobile_image = mobile_image
                mentoring_page.save_revision().publish()
                self.stdout.write(self.style.SUCCESS("добавлено мобильное изображение «Наставничества»"))

        professional_page = ProfessionalPage.objects.child_of(home).filter(slug="professional").first()
        if professional_page is None:
            professional_page = home.add_child(
                instance=ProfessionalPage(
                    title="Профессиональное развитие",
                    slug="professional",
                    cta_text="Подать заявку",
                    cta_url="#",
                    cards=[
                        {"type": "card", "value": {"title": "Календарь мероприятий", "icon": "calendar", "url": "#"}},
                        {"type": "card", "value": {"title": "Аттестация", "icon": "check", "url": "#"}},
                        {"type": "card", "value": {"title": "Вебинары", "icon": "video", "url": "#"}},
                        {
                            "type": "card",
                            "value": {
                                "title": "Программы повышения квалификации",
                                "icon": "cap",
                                "url": "#",
                            },
                        },
                        {
                            "type": "card",
                            "value": {
                                "title": "Программы профессиональной подготовки",
                                "icon": "book",
                                "url": "#",
                            },
                        },
                        {
                            "type": "card",
                            "value": {"title": "Часто задаваемые вопросы", "icon": "question", "url": "#"},
                        },
                    ],
                )
            )
            professional_page.save_revision().publish()
            self.stdout.write(self.style.SUCCESS("создана страница «Профессиональное развитие»"))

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
                        "text": "Свердловская обл., г. Екатеринбург,\nул. Карла Либкнехта, 8Б",
                        "link": "",
                    },
                },
                {
                    "type": "contact",
                    "value": {
                        "icon": ensure_image_id("icon-phone", "assets/img/icons/phone.png"),
                        "text": "+7 (343) 287-57-36",
                        "link": "tel:+73432875736",
                    },
                },
                {
                    "type": "contact",
                    "value": {
                        "icon": ensure_image_id("icon-mail", "assets/img/icons/mail.png"),
                        "text": "umsep-public@mis66.ru",
                        "link": "mailto:umsep-public@mis66.ru",
                    },
                },
                {
                    "type": "contact",
                    "value": {
                        "icon": ensure_image_id("icon-clock", "assets/img/icons/clock.png"),
                        "text": "Пн-Пт с 9:00 до 17:30",
                        "link": "",
                    },
                },
            ]
            settings_obj.map_center = MAP_CENTER
            settings_obj.map_zoom = MAP_ZOOM
            settings_obj.map_marker = MAP_CENTER
            settings_obj.map_link = MAP_LINK
            settings_obj.save()
            self.stdout.write(self.style.SUCCESS("заполнены настройки сайта"))

        # Существующие настройки: доводим карту до новых полей (виджет -> статическая карта).
        if settings_obj is not None and not settings_obj.map_center:
            settings_obj.map_center = MAP_CENTER
            settings_obj.map_zoom = MAP_ZOOM
            settings_obj.map_marker = MAP_CENTER
            settings_obj.map_link = MAP_LINK
            settings_obj.save(update_fields=["map_center", "map_zoom", "map_marker", "map_link"])
            self.stdout.write(self.style.SUCCESS("настроена статическая карта в подвале"))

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

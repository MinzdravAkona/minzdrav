"""Создание главной страницы, настроек сайта и базового наполнения.

Команда идемпотентна: повторный запуск ничего не дублирует.
Картинки из присланной вёрстки импортируются в медиатеку, чтобы страница
сразу выглядела как макет, а редактор мог заменить их в админке.
"""
from datetime import date, datetime
from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand
from django.utils import timezone

from wagtail.images import get_image_model
from wagtail.models import Page, Site

from web.attestation_seed import ATTESTATION_SEED
from web.faq_seed import FAQ_SEED
from web.models import (
    FlexPage,
    HomePage,
    MentoringPage,
    ProfessionalPage,
    ReservePage,
    SchoolPage,
    StudentsPage,
    SiteSettings,
    Vacancy,
    VacancyIndexPage,
    CalendarEvent,
    CalendarPage,
    AttestationPage,
    FaqPage,
    Webinar,
    WebinarsPage,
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
                    note=(
                        "Работа в медицинских организациях Свердловской области "
                        "и поддержка медицинских работников."
                    ),
                    list_heading="Вакансии в РКЦЗ СО",
                    contacts_heading="Контакты",
                    panels=[
                        {
                            "type": "panel",
                            "value": {
                                "icon": "panel-1",
                                "title": "Вакансии",
                                "button_text": "Перейти",
                                "button_url": "#rkcz",
                            },
                        },
                        {
                            "type": "panel",
                            "value": {
                                "icon": "panel-2",
                                "title": "Вакансии в РКЦЗ СО",
                                "button_text": "Смотреть",
                                "button_url": "#rkcz",
                            },
                        },
                        {
                            "type": "panel",
                            "value": {
                                "icon": "panel-3",
                                "title": "Меры социальной поддержки",
                                "button_text": "Перейти",
                                "button_url": "#",
                            },
                        },
                        {
                            "type": "panel",
                            "value": {
                                "icon": "panel-4",
                                "title": "Отправить резюме",
                                "link_text": "Форма резюме",
                                "link_url": "#",
                                "button_text": "Отправить",
                                "button_url": "#",
                            },
                        },
                    ],
                    contacts=[
                        {
                            "type": "contact",
                            "value": {
                                "title": "Вопросы\nпо трудоустройству",
                                "lines": [
                                    {"text": "+7 (343) 287-57-36 (доб. 5040)", "url": ""},
                                    {"text": "umsep@mail.ru", "url": "mailto:umsep@mail.ru"},
                                    {"text": "Пн-Пт с 9:00 до 18:00", "url": ""},
                                ],
                            },
                        }
                    ],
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
                    ],
                    body=[
                        {
                            "type": "hotline",
                            "value": {
                                "heading": "Горячая\nлиния",
                                "text": (
                                    "<p>В региональном кадровом центре здравоохранения Свердловской "
                                    "области горячая линия по вопросам наставничества "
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
                    hero_image=ensure_image("mentoring-hero", "assets/img/mentoring/hero.webp"),
                    hero_mobile_image=ensure_image("mentoring-hero-mobile", "assets/img/mentoring/hero-mobile.webp"),
                    hero_alt="Медицинские работники в отделении больницы",
                    note="Ищете предстоящие вебинары?\nРасписание и регистрация — в календаре.",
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
        # Существующая страница «Профессиональное развитие»: доводим фото и плашку.
        if professional_page is not None:
            filled = []
            if not professional_page.hero_image:
                professional_page.hero_image = ensure_image(
                    "mentoring-hero", "assets/img/mentoring/hero.webp"
                )
                filled.append("hero_image")
            if not professional_page.hero_mobile_image:
                professional_page.hero_mobile_image = ensure_image(
                    "mentoring-hero-mobile", "assets/img/mentoring/hero-mobile.webp"
                )
                filled.append("hero_mobile_image")
            if not professional_page.hero_alt:
                professional_page.hero_alt = "Медицинские работники в отделении больницы"
                filled.append("hero_alt")
            if not professional_page.note:
                professional_page.note = (
                    "Ищете предстоящие вебинары?\n"
                    "Расписание и регистрация — в календаре."
                )
                filled.append("note")
            if filled:
                professional_page.save_revision().publish()
                self.stdout.write(
                    self.style.SUCCESS(
                        "добавлены фото и плашка «Профессионального развития»: " + ", ".join(filled)
                    )
                )
        webinars_page = WebinarsPage.objects.child_of(home).filter(slug="webinars").first()
        if webinars_page is None:
            webinars_page = home.add_child(
                instance=WebinarsPage(
                    title="Вебинары",
                    slug="webinars",
                    note=(
                        "<p>Ищете предстоящие вебинары?<br>"
                        "Расписание и регистрация — "
                        "<a href=\"/calendar/\">в календаре</a>.</p>"
                    ),
                    new_heading="Новые записи",
                    archive_heading="Архив вебинаров",
                    search_heading="Поиск",
                    new_count=3,
                )
            )
            webinars_page.save_revision().publish()
            self.stdout.write(self.style.SUCCESS("создана страница «Вебинары»"))

        if not Webinar.objects.exists():
            thumb = ensure_image("webinar-thumb", "assets/img/webinars/thumb.webp")
            video_path = Path(settings.STATIC_ROOT) / "assets/video/webinar.mp4"
            video_name = ""
            demo_webinars = [
                ("Наставничество в медицинской организации", "Спикер", date(2026, 11, 20), "58:20", "Наставничество", "Врачи", True),
                ("Как подготовить кадровый резерв", "Спикер", date(2026, 11, 12), "41:10", "Профессиональное развитие", "Организаторы здравоохранения", True),
                ("Аттестация: отвечаем на частые вопросы", "Спикер", date(2026, 10, 28), "1:12:05", "Образование", "Медицинские сёстры", True),
                ("Работа с молодыми специалистами", "Спикер", date(2026, 9, 15), "27:44", "Наставничество", "Врачи", False),
                ("Развитие команд в медицинских учреждениях", "Спикер", date(2025, 12, 3), "52:10", "Профессиональное развитие", "Организаторы здравоохранения", False),
                ("Практика наставничества: разбор кейсов", "Спикер", date(2025, 11, 19), "1:04:40", "Наставничество", "Врачи", False),
                ("Профессиональное развитие среднего персонала", "Спикер", date(2025, 6, 11), "48:05", "Образование", "Медицинские сёстры", False),
                ("Поступление в медицинский вуз: что важно знать", "Спикер", date(2024, 5, 22), "39:30", "Образование", "Студенты", False),
                ("Ординатура: выбор и подготовка", "Спикер", date(2024, 4, 10), "44:15", "Образование", "Ординаторы", False),
                ("Кадровый резерв: как выстроить систему", "Спикер", date(2024, 2, 14), "1:01:00", "Профессиональное развитие", "Врачи", False),
                ("Наставник и наставляемый: первые шаги", "Спикер", date(2023, 10, 5), "33:20", "Наставничество", "Медицинские сёстры", False),
                ("Абитуриентам: куда идти учиться", "Спикер", date(2023, 3, 16), "29:50", "Образование", "Студенты", False),
            ]
            for title, speaker, day, duration, topic, audience, is_new in demo_webinars:
                webinar = Webinar(
                    title=title,
                    speaker=speaker,
                    date=day,
                    duration=duration,
                    topic=topic,
                    audience=audience,
                    is_new=is_new,
                )
                if thumb:
                    webinar.thumbnail = thumb
                if video_path.exists():
                    if video_name:
                        webinar.video_file.name = video_name
                    else:
                        with video_path.open("rb") as handle:
                            webinar.video_file.save("webinar.mp4", File(handle), save=False)
                        video_name = webinar.video_file.name
                webinar.save()
            self.stdout.write(self.style.SUCCESS("добавлены демонстрационные вебинары"))
        # ---------- Календарь мероприятий ----------
        calendar_page = CalendarPage.objects.child_of(home).filter(slug="calendar").first()
        if calendar_page is None:
            calendar_page = home.add_child(
                instance=CalendarPage(
                    title="Календарь мероприятий",
                    slug="calendar",
                    note="Конференции, семинары, вебинары и курсы",
                    how_button_url="#",
                    contacts_value="+7 (343) 287-57-36 (доб. 5040)\numsep@mail.ru\nПн–Пт с 9:00 до 18:00",
                    contacts_button_url="#",
                    steps=[
                        {"type": "step", "value": "Выберите мероприятие"},
                        {"type": "step", "value": "Нажмите «Зарегистрироваться» и заполните форму"},
                        {"type": "step", "value": "Получите подтверждение на электронную почту"},
                        {"type": "step", "value": "Получите ссылку или адрес за 5 дней до начала"},
                        {"type": "step", "value": "После участия получите сертификат / удостоверение"},
                    ],
                )
            )
            calendar_page.save_revision().publish()
            self.stdout.write(self.style.SUCCESS("создана страница «Календарь мероприятий»"))


        if not CalendarEvent.objects.exists():
            nearest_image = ensure_image("calendar-nearest", "assets/img/photo-doc.webp")
            demo_url = "https://medical-rabota66.ru/"
            tz = timezone.get_current_timezone()

            events = [
                ("Итоговая конференция «Кадры здравоохранения Свердловской области»", datetime(2026, 12, 12, 10, 0), datetime(2026, 12, 12, 15, 0), "ул. Карла Либкнехта, 8", "mixed", "conference", "doctors"),
                ("Вебинар: наставничество в медицинской организации", datetime(2026, 12, 20, 14, 0), datetime(2026, 12, 20, 16, 0), "", "online", "webinar", "doctors"),
                ("Семинар: как сформировать кадровый резерв", datetime(2027, 1, 15, 10, 0), datetime(2027, 1, 15, 13, 0), "ул. Карла Либкнехта, 8", "offline", "seminar", "doctors"),
                ("Круглый стол: профессиональное развитие среднего персонала", datetime(2027, 1, 28, 9, 0), datetime(2027, 1, 28, 18, 0), "ул. Карла Либкнехта, 8", "mixed", "roundtable", "nurses"),
                ("Игра: командообразование в медицинской организации", datetime(2027, 2, 10, 11, 0), datetime(2027, 2, 10, 12, 30), "ул. Карла Либкнехта, 8", "offline", "game", "students"),
                ("Вебинар: аттестация — отвечаем на частые вопросы", datetime(2026, 11, 20, 15, 0), datetime(2026, 11, 20, 16, 30), "", "online", "webinar", "nurses"),
                ("Конференция «Развитие команд в медицинских учреждениях»", datetime(2026, 6, 15, 10, 0), datetime(2026, 6, 15, 17, 0), "ул. Карла Либкнехта, 8", "offline", "conference", "doctors"),
                ("Семинар: практика наставничества", datetime(2025, 12, 5, 14, 0), datetime(2025, 12, 5, 17, 0), "", "online", "seminar", "doctors"),
                ("Круглый стол: кадровая политика региона", datetime(2025, 3, 10, 11, 0), datetime(2025, 3, 10, 14, 0), "ул. Карла Либкнехта, 8", "mixed", "roundtable", "doctors"),
            ]

            for index, (title, start, end, place, fmt, etype, audience) in enumerate(events):
                event = CalendarEvent(
                    title=title,
                    date_start=timezone.make_aware(start, tz),
                    date_end=timezone.make_aware(end, tz),
                    place=place,
                    format=fmt,
                    event_type=etype,
                    audience=audience,
                )
                if index < 5 and nearest_image:
                    event.image = nearest_image
                if index < 5:
                    event.registration_url = demo_url
                    event.details_url = demo_url
                else:
                    event.materials_url = demo_url
                    event.recording_url = demo_url
                event.save()
            self.stdout.write(self.style.SUCCESS("добавлены демонстрационные мероприятия"))
        # ---------- Кадровый резерв ----------
        reserve_page = ReservePage.objects.child_of(home).filter(slug="reserve").first()
        if reserve_page is None:
            reserve_photo = ensure_image("reserve-photo", "assets/img/reserve/photo.webp")
            reserve_photo_mobile = ensure_image("reserve-photo-mobile", "assets/img/reserve/photo-mobile.webp")
            reserve_page = home.add_child(
                instance=ReservePage(
                    title="Кадровый резерв",
                    slug="reserve",
                    note=(
                        "Кадровый резерв — возможность развиваться,\n"
                        "участвовать в отборе и строить профессиональный маршрут\n"
                        "внутри организации."
                    ),
                    photo=reserve_photo,
                    photo_mobile=reserve_photo_mobile,
                    cards=[
                        {
                            "type": "card",
                            "value": {
                                "title": "Порядок формирования",
                                "description": "Как формируется резерв и этапы отбора",
                                "button_text": "Подробнее",
                                "url": "#",
                            },
                        },
                        {
                            "type": "card",
                            "value": {
                                "title": "Профессиональный маршрут",
                                "description": "Как определить цели и развиваться",
                                "button_text": "Подробнее",
                                "url": "#",
                            },
                        },
                        {
                            "type": "card",
                            "value": {
                                "title": "Подать заявку",
                                "description": "Как отправить заявку",
                                "button_text": "Подать заявку",
                                "url": "#",
                            },
                        },
                    ],
                )
            )
            reserve_page.save_revision().publish()
            self.stdout.write(self.style.SUCCESS("создана страница «Кадровый резерв»"))
        # ---------- Школьникам и абитуриентам ----------
        school_page = SchoolPage.objects.child_of(home).filter(slug="school").first()
        if school_page is None:
            school_page = home.add_child(
                instance=SchoolPage(
                    title="Школьникам и абитуриентам",
                    slug="school",
                    note=(
                        "Школьникам и абитуриентам — возможность развиваться,\n"
                        "участвовать в отборе и строить профессиональный маршрут\n"
                        "внутри организации."
                    ),
                    photo=ensure_image("reserve-photo", "assets/img/reserve/photo.webp"),
                    photo_mobile=ensure_image(
                        "reserve-photo-mobile", "assets/img/reserve/photo-mobile.webp"
                    ),
                    cards=[
                        {
                            "type": "card",
                            "value": {
                                "title": "Профориентация",
                                "button_text": "Подробнее",
                                "url": "#",
                            },
                        },
                        {
                            "type": "card",
                            "value": {
                                "title": "Как стать студентом-целевиком",
                                "button_text": "Подробнее",
                                "url": "#",
                            },
                        },
                        {
                            "type": "card",
                            "value": {
                                "title": "Дополнительные баллы при поступлении",
                                "button_text": "Подробнее",
                                "url": "#",
                            },
                        },
                    ],
                )
            )
            school_page.save_revision().publish()
            self.stdout.write(self.style.SUCCESS("создана страница «Школьникам и абитуриентам»"))
        # ---------- Студентам и выпускникам ----------
        students_page = StudentsPage.objects.child_of(home).filter(slug="students").first()
        if students_page is None:
            students_page = home.add_child(
                instance=StudentsPage(
                    title="Студентам и выпускникам",
                    slug="students",
                    note=(
                        "Студентам и выпускникам - это поле под предполагаемый текст, "
                        "пока что здесь рыба"
                    ),
                    photo=ensure_image("reserve-photo", "assets/img/reserve/photo.webp"),
                    photo_mobile=ensure_image(
                        "reserve-photo-mobile", "assets/img/reserve/photo-mobile.webp"
                    ),
                    calendar_text="Календарь мероприятий",
                    calendar_url="/calendar/",
                    cards=[
                        {"type": "card", "value": {"icon": "cap", "title": "Целевое обучение"}},
                        {
                            "type": "card",
                            "value": {"icon": "med", "title": "Трудоустройство ординаторов"},
                        },
                        {
                            "type": "card",
                            "value": {"icon": "hand", "title": "Наставничество для выпускников"},
                        },
                        {"type": "card", "value": {"icon": "home", "title": "Запасная плашка"}},
                    ],
                    actions=[
                        {
                            "type": "button",
                            "value": {"text": "Профессиональное развитие", "url": "/professional/"},
                        },
                        {"type": "button", "value": {"text": "Вакансии", "url": "/vacancies/"}},
                    ],
                )
            )
            students_page.save_revision().publish()
            self.stdout.write(self.style.SUCCESS("создана страница «Студентам и выпускникам»"))
        # ---------- Часто задаваемые вопросы ----------
        faq_page = FaqPage.objects.child_of(home).filter(slug="faq").first()
        if faq_page is None:
            topics = []
            for topic in FAQ_SEED["topics"]:
                tab_labels = {tab["value"]: tab["label"] for tab in topic["tabs"]}
                sections = []
                for section in topic["sections"]:
                    sections.append(
                        {
                            "tab_label": tab_labels.get(section["topic"], section["heading"]),
                            "heading": section["heading"],
                            "questions": [
                                {
                                    "question": question["question"],
                                    "answer": question["answer"],
                                    "documents": [
                                        {"title": doc["title"], "url": doc["url"]}
                                        for doc in question["docs"]
                                    ],
                                }
                                for question in section["questions"]
                            ],
                        }
                    )
                topics.append(
                    {
                        "type": "topic",
                        "value": {
                            "title": topic["title"],
                            "anchor": topic["anchor"],
                            "sections": sections,
                            "miss": topic["miss"],
                        },
                    }
                )

            contacts = [
                {
                    "type": "contact",
                    "value": {"title": item["title"], "lines": item["lines"]},
                }
                for item in FAQ_SEED["contacts"]
            ]

            faq_page = home.add_child(
                instance=FaqPage(
                    title="Часто задаваемые вопросы",
                    slug="faq",
                    note="Ответы на вопросы об аттестации и об обучении",
                    search_label="Поиск",
                    search_placeholder="Введите слово, например «отчёт»",
                    topics_heading="Выберите тему",
                    topic_all_label="Все",
                    topics=topics,
                    contacts_heading="Контакты",
                    contacts=contacts,
                )
            )
            faq_page.save_revision().publish()
            self.stdout.write(self.style.SUCCESS("создана страница «Частые вопросы»"))
        # кнопка «Частые вопросы» в календаре ведёт на страницу вопросов
        if calendar_page is not None and faq_page is not None:
            if not calendar_page.how_button_url or calendar_page.how_button_url == "#":
                calendar_page.how_button_url = "/faq/"
                calendar_page.save_revision().publish()
                self.stdout.write(self.style.SUCCESS("кнопка «Частые вопросы» связана со страницей"))
        # ---------- Аттестация специалистов ----------
        attestation_page = AttestationPage.objects.child_of(home).filter(slug="attestation").first()
        if attestation_page is None:
            source = ATTESTATION_SEED
            attestation_page = home.add_child(
                instance=AttestationPage(
                    title=source["title"],
                    slug="attestation",
                    note=source["note"],
                    hero_image=ensure_image("mentoring-hero", "assets/img/mentoring/hero.webp"),
                    hero_mobile_image=ensure_image(
                        "mentoring-hero-mobile", "assets/img/mentoring/hero-mobile.webp"
                    ),
                    hero_alt="Медицинские работники в отделении больницы",
                    top_buttons=[{"type": "button", "value": item} for item in source["top_buttons"]],
                    info=[{"type": "row", "value": item} for item in source["info"]],
                    steps=[{"type": "step", "value": item} for item in source["steps"]],
                    categories=[{"type": "cat", "value": item} for item in source["categories"]],
                    category_notes=[{"type": "note", "value": item} for item in source["category_notes"]],
                    category_buttons=[
                        {"type": "button", "value": item} for item in source["category_buttons"]
                    ],
                    facts=[{"type": "fact", "value": item} for item in source["facts"]],
                    admission_cards=[
                        {"type": "card", "value": item} for item in source["admission_cards"]
                    ],
                    admission_buttons=[
                        {"type": "button", "value": item} for item in source["admission_buttons"]
                    ],
                    contacts=[{"type": "contact", "value": item} for item in source["contacts"]],
                    wish_text=source["wish"],
                )
            )
            attestation_page.save_revision().publish()
            self.stdout.write(self.style.SUCCESS("создана страница «Аттестация специалистов»"))
        # ---------- доводка существующих страниц после обновления макета ----------
        if webinars_page is not None and "в календаре" in (webinars_page.note or "") and "<a" not in (webinars_page.note or ""):
            webinars_page.note = (
                "<p>Ищете предстоящие вебинары?<br>"
                "Расписание и регистрация — "
                "<a href=\"/calendar/\">в календаре</a>.</p>"
            )
            webinars_page.save_revision().publish()
            self.stdout.write(self.style.SUCCESS("обновлён текст плашки «Вебинаров»"))

        if attestation_page is not None and not attestation_page.hero_image:
            attestation_page.hero_image = ensure_image(
                "mentoring-hero", "assets/img/mentoring/hero.webp"
            )
            attestation_page.hero_mobile_image = ensure_image(
                "mentoring-hero-mobile", "assets/img/mentoring/hero-mobile.webp"
            )
            attestation_page.hero_alt = "Медицинские работники в отделении больницы"
            attestation_page.save_revision().publish()
            self.stdout.write(self.style.SUCCESS("добавлено фото на страницу «Аттестация»"))

        if (
            vacancies_page is not None
            and not vacancies_page.panels
            and not vacancies_page.note
        ):
            vacancies_page.note = (
                "Работа в медицинских организациях Свердловской области "
                "и поддержка медицинских работников."
            )
            vacancies_page.list_heading = "Вакансии в РКЦЗ СО"
            vacancies_page.contacts_heading = "Контакты"
            vacancies_page.panels = [
                {
                    "type": "panel",
                    "value": {
                        "icon": "panel-1",
                        "title": "Вакансии",
                        "button_text": "Перейти",
                        "button_url": "#rkcz",
                    },
                },
                {
                    "type": "panel",
                    "value": {
                        "icon": "panel-2",
                        "title": "Вакансии в РКЦЗ СО",
                        "button_text": "Смотреть",
                        "button_url": "#rkcz",
                    },
                },
                {
                    "type": "panel",
                    "value": {
                        "icon": "panel-3",
                        "title": "Меры социальной поддержки",
                        "button_text": "Перейти",
                        "button_url": "#",
                    },
                },
                {
                    "type": "panel",
                    "value": {
                        "icon": "panel-4",
                        "title": "Отправить резюме",
                        "link_text": "Форма резюме",
                        "link_url": "#",
                        "button_text": "Отправить",
                        "button_url": "#",
                    },
                },
            ]
            vacancies_page.contacts = [
                {
                    "type": "contact",
                    "value": {
                        "title": "Вопросы\nпо трудоустройству",
                        "lines": [
                            {"text": "+7 (343) 287-57-36 (доб. 5040)", "url": ""},
                            {"text": "umsep@mail.ru", "url": "mailto:umsep@mail.ru"},
                            {"text": "Пн-Пт с 9:00 до 18:00", "url": ""},
                        ],
                    },
                }
            ]
            vacancies_page.save_revision().publish()
            self.stdout.write(self.style.SUCCESS("страница «Вакансии» наполнена по новому макету"))
        # Карточка «Вебинары» на странице «Профессиональное развитие» ведёт на новую страницу.
        if professional_page is not None:
            cards = []
            changed = False
            for card in professional_page.cards:
                value = card.value
                url = value.get("url") or ""
                target = {
                    "Вебинары": "/webinars/",
                    "Календарь мероприятий": "/calendar/",
                    "Аттестация": "/attestation/",
                    "Часто задаваемые вопросы": "/faq/",
                }
                if value.get("title") in target and url in ("", "#") and not value.get("page"):
                    url = target[value["title"]]
                    changed = True
                cards.append(
                    {
                        "type": "card",
                        "value": {
                            "title": value.get("title"),
                            "icon": value.get("icon"),
                            "page": value["page"].id if value.get("page") else None,
                            "url": url,
                        },
                    }
                )
            if changed:
                professional_page.cards = cards
                professional_page.save_revision().publish()
                self.stdout.write(self.style.SUCCESS("карточка «Вебинары» связана со страницей"))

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

        # Существующие настройки: дозаполняем поля карты по отдельности —
        # у части полей есть значения по умолчанию, поэтому проверка
        # «всё пусто» не срабатывала.
        if settings_obj is not None:
            filled = []
            if not settings_obj.map_center:
                settings_obj.map_center = MAP_CENTER
                filled.append("map_center")
            if not settings_obj.map_zoom:
                settings_obj.map_zoom = MAP_ZOOM
                filled.append("map_zoom")
            if not settings_obj.map_marker:
                settings_obj.map_marker = settings_obj.map_center or MAP_CENTER
                filled.append("map_marker")
            if not settings_obj.map_link:
                settings_obj.map_link = MAP_LINK
                filled.append("map_link")
            if filled:
                settings_obj.save(update_fields=filled)
                self.stdout.write(
                    self.style.SUCCESS("дозаполнены настройки карты: " + ", ".join(filled))
                )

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

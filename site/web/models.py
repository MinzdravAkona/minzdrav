from django.core.paginator import Paginator
from django.db import models
from django.db.models import Q
from django.utils import timezone
from urllib.parse import urlencode

from wagtail import blocks as wagtail_blocks
from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.contrib.settings.models import BaseSiteSetting, register_setting
from wagtail.fields import RichTextField, StreamField
from wagtail.models import Page
from wagtail.snippets.models import register_snippet

from . import blocks


class FlexPage(Page):
    """Универсальная страница: содержимое собирается редактором из блоков."""

    intro = models.CharField("Краткое описание", max_length=300, blank=True)
    body = StreamField(
        [
            ("heading", blocks.HeadingBlock()),
            ("rich_text", blocks.RichTextBlock()),
            ("image", blocks.ImageBlock()),
            ("quote", blocks.QuoteBlock()),
            ("cta", blocks.CTABlock()),
            ("accordion", blocks.AccordionBlock()),
        ],
        blank=True,
        verbose_name="Содержимое",
    )

    content_panels = Page.content_panels + [
        FieldPanel("intro"),
        FieldPanel("body"),
    ]

    template = "web/flex_page.html"

    class Meta:
        verbose_name = "Гибкая страница"
        verbose_name_plural = "Гибкие страницы"


class HomePage(Page):
    """Главная страница: баннер, слайдер анонсов и блоки до раздела «Вакансии»."""

    hero_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Фон баннера",
    )
    hero_title = models.CharField("Заголовок", max_length=120, default="Заряжаем кадры\nв медицине")
    hero_subtitle = models.CharField(
        "Подзаголовок",
        max_length=220,
        blank=True,
        help_text="Перенос строки — Enter.",
    )

    banners = StreamField(
        [("banner", blocks.BannerBlock())],
        blank=True,
        verbose_name="Слайдер баннеров",
        help_text="Узкие баннеры под шапкой: картинка и ссылка.",
    )
    body = StreamField(
        [("section", blocks.SectionBlock())],
        blank=True,
        verbose_name="Блоки страницы",
        help_text="Блоки от «Об организации» до «Традиции».",
    )
    vacancies_page = models.ForeignKey(
        "wagtailcore.Page",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Страница со списком вакансий",
    )
    vacancies_heading = models.CharField("Заголовок раздела вакансий", max_length=80, default="Вакансии", blank=True)
    vacancies_count = models.PositiveSmallIntegerField(
        "Сколько вакансий показывать",
        default=3,
        help_text="Сколько карточек вакансий выводить на главной странице.",
    )
    vacancies_button_text = models.CharField("Текст кнопки «все вакансии»", max_length=80, default="Больше вакансий", blank=True)

    content_panels = Page.content_panels + [
        MultiFieldPanel(
            [
                FieldPanel("hero_image"),
                FieldPanel("hero_title"),
                FieldPanel("hero_subtitle"),
            ],
            heading="Баннер под шапкой",
        ),
        FieldPanel("banners"),
        FieldPanel("body"),
        MultiFieldPanel(
            [
                FieldPanel("vacancies_heading"),
                FieldPanel("vacancies_count"),
                FieldPanel("vacancies_page"),
                FieldPanel("vacancies_button_text"),
            ],
            heading="Раздел «Вакансии»",
        ),
    ]

    template = "web/home_page.html"

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        count = self.vacancies_count or 3
        context["vacancies"] = Vacancy.objects.filter(is_active=True)[:count]
        return context

    class Meta:
        verbose_name = "Главная страница"
        verbose_name_plural = "Главные страницы"


@register_setting
class SiteSettings(BaseSiteSetting):
    """Сквозные настройки: соцсети в шапке, контакты и карта в подвале."""

    footer_heading = models.CharField("Заголовок подвала", max_length=80, default="Как добраться?", blank=True)
    socials = StreamField(
        [("social", blocks.SocialBlock())],
        blank=True,
        verbose_name="Соцсети в шапке",
    )
    footer_contacts = StreamField(
        [("contact", blocks.ContactItemBlock())],
        blank=True,
        verbose_name="Контакты в подвале",
    )
    map_center = models.CharField(
        "Карта: центр (долгота,широта)",
        max_length=60,
        blank=True,
        default="60.612853,56.836953",
        help_text="Формат: долгота,широта — как в адресной строке Яндекс.Карт.",
    )
    map_zoom = models.PositiveSmallIntegerField("Карта: масштаб", default=17)
    map_marker = models.CharField(
        "Карта: метка (долгота,широта)",
        max_length=60,
        blank=True,
        help_text="Если пусто, метка ставится в центр карты.",
    )
    map_link = models.URLField(
        "Карта: ссылка «Открыть в Яндекс.Картах»",
        max_length=500,
        blank=True,
    )

    panels = [
        FieldPanel("footer_heading"),
        FieldPanel("socials"),
        FieldPanel("footer_contacts"),
        MultiFieldPanel(
            [
                FieldPanel("map_center"),
                FieldPanel("map_zoom"),
                FieldPanel("map_marker"),
                FieldPanel("map_link"),
            ],
            heading="Карта в подвале",
        ),
    ]

    class Meta:
        verbose_name = "Настройки сайта"


@register_snippet
class Vacancy(models.Model):
    """Вакансия: отдельная запись, клик на сайте ведёт по внешней ссылке."""

    class EmploymentType(models.TextChoices):
        FULL = "full", "Полная занятость"
        PART = "part", "Частичная занятость"
        TEMPORARY = "temporary", "Временная работа"
        REMOTE = "remote", "Удалённая работа"

    title = models.CharField("Должность", max_length=200)
    salary = models.CharField("Зарплата", max_length=100, blank=True)
    published_at = models.DateField("Дата публикации", default=timezone.localdate)
    organization = models.CharField("Организация", max_length=200, blank=True)
    city = models.CharField("Город", max_length=120, blank=True)
    specialty = models.CharField("Специальность", max_length=160, blank=True)
    employment_type = models.CharField(
        "Тип занятости",
        max_length=20,
        choices=EmploymentType.choices,
        blank=True,
    )
    address = models.CharField("Адрес", max_length=300, blank=True)
    schedule = models.CharField("График работы", max_length=100, blank=True)
    experience = models.CharField("Опыт работы", max_length=100, blank=True)
    education = models.CharField("Образование", max_length=100, blank=True)
    external_url = models.URLField("Внешняя ссылка", max_length=500, blank=True)
    is_active = models.BooleanField("Показывать на сайте", default=True)

    panels = [
        FieldPanel("title"),
        FieldPanel("salary"),
        FieldPanel("published_at"),
        FieldPanel("organization"),
        MultiFieldPanel(
            [
                FieldPanel("city"),
                FieldPanel("specialty"),
                FieldPanel("employment_type"),
            ],
            heading="Фильтры",
        ),
        FieldPanel("address"),
        FieldPanel("schedule"),
        FieldPanel("experience"),
        FieldPanel("education"),
        FieldPanel("external_url"),
        FieldPanel("is_active"),
    ]

    class Meta:
        verbose_name = "Вакансия"
        verbose_name_plural = "Вакансии"
        ordering = ["-published_at", "-id"]

    def __str__(self):
        return self.title


class VacancyIndexPage(Page):
    """Страница «Вакансии»: описание, панели-ссылки, список вакансий и контакты."""

    note = models.CharField(
        "Текст плашки под заголовком",
        max_length=300,
        blank=True,
    )
    panels = StreamField(
        [("panel", blocks.VacancyPanelBlock())],
        blank=True,
        verbose_name="Панели",
    )
    list_heading = models.CharField(
        "Заголовок списка вакансий",
        max_length=120,
        default="Вакансии в РКЦЗ СО",
        blank=True,
    )
    contacts_heading = models.CharField(
        "Заголовок «Контакты»",
        max_length=120,
        default="Контакты",
        blank=True,
    )
    contacts = StreamField(
        [("contact", blocks.VacancyContactBlock())],
        blank=True,
        verbose_name="Контакты",
    )

    content_panels = Page.content_panels + [
        FieldPanel("note"),
        FieldPanel("panels"),
        MultiFieldPanel(
            [
                FieldPanel("list_heading"),
                FieldPanel("contacts_heading"),
                FieldPanel("contacts"),
            ],
            heading="Список вакансий и контакты",
        ),
    ]

    template = "web/vacancy_index_page.html"

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["vacancies"] = Vacancy.objects.filter(is_active=True)

        # ссылка под панелями (дубль «Формы резюме» для телефона) берётся из панели
        resume_link = None
        for block in self.panels:
            value = block.value
            if value.get("link_text"):
                resume_link = {
                    "text": value.get("link_text"),
                    "url": value.get("link_url") or "#",
                }
                break
        context["resume_link"] = resume_link
        return context

    class Meta:
        verbose_name = "Страница вакансий"
        verbose_name_plural = "Страницы вакансий"


class MentoringPage(Page):
    """Страница «Наставничество»: всё содержимое собирается из блоков."""

    hero_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Изображение под заголовком",
    )
    hero_mobile_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Изображение для телефона (необязательно)",
        help_text="Если не задано, на мобильных используется основное изображение.",
    )
    hero_alt = models.CharField("Подпись изображения (alt)", max_length=200, blank=True)
    links = StreamField(
        [("link", blocks.ButtonLinkBlock())],
        blank=True,
        verbose_name="Кнопки-ссылки",
    )
    body = StreamField(
        [
            ("hotline", blocks.HotlineBlock()),
            ("list_section", blocks.ListSectionBlock()),
            ("text_section", blocks.TextSectionBlock()),
            ("cards_section", blocks.CardsSectionBlock()),
        ],
        blank=True,
        verbose_name="Содержимое",
    )

    content_panels = Page.content_panels + [
        MultiFieldPanel(
            [
                FieldPanel("hero_image"),
                FieldPanel("hero_mobile_image"),
                FieldPanel("hero_alt"),
            ],
            heading="Изображение под заголовком",
        ),
        FieldPanel("links"),
        FieldPanel("body"),
    ]

    template = "web/mentoring_page.html"

    class Meta:
        verbose_name = "Страница «Наставничество»"
        verbose_name_plural = "Страницы «Наставничество»"


class ProfessionalPage(Page):
    """Страница «Профессиональное развитие»: сетка разделов и кнопка заявки."""

    cards = StreamField(
        [("card", blocks.ProfessionalCardBlock())],
        blank=True,
        verbose_name="Разделы",
    )
    cta_text = models.CharField(
        "Текст кнопки заявки",
        max_length=80,
        default="Подать заявку",
        blank=True,
    )
    cta_page = models.ForeignKey(
        "wagtailcore.Page",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Страница заявки",
    )
    cta_url = models.CharField("Внешняя ссылка заявки", max_length=300, blank=True)
    hero_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Фотография под заголовком",
    )
    hero_mobile_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Фотография для телефона (необязательно)",
        help_text="Если не задано, на мобильных используется основная.",
    )
    hero_alt = models.CharField("Подпись изображения (alt)", max_length=200, blank=True)
    note = models.TextField(
        "Текст плашки под фото",
        blank=True,
        help_text="Перенос строки сохраняется.",
    )

    content_panels = Page.content_panels + [
        MultiFieldPanel(
            [
                FieldPanel("hero_image"),
                FieldPanel("hero_mobile_image"),
                FieldPanel("hero_alt"),
            ],
            heading="Фотография под заголовком",
        ),
        FieldPanel("note"),
        FieldPanel("cards"),
        MultiFieldPanel(
            [
                FieldPanel("cta_text"),
                FieldPanel("cta_page"),
                FieldPanel("cta_url"),
            ],
            heading="Кнопка «Подать заявку»",
        ),
    ]

    template = "web/professional_page.html"

    class Meta:
        verbose_name = "Страница «Профессиональное развитие»"
        verbose_name_plural = "Страницы «Профессиональное развитие»"


@register_snippet
class Webinar(models.Model):
    """Запись вебинара: карточка в «Новых записях» и в архиве."""

    title = models.CharField("Название", max_length=250)
    speaker = models.CharField("Спикер", max_length=200, blank=True)
    date = models.DateField("Дата", default=timezone.localdate)
    duration = models.CharField(
        "Длительность",
        max_length=20,
        blank=True,
        help_text="Например: 58:20 или 1:12:05",
    )
    topic = models.CharField("Тема", max_length=120, blank=True)
    audience = models.CharField("Для кого", max_length=120, blank=True)
    thumbnail = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Превью",
    )
    video_file = models.FileField(
        "Видеофайл",
        upload_to="webinars/videos/",
        blank=True,
        help_text="Загрузите mp4, если видео хранится на сайте.",
    )
    video_url = models.URLField(
        "Ссылка на видео",
        max_length=500,
        blank=True,
        help_text="Если видео размещено на внешнем сервисе.",
    )
    is_new = models.BooleanField("Показать в «Новых записях»", default=False)

    panels = [
        FieldPanel("title"),
        FieldPanel("speaker"),
        FieldPanel("date"),
        FieldPanel("duration"),
        MultiFieldPanel(
            [
                FieldPanel("topic"),
                FieldPanel("audience"),
            ],
            heading="Фильтры",
        ),
        FieldPanel("thumbnail"),
        MultiFieldPanel(
            [
                FieldPanel("video_file"),
                FieldPanel("video_url"),
            ],
            heading="Видео",
        ),
        FieldPanel("is_new"),
    ]

    class Meta:
        verbose_name = "Вебинар"
        verbose_name_plural = "Вебинары"
        ordering = ["-date", "-id"]

    def __str__(self):
        return self.title

    @property
    def duration_seconds(self) -> int:
        """Переводит '1:12:05' или '58:20' в секунды для сортировки."""
        parts = [part for part in str(self.duration or "").replace(".", ":").split(":") if part.strip()]
        try:
            numbers = [int(part) for part in parts]
        except ValueError:
            return 0
        seconds = 0
        for number in numbers:
            seconds = seconds * 60 + number
        return seconds

    def video_src(self) -> str:
        if self.video_file:
            return self.video_file.url
        return self.video_url


class WebinarsPage(Page):
    """Страница «Вебинары»: новые записи и архив с фильтрами."""

    note = RichTextField(
        "Текст плашки",
        blank=True,
        features=["bold", "italic", "link"],
    )

    new_heading = models.CharField(
        "Заголовок «Новые записи»",
        max_length=120,
        default="Новые записи",
        blank=True,
    )
    archive_heading = models.CharField(
        "Заголовок архива",
        max_length=120,
        default="Архив вебинаров",
        blank=True,
    )
    search_heading = models.CharField(
        "Подзаголовок поиска",
        max_length=120,
        default="Поиск",
        blank=True,
    )
    new_count = models.PositiveSmallIntegerField("Записей в «Новых»", default=3)

    content_panels = Page.content_panels + [
        MultiFieldPanel(
            [
                FieldPanel("note"),
            ],
            heading="Инфо-блок под заголовком",
        ),
        MultiFieldPanel(
            [
                FieldPanel("new_heading"),
                FieldPanel("new_count"),
                FieldPanel("archive_heading"),
                FieldPanel("search_heading"),
            ],
            heading="Заголовки разделов",
        ),
    ]

    template = "web/webinars_page.html"

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        webinars = list(Webinar.objects.all())
        fresh = [w for w in webinars if w.is_new]
        if not fresh:
            fresh = webinars[: self.new_count or 3]
        context["new_webinars"] = fresh[: self.new_count or 3]
        context["webinars"] = webinars
        context["topics"] = sorted({w.topic for w in webinars if w.topic})
        context["audiences"] = sorted({w.audience for w in webinars if w.audience})
        context["years"] = sorted({w.date.year for w in webinars}, reverse=True)

        trail = [ancestor for ancestor in self.get_ancestors() if ancestor.depth > 1]
        professional = Page.objects.filter(slug="professional").first()
        if professional is not None and professional not in trail:
            trail.append(professional)
        context["breadcrumbs"] = trail
        return context

    class Meta:
        verbose_name = "Страница «Вебинары»"
        verbose_name_plural = "Страницы «Вебинары»"

MONTHS_GENITIVE = [
    "января", "февраля", "марта", "апреля", "мая", "июня",
    "июля", "августа", "сентября", "октября", "ноября", "декабря",
]
MONTHS_NOMINATIVE = [
    "Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
    "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь",
]


@register_snippet
class CalendarEvent(models.Model):
    """Мероприятие в календаре: конференция, семинар, вебинар и т. д."""

    class EventType(models.TextChoices):
        CONFERENCE = "conference", "Конференция"
        SEMINAR = "seminar", "Семинар"
        WEBINAR = "webinar", "Вебинар"
        ROUNDTABLE = "roundtable", "Круглый стол"
        GAME = "game", "Игра"

    class Format(models.TextChoices):
        OFFLINE = "offline", "Очно"
        ONLINE = "online", "Онлайн"
        MIXED = "mixed", "Очно + онлайн"

    class Audience(models.TextChoices):
        DOCTORS = "doctors", "Врачи"
        NURSES = "nurses", "Медицинские сёстры"
        RESIDENTS = "residents", "Ординаторы"
        STUDENTS = "students", "Студенты"

    title = models.CharField("Название", max_length=250)
    date_start = models.DateTimeField("Начало")
    date_end = models.DateTimeField("Окончание", null=True, blank=True)
    place = models.CharField("Место", max_length=200, blank=True)
    format = models.CharField(
        "Формат",
        max_length=20,
        choices=Format.choices,
        default=Format.MIXED,
    )
    event_type = models.CharField(
        "Тип",
        max_length=20,
        choices=EventType.choices,
        default=EventType.CONFERENCE,
    )
    audience = models.CharField(
        "Для кого",
        max_length=20,
        choices=Audience.choices,
        default=Audience.DOCTORS,
    )
    image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Изображение",
        help_text="Показывается в блоке «Ближайшее мероприятие».",
    )
    registration_url = models.URLField("Ссылка на регистрацию", max_length=500, blank=True)
    details_url = models.URLField("Ссылка «Подробнее»", max_length=500, blank=True)
    materials_url = models.URLField("Ссылка на материалы", max_length=500, blank=True)
    recording_url = models.URLField("Ссылка на запись", max_length=500, blank=True)

    panels = [
        FieldPanel("title"),
        MultiFieldPanel(
            [
                FieldPanel("date_start"),
                FieldPanel("date_end"),
            ],
            heading="Дата и время",
        ),
        MultiFieldPanel(
            [
                FieldPanel("event_type"),
                FieldPanel("format"),
                FieldPanel("audience"),
                FieldPanel("place"),
            ],
            heading="Параметры",
        ),
        FieldPanel("image"),
        MultiFieldPanel(
            [
                FieldPanel("registration_url"),
                FieldPanel("details_url"),
                FieldPanel("materials_url"),
                FieldPanel("recording_url"),
            ],
            heading="Ссылки",
        ),
    ]

    class Meta:
        verbose_name = "Мероприятие"
        verbose_name_plural = "Мероприятия"
        ordering = ["date_start", "id"]

    def __str__(self):
        return f"{self.title} ({self.date_start:%d.%m.%Y})"

    @property
    def is_past(self) -> bool:
        return self.date_start < timezone.now()

    @property
    def month_label(self) -> str:
        start = timezone.localtime(self.date_start)
        return f"{MONTHS_NOMINATIVE[start.month - 1]} {start.year}"

    @property
    def year_label(self) -> str:
        return str(timezone.localtime(self.date_start).year)

    @property
    def date_label(self) -> str:
        start = timezone.localtime(self.date_start)
        text = f"{start.day} {MONTHS_GENITIVE[start.month - 1]} {start.year}, {start:%H:%M}"
        if not self.date_end:
            return text
        end = timezone.localtime(self.date_end)
        if end.date() == start.date():
            return f"{text}–{end:%H:%M}"
        return f"{text} — {end.day} {MONTHS_GENITIVE[end.month - 1]} {end.year}, {end:%H:%M}"


class CalendarPage(Page):
    """Страница «Календарь мероприятий»."""

    note = models.CharField(
        "Подзаголовок под названием",
        max_length=200,
        default="Конференции, семинары, вебинары и курсы",
        blank=True,
    )
    nearest_heading = models.CharField(
        "Заголовок «Ближайшее мероприятие»",
        max_length=120,
        default="Ближайшее мероприятие",
        blank=True,
    )
    search_heading = models.CharField(
        "Подзаголовок поиска",
        max_length=120,
        default="Поиск",
        blank=True,
    )
    list_heading = models.CharField(
        "Заголовок «Список мероприятий»",
        max_length=120,
        default="Список мероприятий",
        blank=True,
    )
    more_text = models.CharField(
        "Текст кнопки «Показать ещё»",
        max_length=80,
        default="Показать ещё",
        blank=True,
    )
    past_heading = models.CharField(
        "Заголовок «Прошедшие мероприятия»",
        max_length=120,
        default="Прошедшие мероприятия",
        blank=True,
    )
    registration_label = models.CharField(
        "Кнопка «Зарегистрироваться»",
        max_length=80,
        default="Зарегистрироваться",
        blank=True,
    )
    details_label = models.CharField(
        "Кнопка «Подробнее»",
        max_length=80,
        default="Подробнее",
        blank=True,
    )
    materials_label = models.CharField(
        "Кнопка «Материалы»",
        max_length=80,
        default="Материалы",
        blank=True,
    )
    recording_label = models.CharField(
        "Кнопка «Запись»",
        max_length=80,
        default="Запись",
        blank=True,
    )
    how_heading = models.CharField(
        "Заголовок «Как попасть»",
        max_length=160,
        default="Как попасть на мероприятие?",
        blank=True,
    )
    steps = StreamField(
        [("step", wagtail_blocks.CharBlock(label="Шаг"))],
        blank=True,
        verbose_name="Шаги",
    )
    how_button_text = models.CharField(
        "Кнопка под шагами",
        max_length=80,
        default="Частые вопросы",
        blank=True,
    )
    how_button_url = models.CharField("Ссылка кнопки под шагами", max_length=300, blank=True)
    contacts_heading = models.CharField(
        "Заголовок «Контакты»",
        max_length=120,
        default="Контакты",
        blank=True,
    )
    contacts_label = models.CharField(
        "Подпись контактов",
        max_length=200,
        default="Отдел образовательной деятельности",
        blank=True,
    )
    contacts_value = models.TextField(
        "Контакты",
        blank=True,
        help_text="Перенос строки сохраняется.",
    )
    contacts_button_text = models.CharField(
        "Кнопка «Написать организаторам»",
        max_length=80,
        default="Написать организаторам",
        blank=True,
    )
    contacts_button_url = models.CharField("Ссылка кнопки контактов", max_length=300, blank=True)

    content_panels = Page.content_panels + [
        FieldPanel("note"),
        MultiFieldPanel(
            [
                FieldPanel("nearest_heading"),
                FieldPanel("search_heading"),
                FieldPanel("list_heading"),
                FieldPanel("more_text"),
                FieldPanel("past_heading"),
            ],
            heading="Заголовки разделов",
        ),
        MultiFieldPanel(
            [
                FieldPanel("registration_label"),
                FieldPanel("details_label"),
                FieldPanel("materials_label"),
                FieldPanel("recording_label"),
            ],
            heading="Тексты кнопок",
        ),
        MultiFieldPanel(
            [
                FieldPanel("how_heading"),
                FieldPanel("steps"),
                FieldPanel("how_button_text"),
                FieldPanel("how_button_url"),
            ],
            heading="Блок «Как попасть»",
        ),
        MultiFieldPanel(
            [
                FieldPanel("contacts_heading"),
                FieldPanel("contacts_label"),
                FieldPanel("contacts_value"),
                FieldPanel("contacts_button_text"),
                FieldPanel("contacts_button_url"),
            ],
            heading="Блок «Контакты»",
        ),
    ]

    template = "web/calendar_page.html"

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        events = list(CalendarEvent.objects.all())
        upcoming = [event for event in events if not event.is_past]
        past = [event for event in events if event.is_past]

        upcoming_groups = []
        for event in upcoming:
            if not upcoming_groups or upcoming_groups[-1]["label"] != event.month_label:
                upcoming_groups.append({"label": event.month_label, "events": []})
            upcoming_groups[-1]["events"].append(event)

        past_groups = []
        for event in sorted(past, key=lambda item: item.date_start, reverse=True):
            if not past_groups or past_groups[-1]["label"] != event.year_label:
                past_groups.append({"label": event.year_label, "events": []})
            past_groups[-1]["events"].append(event)

        context["nearest"] = upcoming[0] if upcoming else None
        context["upcoming_groups"] = upcoming_groups
        context["past_groups"] = past_groups
        context["event_types"] = CalendarEvent.EventType.choices
        context["event_formats"] = CalendarEvent.Format.choices
        context["event_audiences"] = CalendarEvent.Audience.choices

        trail = [ancestor for ancestor in self.get_ancestors() if ancestor.depth > 1]
        professional = Page.objects.filter(slug="professional").first()
        if professional is not None and professional not in trail:
            trail.append(professional)
        context["breadcrumbs"] = trail
        return context

    class Meta:
        verbose_name = "Страница «Календарь мероприятий»"
        verbose_name_plural = "Страницы «Календарь мероприятий»"

class ReservePage(Page):
    """Страница «Кадровый резерв»: описание, фото и карточки-разделы."""

    note = models.TextField(
        "Текст описания",
        blank=True,
        help_text="Перенос строки сохраняется.",
    )
    photo = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Фотография",
    )
    photo_mobile = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Фотография для телефона",
        help_text="Если не задана, на телефоне показывается основная.",
    )
    cards = StreamField(
        [("card", blocks.ReserveCardBlock())],
        blank=True,
        verbose_name="Карточки",
    )

    content_panels = Page.content_panels + [
        FieldPanel("note"),
        MultiFieldPanel(
            [
                FieldPanel("photo"),
                FieldPanel("photo_mobile"),
            ],
            heading="Фотография",
        ),
        FieldPanel("cards"),
    ]

    template = "web/reserve_page.html"

    class Meta:
        verbose_name = "Страница «Кадровый резерв»"
        verbose_name_plural = "Страницы «Кадровый резерв»"

class FaqPage(Page):
    """Страница «Часто задаваемые вопросы»."""

    note = models.CharField(
        "Подзаголовок под названием",
        max_length=250,
        blank=True,
    )
    search_label = models.CharField("Подпись поиска", max_length=60, default="Поиск", blank=True)
    search_placeholder = models.CharField(
        "Подсказка в поле поиска",
        max_length=120,
        default="Введите слово, например «отчёт»",
        blank=True,
    )
    topics_heading = models.CharField(
        "Заголовок «Выберите тему»",
        max_length=120,
        default="Выберите тему",
        blank=True,
    )
    topic_all_label = models.CharField(
        "Название вкладки «Все»",
        max_length=40,
        default="Все",
        blank=True,
    )
    topics = StreamField(
        [("topic", blocks.FaqTopicBlock())],
        blank=True,
        verbose_name="Темы и вопросы",
    )
    contacts_heading = models.CharField(
        "Заголовок «Контакты»",
        max_length=120,
        default="Контакты",
        blank=True,
    )
    contacts = StreamField(
        [("contact", blocks.FaqContactBlock())],
        blank=True,
        verbose_name="Контакты",
    )

    content_panels = Page.content_panels + [
        FieldPanel("note"),
        MultiFieldPanel(
            [
                FieldPanel("search_label"),
                FieldPanel("search_placeholder"),
                FieldPanel("topics_heading"),
                FieldPanel("topic_all_label"),
            ],
            heading="Поиск и заголовки",
        ),
        FieldPanel("topics"),
        MultiFieldPanel(
            [
                FieldPanel("contacts_heading"),
                FieldPanel("contacts"),
            ],
            heading="Блок «Контакты»",
        ),
    ]

    template = "web/faq_page.html"

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        trail = [ancestor for ancestor in self.get_ancestors() if ancestor.depth > 1]
        professional = Page.objects.filter(slug="professional").first()
        if professional is not None and professional not in trail:
            trail.append(professional)
        context["breadcrumbs"] = trail
        return context

    class Meta:
        verbose_name = "Страница «Частые вопросы»"
        verbose_name_plural = "Страницы «Частые вопросы»"

class AttestationPage(Page):
    """Страница «Аттестация специалистов»."""

    note = models.TextField(
        "Текст плашки под названием",
        blank=True,
    )
    hero_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Фотография под заголовком",
    )
    hero_mobile_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Фотография для телефона (необязательно)",
        help_text="Если не задано, на мобильных используется основная.",
    )
    hero_alt = models.CharField("Подпись изображения (alt)", max_length=200, blank=True)
    top_buttons = StreamField(
        [("button", blocks.AttestationButtonBlock())],
        blank=True,
        verbose_name="Кнопки под плашкой",
    )
    info = StreamField(
        [("row", blocks.AttestationInfoBlock())],
        blank=True,
        verbose_name="Инфо-строки (кто, где, результат)",
    )
    steps_heading = models.CharField(
        "Заголовок «Как пройти аттестацию»",
        max_length=150,
        default="Как пройти аттестацию",
        blank=True,
    )
    steps = StreamField(
        [("step", blocks.AttestationStepBlock())],
        blank=True,
        verbose_name="Шаги",
    )
    categories_heading = models.CharField(
        "Заголовок «Категории и стаж»",
        max_length=150,
        default="Категории и стаж",
        blank=True,
    )
    categories = StreamField(
        [("cat", blocks.AttestationInfoBlock())],
        blank=True,
        verbose_name="Категории",
    )
    category_notes = StreamField(
        [("note", wagtail_blocks.CharBlock(label="Примечание"))],
        blank=True,
        verbose_name="Примечания к категориям",
    )
    category_buttons = StreamField(
        [("button", blocks.AttestationButtonBlock())],
        blank=True,
        verbose_name="Кнопки под категориями",
    )
    facts_heading = models.CharField(
        "Заголовок «Важная информация»",
        max_length=150,
        default="Важная информация",
        blank=True,
    )
    facts = StreamField(
        [("fact", blocks.AttestationInfoBlock())],
        blank=True,
        verbose_name="Важная информация",
    )
    admission_heading = models.CharField(
        "Заголовок «Приём документов»",
        max_length=150,
        default="Приём документов",
        blank=True,
    )
    admission_cards = StreamField(
        [("card", blocks.AttestationCardBlock())],
        blank=True,
        verbose_name="Где принимают документы",
    )
    admission_buttons = StreamField(
        [("button", blocks.AttestationButtonBlock())],
        blank=True,
        verbose_name="Кнопки под приёмом документов",
    )
    contacts_heading = models.CharField(
        "Заголовок «Контакты»",
        max_length=150,
        default="Контакты",
        blank=True,
    )
    contacts = StreamField(
        [("contact", blocks.FaqContactBlock())],
        blank=True,
        verbose_name="Контакты",
    )
    wish_text = models.CharField(
        "Пожелание внизу",
        max_length=200,
        default="Желаем успешного прохождения аттестации!",
        blank=True,
    )

    content_panels = Page.content_panels + [
        FieldPanel("note"),
        MultiFieldPanel(
            [
                FieldPanel("hero_image"),
                FieldPanel("hero_mobile_image"),
                FieldPanel("hero_alt"),
            ],
            heading="Фотография под заголовком",
        ),
        FieldPanel("top_buttons"),
        FieldPanel("info"),
        MultiFieldPanel(
            [
                FieldPanel("steps_heading"),
                FieldPanel("steps"),
            ],
            heading="Блок «Как пройти аттестацию»",
        ),
        MultiFieldPanel(
            [
                FieldPanel("categories_heading"),
                FieldPanel("categories"),
                FieldPanel("category_notes"),
                FieldPanel("category_buttons"),
            ],
            heading="Блок «Категории и стаж»",
        ),
        MultiFieldPanel(
            [
                FieldPanel("facts_heading"),
                FieldPanel("facts"),
            ],
            heading="Блок «Важная информация»",
        ),
        MultiFieldPanel(
            [
                FieldPanel("admission_heading"),
                FieldPanel("admission_cards"),
                FieldPanel("admission_buttons"),
            ],
            heading="Блок «Приём документов»",
        ),
        MultiFieldPanel(
            [
                FieldPanel("contacts_heading"),
                FieldPanel("contacts"),
                FieldPanel("wish_text"),
            ],
            heading="Блок «Контакты»",
        ),
    ]

    template = "web/attestation_page.html"

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        trail = [ancestor for ancestor in self.get_ancestors() if ancestor.depth > 1]
        professional = Page.objects.filter(slug="professional").first()
        if professional is not None and professional not in trail:
            trail.append(professional)
        context["breadcrumbs"] = trail
        return context

    class Meta:
        verbose_name = "Страница «Аттестация специалистов»"
        verbose_name_plural = "Страницы «Аттестация специалистов»"


class SchoolPage(Page):
    """Страница «Школьникам и абитуриентам»."""

    note = models.TextField(
        "Текст описания",
        blank=True,
        help_text="Перенос строки сохраняется.",
    )
    photo = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Фотография",
    )
    photo_mobile = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Фотография для телефона",
        help_text="Если не задана, на телефоне показывается основная.",
    )
    cards = StreamField(
        [("card", blocks.ReserveCardBlock())],
        blank=True,
        verbose_name="Карточки",
    )

    content_panels = Page.content_panels + [
        FieldPanel("note"),
        MultiFieldPanel(
            [
                FieldPanel("photo"),
                FieldPanel("photo_mobile"),
            ],
            heading="Фотография",
        ),
        FieldPanel("cards"),
    ]

    template = "web/school_page.html"

    class Meta:
        verbose_name = "Страница «Школьникам и абитуриентам»"
        verbose_name_plural = "Страницы «Школьникам и абитуриентам»"

class StudentsPage(Page):
    """Страница «Студентам и выпускникам»."""

    note = models.TextField(
        "Текст плашки",
        blank=True,
        help_text="Перенос строки сохраняется.",
    )
    photo = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Фотография",
    )
    photo_mobile = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Фотография для планшета и телефона",
        help_text="Если не задана, показывается основная.",
    )
    calendar_text = models.CharField(
        "Текст кнопки «Календарь мероприятий»",
        max_length=80,
        default="Календарь мероприятий",
        blank=True,
    )
    calendar_url = models.CharField("Ссылка кнопки «Календарь мероприятий»", max_length=300, blank=True)
    cards = StreamField(
        [("card", blocks.StudentCardBlock())],
        blank=True,
        verbose_name="Карточки",
    )
    actions = StreamField(
        [("button", blocks.AttestationButtonBlock())],
        blank=True,
        verbose_name="Нижние кнопки",
    )

    content_panels = Page.content_panels + [
        FieldPanel("note"),
        MultiFieldPanel(
            [
                FieldPanel("photo"),
                FieldPanel("photo_mobile"),
            ],
            heading="Фотография",
        ),
        MultiFieldPanel(
            [
                FieldPanel("calendar_text"),
                FieldPanel("calendar_url"),
            ],
            heading="Кнопка «Календарь мероприятий»",
        ),
        FieldPanel("cards"),
        FieldPanel("actions"),
    ]

    template = "web/students_page.html"

    class Meta:
        verbose_name = "Страница «Студентам и выпускникам»"
        verbose_name_plural = "Страницы «Студентам и выпускникам»"
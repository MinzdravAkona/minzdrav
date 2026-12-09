from django.core.paginator import Paginator
from django.db import models
from django.db.models import Q
from django.utils import timezone
from urllib.parse import urlencode

from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.contrib.settings.models import BaseSiteSetting, register_setting
from wagtail.fields import StreamField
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
                FieldPanel("vacancies_page"),
                FieldPanel("vacancies_button_text"),
            ],
            heading="Раздел «Вакансии»",
        ),
    ]

    template = "web/home_page.html"

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["vacancies"] = Vacancy.objects.filter(is_active=True)[:3]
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
    """Страница со списком вакансий: фильтры по городу, специальности,
    типу занятости и ключевым словам."""

    intro = models.CharField("Краткое описание", max_length=300, blank=True)
    per_page = models.PositiveSmallIntegerField("Вакансий на страницу", default=10)

    content_panels = Page.content_panels + [
        FieldPanel("intro"),
        FieldPanel("per_page"),
    ]

    template = "web/vacancy_index_page.html"

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)

        city = (request.GET.get("city") or "").strip()
        specialty = (request.GET.get("specialty") or "").strip()
        employment = (request.GET.get("employment") or "").strip()
        query = (request.GET.get("q") or "").strip()

        vacancies = Vacancy.objects.filter(is_active=True)
        if city:
            vacancies = vacancies.filter(city=city)
        if specialty:
            vacancies = vacancies.filter(specialty=specialty)
        if employment:
            vacancies = vacancies.filter(employment_type=employment)
        if query:
            vacancies = vacancies.filter(
                Q(title__icontains=query)
                | Q(organization__icontains=query)
                | Q(specialty__icontains=query)
                | Q(address__icontains=query)
                | Q(city__icontains=query)
            )

        paginator = Paginator(vacancies, self.per_page or 10)
        page_obj = paginator.get_page(request.GET.get("page"))

        all_active = Vacancy.objects.filter(is_active=True)
        filters = {key: value for key, value in request.GET.items() if key != "page" and value}

        context.update(
            {
                "page_obj": page_obj,
                "vacancies": page_obj,
                "total": paginator.count,
                "cities": all_active.exclude(city="").values_list("city", flat=True).distinct().order_by("city"),
                "specialties": all_active.exclude(specialty="")
                .values_list("specialty", flat=True)
                .distinct()
                .order_by("specialty"),
                "employment_choices": Vacancy.EmploymentType.choices,
                "selected": {
                    "city": city,
                    "specialty": specialty,
                    "employment": employment,
                    "q": query,
                },
                "querystring": urlencode(filters),
                "has_filters": any([city, specialty, employment, query]),
            }
        )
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

    content_panels = Page.content_panels + [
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

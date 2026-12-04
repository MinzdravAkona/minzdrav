from django.db import models

from wagtail.admin.panels import FieldPanel
from wagtail.fields import StreamField
from wagtail.models import Page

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

"""Библиотека блоков StreamField.

Каждый блок — отдельный StructBlock (или наследник базового блока) с собственным
шаблоном. Именно этого требует ТЗ: перечень блоков согласуется с заказчиком,
а редактор может менять их порядок.
"""
from wagtail import blocks
from wagtail.images.blocks import ImageChooserBlock


class HeadingBlock(blocks.StructBlock):
    text = blocks.CharBlock(label="Текст заголовка")
    level = blocks.ChoiceBlock(
        choices=[("h2", "H2 — раздел"), ("h3", "H3 — подраздел")],
        default="h2",
        label="Уровень",
    )

    class Meta:
        template = "web/blocks/heading.html"
        label = "Заголовок"
        icon = "title"


class RichTextBlock(blocks.RichTextBlock):
    class Meta:
        template = "web/blocks/rich_text.html"
        label = "Текст"
        icon = "doc-full"


class ImageBlock(blocks.StructBlock):
    image = ImageChooserBlock(label="Изображение")
    caption = blocks.CharBlock(required=False, label="Подпись")

    class Meta:
        template = "web/blocks/image.html"
        label = "Изображение"
        icon = "image"


class QuoteBlock(blocks.StructBlock):
    text = blocks.TextBlock(label="Текст цитаты")
    author = blocks.CharBlock(required=False, label="Автор")

    class Meta:
        template = "web/blocks/quote.html"
        label = "Цитата"
        icon = "openquote"


class CTABlock(blocks.StructBlock):
    text = blocks.CharBlock(label="Текст кнопки")
    page = blocks.PageChooserBlock(required=False, label="Внутренняя страница")
    url = blocks.URLBlock(required=False, label="Внешняя ссылка")

    class Meta:
        template = "web/blocks/cta.html"
        label = "Кнопка-ссылка"
        icon = "link"


class AccordionBlock(blocks.StructBlock):
    items = blocks.ListBlock(
        blocks.StructBlock(
            [
                ("title", blocks.CharBlock(label="Заголовок")),
                ("content", blocks.TextBlock(label="Содержание")),
            ],
            label="Пункт",
        ),
        label="Пункты",
    )

    class Meta:
        template = "web/blocks/accordion.html"
        label = "Аккордеон"
        icon = "list-ul"

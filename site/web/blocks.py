"""Библиотека блоков StreamField.

Каждый блок — отдельный StructBlock с собственным шаблоном, как требует ТЗ:
редактор комбинирует блоки и меняет их порядок в админке.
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
    url = blocks.CharBlock(required=False, label="Внешняя ссылка")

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


class SectionBlock(blocks.StructBlock):
    """Содержательный блок главной страницы: вид определяет оформление."""

    variant = blocks.ChoiceBlock(
        choices=[
            ("about", "Об организации"),
            ("support", "Поддержка"),
            ("trust", "Доверие"),
            ("development", "Развитие"),
            ("traditions", "Традиции"),
        ],
        default="about",
        label="Тип блока",
    )
    heading = blocks.CharBlock(label="Заголовок")
    side_label = blocks.CharBlock(required=False, label="Подпись справа (только «Об организации»)")
    lead = blocks.TextBlock(required=False, label="Вводный текст (жирный, только «Об организации»)")
    note = blocks.TextBlock(required=False, label="Короткое описание (только «Об организации»)")
    text = blocks.RichTextBlock(label="Текст", features=["bold", "italic", "link", "ol", "ul"])
    image = ImageChooserBlock(required=False, label="Изображение")
    image_alt = blocks.CharBlock(required=False, label="Подпись к изображению (alt)")
    button_text = blocks.CharBlock(required=False, label="Текст кнопки (только «Традиции»)")
    button_url = blocks.CharBlock(required=False, label="Ссылка кнопки (только «Традиции»)")

    class Meta:
        template = "web/blocks/section.html"
        label = "Блок страницы"
        icon = "doc-full"
        form_classname = "struct-block section-block"


class BannerBlock(blocks.StructBlock):
    image = ImageChooserBlock(label="Изображение")
    link = blocks.CharBlock(required=False, label="Ссылка")
    alt = blocks.CharBlock(required=False, label="Подпись изображения")

    class Meta:
        icon = "image"
        label = "Баннер"


class SocialBlock(blocks.StructBlock):
    network = blocks.ChoiceBlock(
        choices=[
            ("vk", "ВКонтакте"),
            ("max", "MAX"),
            ("other", "Другая сеть"),
        ],
        default="vk",
        label="Сеть",
    )
    url = blocks.CharBlock(label="Ссылка")
    label = blocks.CharBlock(required=False, label="Подпись для скринридера")
    icon = ImageChooserBlock(required=False, label="Иконка (для «Другая сеть»)")

    class Meta:
        icon = "site"
        label = "Соцсеть"


class ContactItemBlock(blocks.StructBlock):
    icon = ImageChooserBlock(label="Иконка")
    text = blocks.CharBlock(required=False, label="Текст")
    link = blocks.CharBlock(required=False, label="Ссылка (tel:, mailto: или адрес)")

    class Meta:
        icon = "list-ul"
        label = "Контакт"

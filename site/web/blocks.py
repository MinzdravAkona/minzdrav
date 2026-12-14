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


# --- Блоки страницы «Наставничество» ---


class ButtonLinkBlock(blocks.StructBlock):
    text = blocks.CharBlock(label="Текст кнопки")
    page = blocks.PageChooserBlock(required=False, label="Внутренняя страница")
    url = blocks.CharBlock(required=False, label="Внешняя ссылка")

    class Meta:
        template = "web/blocks/button_link.html"
        icon = "link"
        label = "Кнопка"


class HotlineBlock(blocks.StructBlock):
    heading = blocks.CharBlock(
        label="Заголовок",
        default="Горячая линия",
        help_text="Перенос строки — Enter.",
    )
    text = blocks.RichTextBlock(label="Описание", features=["bold", "italic", "link"])
    phone = blocks.CharBlock(required=False, label="Телефон (как показывать)")
    phone_tel = blocks.CharBlock(
        required=False,
        label="Телефон для ссылки",
        help_text="Только цифры и плюс, например +73432875736",
    )
    email = blocks.CharBlock(required=False, label="Электронная почта")

    class Meta:
        template = "web/blocks/hotline.html"
        icon = "phone"
        label = "Горячая линия"


class ListSectionBlock(blocks.StructBlock):
    heading = blocks.CharBlock(label="Заголовок")
    heading_weight = blocks.ChoiceBlock(
        choices=[("normal", "Обычный"), ("ink", "Акцентный")],
        default="normal",
        label="Вид заголовка",
    )
    top_gap = blocks.BooleanBlock(
        required=False,
        default=False,
        label="Увеличенный отступ сверху",
    )
    items = blocks.ListBlock(
        blocks.StructBlock(
            [
                ("title", blocks.CharBlock(label="Заголовок строки")),
                ("description", blocks.TextBlock(label="Описание")),
            ],
            label="Строка",
        ),
        label="Строки",
    )

    class Meta:
        template = "web/blocks/list_section.html"
        icon = "list-ul"
        label = "Список строк"


class TextSectionBlock(blocks.StructBlock):
    lead = blocks.TextBlock(required=False, label="Лид (полужирный, капсом)")
    text = blocks.RichTextBlock(label="Текст", features=["bold", "italic", "link", "ol", "ul"])
    is_last = blocks.BooleanBlock(
        required=False,
        default=False,
        label="Завершающий блок (доп. отступ снизу)",
    )

    class Meta:
        template = "web/blocks/text_section.html"
        icon = "doc-full"
        label = "Текстовый блок"


class CardsSectionBlock(blocks.StructBlock):
    ICON_CHOICES = [
        ("clock", "Часы"),
        ("list", "Список"),
        ("wallet", "Кошелёк"),
        ("house", "Дом"),
    ]

    heading = blocks.CharBlock(label="Заголовок")
    cards = blocks.ListBlock(
        blocks.StructBlock(
            [
                ("title", blocks.CharBlock(label="Заголовок карточки")),
                ("icon", blocks.ChoiceBlock(choices=ICON_CHOICES, default="clock", label="Иконка")),
                ("image", ImageChooserBlock(required=False, label="Своя картинка (если выбрана)")),
            ],
            label="Карточка",
        ),
        label="Карточки",
    )

    class Meta:
        template = "web/blocks/cards_section.html"
        icon = "grip"
        label = "Карточки с иконками"


class ProfessionalCardBlock(blocks.StructBlock):
    """Карточка-раздел на странице «Профессиональное развитие»."""

    ICONS = [
        ("calendar", "Календарь"),
        ("check", "Галочка"),
        ("video", "Видео"),
        ("cap", "Диплом"),
        ("book", "Книга"),
        ("question", "Вопрос"),
    ]

    title = blocks.CharBlock(label="Название раздела")
    icon = blocks.ChoiceBlock(choices=ICONS, default="calendar", label="Иконка")
    page = blocks.PageChooserBlock(required=False, label="Внутренняя страница")
    url = blocks.CharBlock(required=False, label="Внешняя ссылка")

    class Meta:
        template = "web/blocks/professional_card.html"
        icon = "placeholder"
        label = "Карточка раздела"


class ReserveCardBlock(blocks.StructBlock):
    """Карточка на странице «Кадровый резерв»."""

    title = blocks.CharBlock(label="Заголовок")
    description = blocks.CharBlock(label="Описание", required=False)
    button_text = blocks.CharBlock(label="Текст кнопки", default="Подробнее", required=False)
    page = blocks.PageChooserBlock(required=False, label="Внутренняя страница")
    url = blocks.CharBlock(required=False, label="Внешняя ссылка")

    class Meta:
        template = "web/blocks/reserve_card.html"
        icon = "grip"
        label = "Карточка резерва"
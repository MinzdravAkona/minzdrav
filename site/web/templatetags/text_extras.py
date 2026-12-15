"""Дополнительные фильтры шаблонов."""
from django import template
from django.utils.html import conditional_escape
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter(needs_autoescape=True)
def linebreaksbr_space(value, autoescape=True):
    """Перенос строки в <br>, сохраняя пробел перед ним.

    На узких экранах вёрстка скрывает <br> у заголовка «Горячая линия»,
    и без пробела перед переносом слова слипаются: «Горячаялиния».
    """
    text = conditional_escape(value) if autoescape else str(value)
    return mark_safe(str(text).replace("\n", " <br>"))


@register.filter(needs_autoescape=True)
def linebreaksbr_d(value, autoescape=True):
    """Перенос строки в <br class="br-d"> — перенос только для широких экранов.

    Так сделано в макете: на телефоне такие переносы скрыты,
    и текст переносится по ширине.
    """
    text = conditional_escape(value) if autoescape else str(value)
    return mark_safe(str(text).replace("\n", ' <br class="br-d">'))
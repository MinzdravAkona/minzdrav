"""Тег для статики с версией файла в URL.

Решает кэширование: Nginx отдаёт CSS/JS с большим сроком, а тег добавляет
`?v=<хеш времени и размера файла>`, поэтому после правки браузер получает
новую версию без ручного сброса кэша.
"""
import hashlib

from django import template
from django.contrib.staticfiles import finders
from django.templatetags.static import static

register = template.Library()


@register.simple_tag
def asset(path: str) -> str:
    """Возвращает URL статики с версией: /static/app.css?v=1a2b3c4d."""
    url = static(path)
    absolute = finders.find(path)
    if not absolute:
        return url
    try:
        stat = __import__("os").stat(absolute)
    except OSError:
        return url
    token = hashlib.md5(f"{stat.st_mtime_ns}:{stat.st_size}".encode()).hexdigest()[:8]
    separator = "&" if "?" in url else "?"
    return f"{url}{separator}v={token}"

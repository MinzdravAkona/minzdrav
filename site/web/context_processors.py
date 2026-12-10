from django.conf import settings

from .models import SiteSettings


def site_settings(request):
    """Сквозные настройки сайта: соцсети, контакты, карта."""
    return {
        "site_settings": SiteSettings.for_request(request),
        "yandex_maps_key": settings.YANDEX_MAPS_API_KEY,
    }

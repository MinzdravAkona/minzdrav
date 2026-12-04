from .models import SiteSettings


def site_settings(request):
    """Сквозные настройки сайта: соцсети, контакты, карта."""
    return {"site_settings": SiteSettings.for_request(request)}

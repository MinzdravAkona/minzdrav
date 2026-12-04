"""Идемпотентное создание суперпользователя из переменных окружения."""
import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Создаёт суперпользователя из DJANGO_SUPERUSER_EMAIL / DJANGO_SUPERUSER_PASSWORD"

    def handle(self, *args, **options):
        email = os.environ.get("DJANGO_SUPERUSER_EMAIL", "").strip()
        password = os.environ.get("DJANGO_SUPERUSER_PASSWORD", "")

        if not email or not password:
            self.stdout.write("DJANGO_SUPERUSER_* не заданы — пропуск")
            return

        User = get_user_model()
        if User.objects.filter(username=email).exists():
            self.stdout.write(f"пользователь {email} уже существует")
            return

        User.objects.create_superuser(username=email, email=email, password=password)
        self.stdout.write(self.style.SUCCESS(f"создан суперпользователь {email}"))

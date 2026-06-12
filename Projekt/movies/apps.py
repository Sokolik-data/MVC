from django.apps import AppConfig


class MoviesConfig(AppConfig):
    """Содержит конфигурацию Django-приложения каталога фильмов."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "movies"

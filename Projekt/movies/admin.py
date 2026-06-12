from django.contrib import admin

from .models import Genre, Movie


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    """Настраивает поиск по жанрам в административной панели."""

    search_fields = ["name"]


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    """Настраивает отображение, поиск и фильтрацию фильмов в админке."""

    list_display = ["title", "director", "rating", "release_year", "owner"]
    list_filter = ["rating", "release_year", "genres"]
    search_fields = ["title", "director", "description"]
    filter_horizontal = ["genres"]

from datetime import date

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse


def validate_release_year(value):
    current_year = date.today().year
    if value > current_year:
        raise ValidationError("Rok wydania nie moze byc wiekszy niz aktualny.")


class Genre(models.Model):
    """Представляет уникальный жанр, связанный с фильмами."""

    name = models.CharField(max_length=80, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Movie(models.Model):
    """Хранит данные фильма, его жанры и владельца записи."""

    title = models.CharField(max_length=200)
    director = models.CharField(max_length=160)
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)]
    )
    description = models.TextField()
    release_year = models.PositiveIntegerField(validators=[validate_release_year])
    genres = models.ManyToManyField(Genre, blank=True, related_name="movies")
    created_at = models.DateTimeField(auto_now_add=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="movies",
    )

    class Meta:
        ordering = ["-created_at", "title"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("movie_detail", kwargs={"pk": self.pk})

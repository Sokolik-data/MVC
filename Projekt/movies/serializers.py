from django.contrib.auth.models import User
from rest_framework import serializers

from .models import Genre, Movie


class RegisterSerializer(serializers.ModelSerializer):
    """Проверяет данные API-регистрации и безопасно создает пользователя."""

    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class GenreSerializer(serializers.ModelSerializer):
    """Преобразует объекты Genre между моделью и JSON."""

    class Meta:
        model = Genre
        fields = ["id", "name"]


class MovieSerializer(serializers.ModelSerializer):
    """Преобразует фильмы в JSON и валидирует входные данные API."""

    owner = serializers.ReadOnlyField(source="owner.username")
    genres = serializers.PrimaryKeyRelatedField(
        queryset=Genre.objects.all(),
        many=True,
        required=False,
    )
    genre_names = serializers.SlugRelatedField(
        source="genres",
        slug_field="name",
        many=True,
        read_only=True,
    )

    class Meta:
        model = Movie
        fields = [
            "id",
            "title",
            "director",
            "rating",
            "description",
            "release_year",
            "genres",
            "genre_names",
            "created_at",
            "owner",
        ]
        read_only_fields = ["id", "created_at", "owner"]

    def validate_release_year(self, value):
        from datetime import date

        if value > date.today().year:
            raise serializers.ValidationError("Rok nie moze byc wiekszy niz aktualny.")
        return value

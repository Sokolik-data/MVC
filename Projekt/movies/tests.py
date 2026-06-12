from datetime import date

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from .models import Genre, Movie


class MovieModelTests(TestCase):
    """Проверяет правила и валидацию модели Movie."""

    def test_release_year_cannot_be_in_future(self):
        user = User.objects.create_user(username="jan", password="test-pass-123")
        movie = Movie(
            title="Test",
            director="Director",
            rating=8,
            description="Opis",
            release_year=date.today().year + 1,
            owner=user,
        )

        with self.assertRaises(ValidationError):
            movie.full_clean()


class MovieApiTests(TestCase):
    """Проверяет REST API, JWT и объектные права доступа."""

    def setUp(self):
        self.owner = User.objects.create_user(username="owner", password="test-pass-123")
        self.other = User.objects.create_user(username="other", password="test-pass-123")
        self.movie = Movie.objects.create(
            title="Film",
            director="Rezyser",
            rating=7,
            description="Opis",
            release_year=2020,
            owner=self.owner,
        )
        self.client = APIClient()

    def test_guest_can_list_movies(self):
        response = self.client.get(reverse("api_movies-list"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["title"], "Film")

    def test_only_owner_can_update_movie(self):
        self.client.force_authenticate(user=self.other)
        response = self.client.patch(
            reverse("api_movies-detail", args=[self.movie.id]),
            {"title": "Zmieniony"},
            format="json",
        )

        self.assertEqual(response.status_code, 403)

    def test_authenticated_user_can_create_movie(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.post(
            reverse("api_movies-list"),
            {
                "title": "Nowy",
                "director": "Autor",
                "rating": 9,
                "description": "Opis",
                "release_year": 2021,
                "genres": [],
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Movie.objects.get(title="Nowy").owner, self.owner)

    def test_jwt_token_endpoint_returns_tokens(self):
        response = self.client.post(
            reverse("token_obtain_pair"),
            {"username": "owner", "password": "test-pass-123"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_invalid_filter_values_are_ignored(self):
        response = self.client.get(
            reverse("api_movies-list"),
            {"rating": "bad", "year": "bad", "genre": "bad"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["title"], "Film")

    def test_movie_api_includes_genre_names(self):
        genre = Genre.objects.create(name="Dramat")
        self.movie.genres.add(genre)

        response = self.client.get(reverse("api_movies-detail", args=[self.movie.id]))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["genre_names"], ["Dramat"])

    def test_guest_cannot_create_genre_through_api(self):
        response = self.client.post(reverse("api_genres-list"), {"name": "Akcja"})

        self.assertEqual(response.status_code, 401)

    def test_authenticated_user_can_create_genre_through_api(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.post(reverse("api_genres-list"), {"name": "Akcja"})

        self.assertEqual(response.status_code, 201)
        self.assertTrue(Genre.objects.filter(name="Akcja").exists())


class MovieHtmlTests(TestCase):
    """Проверяет основные пользовательские сценарии HTML-интерфейса."""

    def setUp(self):
        self.owner = User.objects.create_user(username="owner", password="test-pass-123")
        for index in range(13):
            Movie.objects.create(
                title=f"Film {index}",
                director="Rezyser",
                rating=7,
                description="Opis",
                release_year=2020,
                owner=self.owner,
            )

    def test_pagination_keeps_filters(self):
        response = self.client.get(reverse("movie_list"), {"q": "Film", "rating": "7"})

        self.assertContains(response, "q=Film&amp;rating=7&amp;page=2")

    def test_logged_in_user_can_create_genre(self):
        self.client.force_login(self.owner)
        response = self.client.post(reverse("genre_create"), {"name": "Thriller"})

        self.assertRedirects(response, reverse("genre_list"))
        self.assertTrue(Genre.objects.filter(name="Thriller").exists())

    def test_guest_is_redirected_from_genre_list(self):
        response = self.client.get(reverse("genre_list"))

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response["Location"])

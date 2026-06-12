from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    GenreCreateView,
    GenreDeleteView,
    GenreListView,
    GenreUpdateView,
    MovieCreateView,
    MovieDeleteView,
    MovieDetailView,
    GenreViewSet,
    MovieListView,
    MovieUpdateView,
    MovieViewSet,
    SignUpView,
)

router = DefaultRouter()
router.register("movies", MovieViewSet, basename="api_movies")
router.register("genres", GenreViewSet, basename="api_genres")

urlpatterns = [
    path("", MovieListView.as_view(), name="movie_list"),
    path("movies/add/", MovieCreateView.as_view(), name="movie_create"),
    path("movies/<int:pk>/", MovieDetailView.as_view(), name="movie_detail"),
    path("movies/<int:pk>/edit/", MovieUpdateView.as_view(), name="movie_update"),
    path("movies/<int:pk>/delete/", MovieDeleteView.as_view(), name="movie_delete"),
    path("genres/", GenreListView.as_view(), name="genre_list"),
    path("genres/add/", GenreCreateView.as_view(), name="genre_create"),
    path("genres/<int:pk>/edit/", GenreUpdateView.as_view(), name="genre_update"),
    path("genres/<int:pk>/delete/", GenreDeleteView.as_view(), name="genre_delete"),
    path("register/", SignUpView.as_view(), name="register"),
    path("api/", include(router.urls)),
]

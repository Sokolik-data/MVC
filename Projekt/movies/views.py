from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView
from rest_framework import generics, permissions, viewsets

from .forms import GenreForm, MovieForm, RegisterForm
from .models import Genre, Movie
from .permissions import IsOwnerOrReadOnly
from .serializers import GenreSerializer, MovieSerializer, RegisterSerializer


class MovieQueryMixin:
    """Добавляет общую логику поиска и фильтрации фильмов."""

    def get_filters(self):
        return {
            "q": self.request.GET.get("q", "").strip(),
            "rating": self.request.GET.get("rating", "").strip(),
            "year": self.request.GET.get("year", "").strip(),
            "genre": self.request.GET.get("genre", "").strip(),
        }

    def clean_int_filter(self, value, min_value=None, max_value=None):
        if not value:
            return None
        try:
            number = int(value)
        except ValueError:
            return None
        if min_value is not None and number < min_value:
            return None
        if max_value is not None and number > max_value:
            return None
        return number

    def filtered_queryset(self):
        queryset = Movie.objects.select_related("owner").prefetch_related("genres")
        filters = self.get_filters()
        rating = self.clean_int_filter(filters["rating"], 1, 10)
        year = self.clean_int_filter(filters["year"], 1888)
        genre = self.clean_int_filter(filters["genre"], 1)

        if filters["q"]:
            queryset = queryset.filter(
                Q(title__icontains=filters["q"]) | Q(director__icontains=filters["q"])
            )
        if rating is not None:
            queryset = queryset.filter(rating=rating)
        if year is not None:
            queryset = queryset.filter(release_year=year)
        if genre is not None:
            queryset = queryset.filter(genres__id=genre)

        return queryset.distinct()


class MovieListView(MovieQueryMixin, ListView):
    """Выводит публичный список фильмов с фильтрами и пагинацией."""

    model = Movie
    template_name = "movies/movie_list.html"
    context_object_name = "movies"
    paginate_by = 12

    def get_queryset(self):
        return self.filtered_queryset()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        pagination_query = self.request.GET.copy()
        pagination_query.pop("page", None)
        context["genres"] = Genre.objects.all()
        context["ratings"] = range(1, 11)
        context["filters"] = self.get_filters()
        context["pagination_query"] = pagination_query.urlencode()
        return context


class MovieDetailView(DetailView):
    """Показывает подробную информацию об одном фильме."""

    model = Movie
    template_name = "movies/movie_detail.html"
    context_object_name = "movie"

    def get_queryset(self):
        return Movie.objects.select_related("owner").prefetch_related("genres")


class MovieCreateView(LoginRequiredMixin, CreateView):
    """Создает фильм и назначает текущего пользователя его владельцем."""

    model = Movie
    form_class = MovieForm
    template_name = "movies/movie_form.html"

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class OwnerRequiredMixin(UserPassesTestMixin):
    """Проверяет, что текущий пользователь владеет выбранным фильмом."""

    def test_func(self):
        obj = self.get_object()
        return obj.owner == self.request.user


class MovieUpdateView(LoginRequiredMixin, OwnerRequiredMixin, UpdateView):
    """Редактирует фильм только после входа и проверки владельца."""

    model = Movie
    form_class = MovieForm
    template_name = "movies/movie_form.html"


class MovieDeleteView(LoginRequiredMixin, OwnerRequiredMixin, DeleteView):
    """Удаляет фильм только после входа и проверки владельца."""

    model = Movie
    template_name = "movies/movie_confirm_delete.html"
    success_url = reverse_lazy("movie_list")


class GenreListView(LoginRequiredMixin, ListView):
    """Показывает авторизованному пользователю список жанров."""

    model = Genre
    template_name = "movies/genre_list.html"
    context_object_name = "genres"


class GenreCreateView(LoginRequiredMixin, CreateView):
    """Создает новый жанр через HTML-форму."""

    model = Genre
    form_class = GenreForm
    template_name = "movies/genre_form.html"
    success_url = reverse_lazy("genre_list")


class GenreUpdateView(LoginRequiredMixin, UpdateView):
    """Изменяет существующий жанр через HTML-форму."""

    model = Genre
    form_class = GenreForm
    template_name = "movies/genre_form.html"
    success_url = reverse_lazy("genre_list")


class GenreDeleteView(LoginRequiredMixin, DeleteView):
    """Удаляет жанр после подтверждения пользователя."""

    model = Genre
    template_name = "movies/genre_confirm_delete.html"
    success_url = reverse_lazy("genre_list")


class SignUpView(CreateView):
    """Регистрирует пользователя через HTML и сразу выполняет вход."""

    form_class = RegisterForm
    template_name = "registration/register.html"
    success_url = reverse_lazy("movie_list")

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        return response


class RegisterView(generics.CreateAPIView):
    """Предоставляет публичный API endpoint регистрации."""

    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class GenreViewSet(viewsets.ModelViewSet):
    """Предоставляет REST CRUD для жанров с защищенными операциями записи."""

    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


class MovieViewSet(MovieQueryMixin, viewsets.ModelViewSet):
    """Предоставляет REST CRUD, поиск и фильтрацию фильмов."""

    serializer_class = MovieSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]

    def get_queryset(self):
        return self.filtered_queryset()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

# Техническая документация

## 1. Паспорт проекта

**Название:** Katalog kolekcji filmow  
**Тема:** Zadanie 12 - Katalog kolekcji filmow  
**Тип:** веб-приложение с HTML-интерфейсом и REST API  
**Архитектура:** Django MTV, соответствующая классическому MVC  
**Основной язык:** Python  
**База данных:** SQLite

Приложение предназначено для ведения каталога фильмов. Гость может
просматривать, искать и фильтровать фильмы. После авторизации пользователь
может добавлять фильмы, редактировать и удалять собственные записи, а также
управлять жанрами. Для программного доступа реализован REST API с
JWT-авторизацией.

## 2. Реализованные функции

- публичный список фильмов;
- страница подробной информации о фильме;
- создание, редактирование и удаление фильмов;
- разграничение прав по владельцу фильма;
- регистрация, вход и выход пользователя;
- управление жанрами;
- связь фильмов и жанров ManyToMany;
- поиск по названию и режиссеру;
- фильтрация по оценке, году и жанру;
- пагинация по 12 фильмов;
- административная панель Django;
- REST API для фильмов и жанров;
- JWT-аутентификация API;
- серверная и клиентская валидация;
- демонстрационные данные;
- автоматические тесты;
- запуск через Docker.

## 3. Используемые технологии

| Технология | Назначение |
|---|---|
| Python 3.12 | основной язык разработки |
| Django 6 | веб-фреймворк, ORM, формы, шаблоны и авторизация |
| Django REST Framework | создание REST API |
| SimpleJWT | JWT-аутентификация API |
| SQLite | хранение данных |
| HTML/CSS | пользовательский интерфейс |
| Docker | контейнеризация приложения |

Основные зависимости находятся в `requirements.txt`:

```text
Django>=6.0,<6.1
djangorestframework>=3.17,<3.18
djangorestframework-simplejwt>=5.5,<5.6
```

## 4. Структура каталогов

```text
projekt_dj/
|-- config/
|   |-- settings.py       # настройки Django
|   |-- urls.py           # корневые маршруты
|   |-- asgi.py           # ASGI-точка входа
|   `-- wsgi.py           # WSGI-точка входа
|-- movies/
|   |-- admin.py          # административная панель
|   |-- forms.py          # формы
|   |-- models.py         # модели данных
|   |-- permissions.py    # права доступа API
|   |-- serializers.py    # сериализаторы API
|   |-- tests.py          # тесты
|   |-- urls.py           # маршруты приложения
|   `-- views.py          # HTML-контроллеры и API
|-- templates/            # HTML-шаблоны
|-- static/css/           # CSS
|-- docs/                 # документация
|-- demo_data.json        # демонстрационные данные
|-- Dockerfile
|-- docker-compose.yml
|-- manage.py
|-- requirements.txt
`-- README.md
```

## 5. Архитектура MVC/MTV

Django использует термин MTV:

- **Model** хранит данные и бизнес-правила.
- **Template** формирует HTML-представление.
- **View** принимает HTTP-запрос и выполняет роль контроллера.

Соответствие классическому MVC:

| MVC | Django MTV | Реализация |
|---|---|---|
| Model | Model | `movies/models.py` |
| View | Template | `templates/` |
| Controller | View | `movies/views.py` |

### Пример обработки запроса

При запросе `GET /`:

1. `config/urls.py` передает запрос в `movies/urls.py`.
2. Маршрут выбирает `MovieListView`.
3. Контроллер получает фильмы через Django ORM.
4. `MovieQueryMixin` применяет фильтры.
5. Данные передаются в `movie_list.html`.
6. Шаблон возвращает HTML пользователю.

## 6. Модели данных

Модели определены в `movies/models.py`.

### 6.1. Genre

```python
class Genre(models.Model):
    name = models.CharField(max_length=80, unique=True)
```

Модель хранит жанры фильмов.

| Поле | Тип | Назначение |
|---|---|---|
| `id` | BigAutoField | первичный ключ |
| `name` | CharField | уникальное название жанра |

Жанры сортируются по названию.

### 6.2. Movie

```python
class Movie(models.Model):
    title = models.CharField(max_length=200)
    director = models.CharField(max_length=160)
    rating = models.PositiveSmallIntegerField(...)
    description = models.TextField()
    release_year = models.PositiveIntegerField(...)
    genres = models.ManyToManyField(Genre, ...)
    created_at = models.DateTimeField(auto_now_add=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, ...)
```

| Поле | Тип | Назначение |
|---|---|---|
| `title` | CharField | название фильма |
| `director` | CharField | режиссер |
| `rating` | PositiveSmallIntegerField | оценка от 1 до 10 |
| `description` | TextField | описание |
| `release_year` | PositiveIntegerField | год выпуска |
| `genres` | ManyToManyField | жанры фильма |
| `created_at` | DateTimeField | дата добавления |
| `owner` | ForeignKey | владелец записи |

### 6.3. Связи

```text
User 1 -------- N Movie
Genre N ------- N Movie
```

- Один пользователь может создать много фильмов.
- Каждый фильм принадлежит одному пользователю.
- Один фильм может иметь несколько жанров.
- Один жанр может принадлежать нескольким фильмам.

При удалении пользователя его фильмы удаляются из-за `on_delete=models.CASCADE`.

### 6.4. Валидация моделей

Рейтинг ограничен диапазоном 1-10:

```python
validators=[MinValueValidator(1), MaxValueValidator(10)]
```

Функция `validate_release_year` запрещает год, превышающий текущий.

## 7. Формы

Формы определены в `movies/forms.py`.

### RegisterForm

Наследуется от стандартной `UserCreationForm`. Обрабатывает имя пользователя,
email и два поля пароля.

### MovieForm

Создается на основе `Movie` и содержит:

- название;
- режиссера;
- рейтинг;
- описание;
- год;
- жанры.

Клиентские ограничения:

- рейтинг: `min=1`, `max=10`;
- год: `min=1888`, `max=текущий год`;
- жанры представлены checkbox-полями.

### GenreForm

Используется для создания и редактирования жанра.

## 8. HTML-контроллеры

Контроллеры находятся в `movies/views.py`.

### Фильмы

| Класс | Назначение |
|---|---|
| `MovieListView` | список, поиск, фильтрация и пагинация |
| `MovieDetailView` | просмотр фильма |
| `MovieCreateView` | создание фильма |
| `MovieUpdateView` | редактирование фильма |
| `MovieDeleteView` | удаление фильма |

`MovieCreateView.form_valid()` автоматически устанавливает владельца:

```python
form.instance.owner = self.request.user
```

`OwnerRequiredMixin` проверяет, что пользователь является владельцем фильма.

### Жанры

| Класс | Назначение |
|---|---|
| `GenreListView` | список жанров |
| `GenreCreateView` | создание жанра |
| `GenreUpdateView` | редактирование жанра |
| `GenreDeleteView` | удаление жанра |

### Пользователи

`SignUpView` создает пользователя через HTML-форму и сразу выполняет вход.

## 9. Поиск и фильтрация

Общая логика находится в `MovieQueryMixin`.

Поддерживаются GET-параметры:

| Параметр | Назначение |
|---|---|
| `q` | поиск по названию или режиссеру |
| `rating` | точная оценка |
| `year` | год выпуска |
| `genre` | идентификатор жанра |

Поиск выполняется через `Q`:

```python
Q(title__icontains=query) | Q(director__icontains=query)
```

Числовые параметры предварительно преобразуются функцией
`clean_int_filter()`. Некорректные значения игнорируются.

Для оптимизации запросов используются:

```python
select_related("owner")
prefetch_related("genres")
```

Это уменьшает количество SQL-запросов при выводе владельца и жанров.

## 10. Маршруты HTML

| Метод | URL | Назначение |
|---|---|---|
| GET | `/` | список фильмов |
| GET/POST | `/movies/add/` | создание фильма |
| GET | `/movies/<id>/` | детали фильма |
| GET/POST | `/movies/<id>/edit/` | редактирование |
| GET/POST | `/movies/<id>/delete/` | удаление |
| GET | `/genres/` | список жанров |
| GET/POST | `/genres/add/` | создание жанра |
| GET/POST | `/genres/<id>/edit/` | редактирование жанра |
| GET/POST | `/genres/<id>/delete/` | удаление жанра |
| GET/POST | `/register/` | регистрация |
| GET/POST | `/accounts/login/` | вход |
| POST | `/accounts/logout/` | выход |
| GET | `/admin/` | административная панель |

## 11. REST API

API реализовано через Django REST Framework.

### Сериализаторы

- `RegisterSerializer` создает пользователей через API.
- `GenreSerializer` преобразует жанры в JSON.
- `MovieSerializer` преобразует фильмы в JSON.

`MovieSerializer` возвращает:

- `genres` с идентификаторами жанров;
- `genre_names` с названиями жанров;
- `owner` с именем владельца.

### API фильмов

| Метод | URL | Доступ |
|---|---|---|
| GET | `/api/movies/` | всем |
| POST | `/api/movies/` | авторизованным |
| GET | `/api/movies/{id}/` | всем |
| PUT/PATCH | `/api/movies/{id}/` | владельцу |
| DELETE | `/api/movies/{id}/` | владельцу |

Пример создания:

```http
POST /api/movies/
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "title": "Matrix",
  "director": "Lana Wachowski, Lilly Wachowski",
  "rating": 9,
  "description": "Opis filmu",
  "release_year": 1999,
  "genres": [2]
}
```

### API жанров

| Метод | URL | Доступ |
|---|---|---|
| GET | `/api/genres/` | всем |
| POST | `/api/genres/` | авторизованным |
| GET | `/api/genres/{id}/` | всем |
| PUT/PATCH | `/api/genres/{id}/` | авторизованным |
| DELETE | `/api/genres/{id}/` | авторизованным |

## 12. Аутентификация и права

### HTML-интерфейс

Используются сессии Django:

- `LoginRequiredMixin` ограничивает доступ гостей;
- `UserPassesTestMixin` проверяет владельца фильма;
- формы POST защищены CSRF-токенами.

### REST API

Используется JWT:

```http
POST /api/token/
Content-Type: application/json

{
  "username": "demo",
  "password": "demo12345"
}
```

Ответ:

```json
{
  "refresh": "...",
  "access": "..."
}
```

Токен передается в запросах:

```http
Authorization: Bearer <access_token>
```

Класс `IsOwnerOrReadOnly` разрешает безопасные GET-запросы всем, но изменение
фильма разрешает только владельцу.

## 13. Административная панель

Модели `Movie` и `Genre` зарегистрированы в `movies/admin.py`.

Для фильмов настроены:

- отображение основных полей;
- фильтрация по рейтингу, году и жанрам;
- поиск;
- удобный выбор ManyToMany-жанров.

Создание администратора:

```powershell
python manage.py createsuperuser
```

Адрес:

```text
http://127.0.0.1:8000/admin/
```

## 14. Настройки и база данных

Основные настройки находятся в `config/settings.py`.

Поддерживаемые переменные окружения:

| Переменная | Назначение |
|---|---|
| `SECRET_KEY` | секретный ключ Django |
| `DEBUG` | режим отладки |
| `ALLOWED_HOSTS` | разрешенные хосты |
| `SQLITE_NAME` | путь к SQLite-файлу |

По умолчанию используется `db.sqlite3` в корне проекта.

Для папки OneDrive рекомендуется:

```powershell
$env:SQLITE_NAME="$env:TEMP\projekt_dj.sqlite3"
```

## 15. Миграции

Миграция приложения находится в:

```text
movies/migrations/0001_initial.py
```

Применение миграций:

```powershell
python manage.py migrate
```

Просмотр состояния:

```powershell
python manage.py showmigrations
```

## 16. Демонстрационные данные

Файл `demo_data.json` содержит:

- пользователя `demo`;
- жанры `Dramat`, `Sci-Fi`, `Komedia`;
- три фильма.

Загрузка:

```powershell
python manage.py loaddata demo_data.json
```

Данные для входа:

```text
login: demo
password: demo12345
```

## 17. Docker-контейнер

### Dockerfile

`Dockerfile` выполняет следующие действия:

1. Использует образ `python:3.12-slim`.
2. Устанавливает рабочую папку `/app`.
3. Копирует `requirements.txt`.
4. Устанавливает зависимости.
5. Копирует проект.
6. Открывает порт 8000.
7. Запускает Django.

### docker-compose.yml

Compose-конфигурация:

- собирает образ;
- применяет миграции;
- загружает demo-data;
- запускает сервер;
- публикует порт `8000:8000`;
- хранит SQLite в Docker volume.

Запуск:

```powershell
docker compose up --build
```

Просмотр контейнера:

```powershell
docker compose ps
docker ps
```

Просмотр логов:

```powershell
docker compose logs web
```

Остановка:

```powershell
docker compose down
```

## 18. Тестирование

Тесты находятся в `movies/tests.py`.

Проверяются:

- запрет будущего года выпуска;
- публичное чтение API;
- запрет изменения чужого фильма;
- создание фильма авторизованным пользователем;
- выдача JWT;
- обработка некорректных фильтров;
- названия жанров в API;
- права на создание жанров;
- сохранение фильтров при пагинации;
- создание жанра через HTML;
- перенаправление гостя на вход.

Запуск:

```powershell
python manage.py test
```

Ожидаемый результат:

```text
Ran 12 tests
OK
```

## 19. Локальный запуск

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata demo_data.json
python manage.py runserver
```

Адрес:

```text
http://127.0.0.1:8000/
```

## 20. Безопасность

В проекте реализованы:

- хеширование паролей Django;
- стандартные валидаторы паролей;
- CSRF-защита HTML-форм;
- ограничение действий для гостей;
- проверка владельца фильма;
- JWT для API;
- серверная валидация;
- переменные окружения для настроек.

Для production необходимо дополнительно:

- установить `DEBUG=False`;
- задать безопасный `SECRET_KEY`;
- настроить `ALLOWED_HOSTS`;
- использовать production WSGI-сервер;
- перейти на PostgreSQL;
- настроить HTTPS и сбор static-файлов.

## 21. Выполнение требований задания

| Требование | Выполнение |
|---|---|
| модель: название, режиссер, оценка | выполнено |
| контроллеры HTTP | выполнено |
| список объектов | выполнено |
| формы добавления и редактирования | выполнено |
| дополнительная модель и связь | `Genre`, ManyToMany |
| стилизованный интерфейс | выполнено |
| Docker | выполнено |
| тесты | выполнено |
| валидация | выполнено |
| поиск и фильтрация | выполнено |
| логин и JWT | выполнено |
| README и инструкция запуска | выполнено |

## 22. Возможные дальнейшие улучшения

- добавить постеры фильмов;
- добавить комментарии и пользовательские оценки;
- ограничить изменение глобальных жанров администраторами;
- перейти с SQLite на PostgreSQL;
- добавить OpenAPI/Swagger;
- добавить CI для автоматического запуска тестов;
- использовать production-сервер Gunicorn или Uvicorn.

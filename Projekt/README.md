# Katalog kolekcji filmow

Webowa aplikacja w Django zgodna z podejsciem MVC/MTV. Projekt realizuje temat
`Zadanie 12 - Katalog kolekcji filmow`: pozwala przegladac katalog filmow,
zarzadzac wlasnymi filmami po zalogowaniu oraz korzystac z API zabezpieczonego JWT.

## Spis tresci

- [Funkcjonalnosci](#funkcjonalnosci)
- [Technologie](#technologie)
- [Struktura MVC/MTV](#struktura-mvcmtv)
- [Uruchomienie lokalne](#uruchomienie-lokalne)
- [Uruchomienie w Dockerze](#uruchomienie-w-dockerze)
- [Dane demo](#dane-demo)
- [Testy](#testy)
- [Endpointy HTML](#endpointy-html)
- [API](#api)
- [JWT](#jwt)
- [Dokumentacja dodatkowa](#dokumentacja-dodatkowa)
- [Struktura projektu](#struktura-projektu)

## Funkcjonalnosci

- publiczna lista filmow
- szczegoly pojedynczego filmu
- dodawanie, edycja i usuwanie filmow przez zalogowanych uzytkownikow
- ograniczenie edycji i usuwania filmu do wlasciciela
- zarzadzanie gatunkami filmow w interfejsie HTML
- gatunki filmowe jako relacja ManyToMany
- wyszukiwanie po tytule lub rezyserze
- filtrowanie po ocenie, roku wydania i gatunku
- rejestracja i logowanie w widokach HTML
- endpointy API Django REST Framework
- JWT: logowanie, refresh tokenu i rejestracja przez API
- przykladowe testy jednostkowe i integracyjne

## Technologie

- Python 3.12
- Django 6
- Django REST Framework
- djangorestframework-simplejwt
- SQLite
- HTML + CSS
- Docker

## Struktura MVC/MTV

Django uzywa wzorca MTV, ktory odpowiada klasycznemu MVC:

- Model: `movies/models.py` - modele `Movie` i `Genre`
- View w sensie prezentacji: `templates/` - szablony HTML
- Controller: `movies/views.py` - obsluga zadan HTTP i logika widokow

Model glowny zadania zawiera wymagane pola `title`, `director`, `rating`, a takze
dodatkowe pola `description`, `release_year`, `genres`, `created_at` i `owner`.

## Uruchomienie lokalne

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata demo_data.json
python manage.py createsuperuser
python manage.py runserver
```

Aplikacja bedzie dostepna pod adresem:

```text
http://127.0.0.1:8000/
```

Jesli SQLite zwroci blad zapisu w katalogu synchronizowanym przez OneDrive,
ustaw plik bazy poza OneDrive:

```powershell
$env:SQLITE_NAME="$env:TEMP\projekt_dj.sqlite3"
python manage.py migrate
python manage.py loaddata demo_data.json
python manage.py runserver
```

Opcjonalne ustawienia przez zmienne srodowiskowe:

- `SECRET_KEY` - klucz aplikacji Django
- `DEBUG` - `True` albo `False`
- `ALLOWED_HOSTS` - lista hostow oddzielona przecinkami
- `SQLITE_NAME` - sciezka do pliku SQLite

## Uruchomienie w Dockerze

```powershell
docker compose up --build
```

Aplikacja bedzie dostepna pod adresem:

```text
http://127.0.0.1:8000/
```

## Dane demo

Projekt zawiera plik `demo_data.json` z przykladowym uzytkownikiem, gatunkami
i filmami.

Przykladowe konto:

```text
login: demo
haslo: demo12345
```

Wczytanie danych:

```powershell
python manage.py loaddata demo_data.json
```

## Testy

```powershell
python manage.py test
```

## Endpointy HTML

- `GET /` - lista filmow
- `GET /movies/<id>/` - szczegoly filmu
- `GET, POST /movies/add/` - dodawanie filmu
- `GET, POST /movies/<id>/edit/` - edycja filmu
- `GET, POST /movies/<id>/delete/` - usuwanie filmu
- `GET /genres/` - lista gatunkow
- `GET, POST /genres/add/` - dodawanie gatunku
- `GET, POST /genres/<id>/edit/` - edycja gatunku
- `GET, POST /genres/<id>/delete/` - usuwanie gatunku
- `GET, POST /accounts/login/` - logowanie
- `POST /accounts/logout/` - wylogowanie
- `GET, POST /register/` - rejestracja

## API

- `GET /api/movies/` - lista filmow
- `POST /api/movies/` - utworzenie filmu, wymagany JWT
- `GET /api/movies/{id}/` - szczegoly filmu
- `PUT /api/movies/{id}/` - pelna edycja, tylko wlasciciel
- `PATCH /api/movies/{id}/` - czesciowa edycja, tylko wlasciciel
- `DELETE /api/movies/{id}/` - usuniecie, tylko wlasciciel
- `GET /api/genres/` - lista gatunkow
- `POST /api/genres/` - utworzenie gatunku, wymagany JWT
- `GET /api/genres/{id}/` - szczegoly gatunku
- `PUT /api/genres/{id}/` - edycja gatunku, wymagany JWT
- `DELETE /api/genres/{id}/` - usuniecie gatunku, wymagany JWT

Odpowiedz filmu zawiera pole `genres` z identyfikatorami oraz `genre_names`
z nazwami gatunkow.

Parametry filtrowania API sa takie same jak w widoku HTML:

- `q` - tytul lub rezyser
- `rating` - ocena 1-10
- `year` - rok wydania
- `genre` - identyfikator gatunku

Przyklad:

```text
GET /api/movies/?q=matrix&rating=9
```

## JWT

Rejestracja przez API:

```http
POST /api/register/
Content-Type: application/json

{
  "username": "jan",
  "email": "jan@example.com",
  "password": "bardzo-tajne-haslo"
}
```

Pobranie tokenow:

```http
POST /api/token/
Content-Type: application/json

{
  "username": "jan",
  "password": "bardzo-tajne-haslo"
}
```

Odpowiedz zawiera `access` i `refresh`. Token `access` nalezy przekazywac w naglowku:

```http
Authorization: Bearer <access_token>
```

Odswiezenie tokenu:

```http
POST /api/token/refresh/
Content-Type: application/json

{
  "refresh": "<refresh_token>"
}
```

## Dokumentacja dodatkowa

Pelny opis techniczny projektu znajduje sie w plikach:

- `docs/DOKUMENTACJA_TECHNICZNA.md` - dodatkowa dokumentacja techniczna po rosyjsku
- `docs/PREZENTACJA_RU.md` - material do ustnego omowienia projektu po rosyjsku
- `docs/TECHNICAL_RU.md` - pelna dokumentacja techniczna po rosyjsku
- `docs/PRESENTATION_RU.md` - scenariusz prezentacji i demonstracji projektu

## Struktura projektu

```text
projekt_dj/
|-- config/
|-- docs/
|-- movies/
|-- static/
|-- templates/
|-- demo_data.json
|-- Dockerfile
|-- docker-compose.yml
|-- manage.py
|-- requirements.txt
`-- README.md
```

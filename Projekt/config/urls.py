from django.contrib import admin
from django.urls import include, path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from movies.views import RegisterView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("movies.urls")),
    path("accounts/", include("django.contrib.auth.urls")),
    path("api/register/", RegisterView.as_view(), name="api_register"),
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]

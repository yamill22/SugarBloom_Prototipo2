
from django.contrib import admin
from django.urls import path, include


urlpatterns = [

    path("admin/", admin.site.urls),

    path("", include("core.urls")),

    path("clientes/", include("clientes.urls")),

    path("catalogo/", include("catalogo.urls")),

    path("cotizaciones/", include("cotizaciones.urls")),

    path("agenda/", include("agenda.urls")),

    path("pagos/", include("pagos.urls")),

]

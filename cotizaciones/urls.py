from django.urls import path
from . import views

app_name = "cotizaciones"

urlpatterns = [
    path("", views.lista_cotizaciones, name="lista"),
    path("nueva/", views.crear_cotizacion, name="crear"),
    path("<int:pk>/", views.detalle_cotizacion, name="detalle"),
    path("<int:pk>/editar/", views.editar_cotizacion, name="editar"),
]
from django.urls import path
from . import views

app_name = "agenda"

urlpatterns = [
    path("", views.calendario, name="calendario"),
    path(
        "cotizacion/<int:cotizacion_pk>/agendar/",
        views.agendar_cotizacion,
        name="agendar_cotizacion"
    ),
    path("<int:pk>/", views.detalle_evento, name="detalle"),
    path("<int:pk>/editar/", views.editar_evento, name="editar"),
    path("<int:pk>/cancelar/", views.cancelar_evento, name="cancelar"),
]
from django.urls import path
from . import views

app_name = "pagos"

urlpatterns = [
    path("", views.lista_pagos, name="lista"),
    path(
        "evento/<int:evento_pk>/",
        views.detalle_pagos,
        name="detalle"
    ),
    path(
        "evento/<int:evento_pk>/nuevo/",
        views.registrar_pago,
        name="registrar"
    ),
]
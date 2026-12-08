
from django.urls import path
from . import views

app_name = "catalogo"

urlpatterns = [

    path("", views.lista_productos, name="lista"),

    path("nuevo/", views.crear_producto, name="crear"),

    path("<int:pk>/editar/", views.editar_producto, name="editar"),

    path(
        "<int:pk>/estado/",
        views.cambiar_estado_producto,
        name="cambiar_estado"
    ),

]

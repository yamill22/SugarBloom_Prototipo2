

from django.contrib import admin
from .models import Cliente


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = (
        "nombre",
        "rut",
        "telefono",
        "correo",
        "tipo_cliente"
    )

    search_fields = ("nombre", "rut", "correo")
    list_filter = ("tipo_cliente",)


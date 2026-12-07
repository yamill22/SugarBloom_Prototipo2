
from django.contrib import admin

from .models import Cotizacion, DetalleCotizacion


class DetalleCotizacionInline(admin.TabularInline):
    model = DetalleCotizacion
    extra = 1

    fields = (
        "producto",
        "cantidad",
        "nombre_producto",
        "precio_unitario",
        "subtotal",
    )

    readonly_fields = (
        "nombre_producto",
        "precio_unitario",
        "subtotal",
    )


@admin.register(Cotizacion)
class CotizacionAdmin(admin.ModelAdmin):

    list_display = (
        "numero",
        "cliente",
        "fecha_emision",
        "fecha_evento",
        "estado",
        "total",
    )

    list_filter = (
        "estado",
        "fecha_emision",
        "fecha_evento",
    )

    search_fields = (
        "numero",
        "cliente__nombre",
    )

    readonly_fields = (
        "numero",
        "subtotal",
        "monto_iva",
        "total",
        "creado_en",
        "actualizado_en",
    )

    inlines = [DetalleCotizacionInline]

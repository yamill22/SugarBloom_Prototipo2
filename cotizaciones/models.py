
from decimal import Decimal, ROUND_HALF_UP

from django.db import models
from django.db.models import Sum
from django.utils import timezone


class Cotizacion(models.Model):

    ESTADOS = [
        ("PENDIENTE", "Pendiente"),
        ("APROBADA", "Aprobada"),
        ("RECHAZADA", "Rechazada"),
    ]

    numero = models.CharField(
        max_length=20,
        unique=True,
        blank=True
    )

    cliente = models.ForeignKey(
        "clientes.Cliente",
        on_delete=models.PROTECT,
        related_name="cotizaciones"
    )

    fecha_emision = models.DateField(
        default=timezone.localdate
    )

    fecha_evento = models.DateField()

    tipo_evento = models.CharField(
        max_length=100,
        blank=True
    )

    estado = models.CharField(
        max_length=12,
        choices=ESTADOS,
        default="PENDIENTE"
    )

    porcentaje_iva = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("19.00")
    )

    subtotal = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00")
    )

    monto_iva = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00")
    )

    total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00")
    )

    observaciones = models.TextField(blank=True)

    creado_en = models.DateTimeField(auto_now_add=True)

    actualizado_en = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        nueva = self.pk is None

        if nueva:
            super().save(*args, **kwargs)

            self.numero = (
                f"COT-{self.fecha_emision.year}-{self.pk:04d}"
            )

            super().save(update_fields=["numero"])
        else:
            super().save(*args, **kwargs)

    def recalcular_totales(self):
        subtotal = (
            self.detalles.aggregate(
                suma=Sum("subtotal")
            )["suma"]
            or Decimal("0.00")
        )

        iva = (
            subtotal * self.porcentaje_iva / Decimal("100")
        ).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

        self.subtotal = subtotal
        self.monto_iva = iva
        self.total = subtotal + iva

        self.save(
            update_fields=[
                "subtotal",
                "monto_iva",
                "total",
                "actualizado_en",
            ]
        )

    def __str__(self):
        return self.numero or "Nueva cotización"

    class Meta:
        verbose_name = "Cotización"
        verbose_name_plural = "Cotizaciones"
        ordering = ["-fecha_emision", "-id"]


class DetalleCotizacion(models.Model):

    cotizacion = models.ForeignKey(
        Cotizacion,
        on_delete=models.CASCADE,
        related_name="detalles"
    )

    producto = models.ForeignKey(
        "catalogo.Producto",
        on_delete=models.PROTECT,
        related_name="detalles_cotizacion"
    )

    nombre_producto = models.CharField(
        max_length=120,
        blank=True
    )

    cantidad = models.PositiveIntegerField(default=1)

    precio_unitario = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00")
    )

    subtotal = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00")
    )

    def save(self, *args, **kwargs):

        producto_cambio = self._state.adding

        if self.pk:
            producto_anterior = (
                type(self).objects
                .filter(pk=self.pk)
                .values_list("producto_id", flat=True)
                .first()
            )

            producto_cambio = producto_anterior != self.producto_id

        if producto_cambio:
            self.nombre_producto = self.producto.nombre
            self.precio_unitario = self.producto.precio_unitario

        self.subtotal = (
            self.precio_unitario * self.cantidad
        ).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

        super().save(*args, **kwargs)

        self.cotizacion.recalcular_totales()

    def delete(self, *args, **kwargs):
        cotizacion = self.cotizacion

        super().delete(*args, **kwargs)

        cotizacion.recalcular_totales()

    def __str__(self):
        return f"{self.nombre_producto} x {self.cantidad}"

    class Meta:
        verbose_name = "Detalle de cotización"
        verbose_name_plural = "Detalles de cotización"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(cantidad__gt=0),
                name="cantidad_detalle_mayor_cero"
            )
        ]


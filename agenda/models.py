from django.db import models
from cotizaciones.models import Cotizacion


class Evento(models.Model):
    ESTADOS = [
        ("PROGRAMADO", "Programado"),
        ("CANCELADO", "Cancelado"),
    ]

    cotizacion = models.OneToOneField(
        Cotizacion,
        on_delete=models.PROTECT,
        related_name="evento"
    )

    fecha = models.DateField()
    hora_inicio = models.TimeField(null=True, blank=True)
    hora_termino = models.TimeField(null=True, blank=True)

    direccion = models.CharField(max_length=255, blank=True)
    detalles_logistica = models.TextField(blank=True)

    estado = models.CharField(
        max_length=12,
        choices=ESTADOS,
        default="PROGRAMADO"
    )

    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.cotizacion.numero} - {self.fecha}"

    class Meta:
        ordering = ["fecha", "hora_inicio"]
        verbose_name = "Evento"
        verbose_name_plural = "Eventos"

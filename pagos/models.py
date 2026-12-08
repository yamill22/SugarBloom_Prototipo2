from django.db import models
from django.db.models import Q
from django.core.validators import MinValueValidator
from django.utils import timezone
from decimal import Decimal

from agenda.models import Evento


class Pago(models.Model):

    METODOS = [
        ("EFECTIVO", "Efectivo"),
        ("TRANSFERENCIA", "Transferencia"),
        ("DEBITO", "Tarjeta de débito"),
        ("CREDITO", "Tarjeta de crédito"),
        ("OTRO", "Otro"),
    ]

    evento = models.ForeignKey(
        Evento,
        on_delete=models.PROTECT,
        related_name="pagos"
    )

    monto = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))]
    )

    fecha_pago = models.DateField(default=timezone.localdate)

    metodo = models.CharField(
        max_length=20,
        choices=METODOS
    )

    observaciones = models.TextField(blank=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Abono de ${self.monto} - {self.evento}"

    class Meta:
        ordering = ["-fecha_pago", "-creado_en"]
        verbose_name = "Abono"
        verbose_name_plural = "Abonos"
        constraints = [
            models.CheckConstraint(
                condition=Q(monto__gt=0),
                name="pago_monto_mayor_cero"
            )
        ]
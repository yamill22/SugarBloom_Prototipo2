from decimal import Decimal

from django import forms
from django.core.exceptions import ValidationError
from django.db.models import Sum

from .models import Pago


class PagoForm(forms.ModelForm):

    class Meta:
        model = Pago
        fields = [
            "monto",
            "fecha_pago",
            "metodo",
            "observaciones",
        ]
        widgets = {
            "monto": forms.NumberInput(attrs={
                "min": "0.01",
                "step": "0.01",
                "placeholder": "Ej. 50000",
            }),
            "fecha_pago": forms.DateInput(attrs={
                "type": "date"
            }),
            "observaciones": forms.Textarea(attrs={
                "rows": 3
            }),
        }

    def __init__(self, *args, evento=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.evento = evento

    def clean_monto(self):
        monto = self.cleaned_data.get("monto")

        if monto is None or not self.evento:
            return monto

        abonado = self.evento.pagos.aggregate(
            total=Sum("monto")
        )["total"] or Decimal("0.00")

        saldo = self.evento.cotizacion.total - abonado

        if monto > saldo:
            raise ValidationError(
                f"El abono supera el saldo pendiente. "
                f"El máximo permitido es ${saldo:,.0f}."
            )

        return monto
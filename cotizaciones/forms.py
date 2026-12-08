from django import forms
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.forms import inlineformset_factory, BaseInlineFormSet

from clientes.models import Cliente
from catalogo.models import Producto
from .models import Cotizacion, DetalleCotizacion


class CotizacionForm(forms.ModelForm):
    class Meta:
        model = Cotizacion
        fields = [
            "cliente",
            "fecha_evento",
            "tipo_evento",
            "observaciones",
        ]
        widgets = {
            "fecha_evento": forms.DateInput(attrs={"type": "date"}),
            "observaciones": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["cliente"].queryset = Cliente.objects.order_by("nombre")


class DetalleCotizacionForm(forms.ModelForm):
    class Meta:
        model = DetalleCotizacion
        fields = ["producto", "cantidad"]
        widgets = {
            "cantidad": forms.NumberInput(attrs={
                "min": 1,
                "step": 1,
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        productos = Producto.objects.filter(activo=True)

        # Permite mantener un producto que ya estaba en una cotización
        # aunque posteriormente haya sido desactivado.
        if self.instance.pk and self.instance.producto_id:
            productos = Producto.objects.filter(
                Q(activo=True) | Q(pk=self.instance.producto_id)
            )

        self.fields["producto"].queryset = productos.order_by("nombre")


class DetalleCotizacionBaseFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()

        if any(self.errors):
            return

        tiene_productos = any(
            form.cleaned_data
            and not form.cleaned_data.get("DELETE", False)
            and form.cleaned_data.get("producto")
            for form in self.forms
        )

        if not tiene_productos:
            raise ValidationError(
                "Debes agregar al menos un producto a la cotización."
            )


DetalleCotizacionFormSet = inlineformset_factory(
    Cotizacion,
    DetalleCotizacion,
    form=DetalleCotizacionForm,
    formset=DetalleCotizacionBaseFormSet,
    fields=["producto", "cantidad"],
    extra=1,
    can_delete=True,
)
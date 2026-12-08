
from django import forms
from django.core.validators import MinValueValidator
from .models import Producto


class ProductoForm(forms.ModelForm):

    class Meta:
        model = Producto

        fields = [
            "nombre",
            "descripcion",
            "precio_unitario",
        ]

        labels = {
            "nombre": "Nombre del producto",
            "descripcion": "Descripción",
            "precio_unitario": "Precio unitario",
        }

        widgets = {
            "nombre": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Ej. Coffee Break Ejecutivo",
            }),

            "descripcion": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": "Descripción del producto o servicio...",
            }),

            "precio_unitario": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0.01",
                "step": "0.01",
                "placeholder": "Ej. 6500",
            }),
        }

        field_validators = {
            "precio_unitario": [
                MinValueValidator(0.01)
            ]
        }

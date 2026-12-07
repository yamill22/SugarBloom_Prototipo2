
from django import forms
from .models import Cliente


class ClienteForm(forms.ModelForm):

    class Meta:
        model = Cliente

        fields = [
            "nombre",
            "rut",
            "telefono",
            "correo",
            "tipo_cliente",
            "observaciones",
        ]

        labels = {
            "nombre": "Nombre o razón social",
            "rut": "RUT",
            "telefono": "Teléfono",
            "correo": "Correo electrónico",
            "tipo_cliente": "Tipo de cliente",
            "observaciones": "Observaciones",
        }

        widgets = {
            "nombre": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Ej. Gabriela Cerda"
            }),

            "rut": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Ej. 12.345.678-9"
            }),

            "telefono": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Ej. +56912345678"
            }),

            "correo": forms.EmailInput(attrs={
                "class": "form-control",
                "placeholder": "correo@ejemplo.cl"
            }),

            "tipo_cliente": forms.Select(attrs={
                "class": "form-control"
            }),

            "observaciones": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": "Información adicional..."
            }),
        }

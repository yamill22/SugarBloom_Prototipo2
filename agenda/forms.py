from django import forms
from django.core.exceptions import ValidationError

from .models import Evento


class EventoForm(forms.ModelForm):
    class Meta:
        model = Evento
        fields = [
            "fecha",
            "hora_inicio",
            "hora_termino",
            "direccion",
            "detalles_logistica",
        ]
        widgets = {
            "fecha": forms.DateInput(attrs={"type": "date"}),
            "hora_inicio": forms.TimeInput(attrs={"type": "time"}),
            "hora_termino": forms.TimeInput(attrs={"type": "time"}),
            "detalles_logistica": forms.Textarea(attrs={"rows": 3}),
        }

    def clean(self):
        cleaned_data = super().clean()

        fecha = cleaned_data.get("fecha")
        inicio = cleaned_data.get("hora_inicio")
        termino = cleaned_data.get("hora_termino")

        if bool(inicio) != bool(termino):
            raise ValidationError(
                "Debes indicar tanto la hora de inicio como la de término."
            )

        if inicio and termino and termino <= inicio:
            raise ValidationError(
                "La hora de término debe ser posterior a la de inicio."
            )

        if not fecha:
            return cleaned_data

        eventos = Evento.objects.filter(
            fecha=fecha,
            estado="PROGRAMADO"
        )

        if self.instance.pk:
            eventos = eventos.exclude(pk=self.instance.pk)

        for evento in eventos.select_related("cotizacion"):
            # Sin horarios completos, consideramos ocupado todo ese día.
            if not inicio or not termino or not evento.hora_inicio or not evento.hora_termino:
                raise ValidationError(
                    f"Ya existe un evento programado ese día: "
                    f"{evento.cotizacion.numero}."
                )

            # Detectar si los horarios se cruzan.
            se_cruzan = (
                inicio < evento.hora_termino
                and termino > evento.hora_inicio
            )

            if se_cruzan:
                raise ValidationError(
                    f"El horario se cruza con otro evento: "
                    f"{evento.cotizacion.numero}."
                )

        return cleaned_data
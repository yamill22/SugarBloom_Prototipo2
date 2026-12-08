import calendar
from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST

from cotizaciones.models import Cotizacion
from .models import Evento
from .forms import EventoForm


MESES = [
    "Enero", "Febrero", "Marzo", "Abril",
    "Mayo", "Junio", "Julio", "Agosto",
    "Septiembre", "Octubre", "Noviembre", "Diciembre"
]


@login_required
def calendario(request):
    hoy = timezone.localdate()

    try:
        mes = int(request.GET.get("month", hoy.month))
        anio = int(request.GET.get("year", hoy.year))
        if mes < 1 or mes > 12:
            raise ValueError
    except (TypeError, ValueError):
        mes, anio = hoy.month, hoy.year

    calendario_mes = calendar.Calendar(
        firstweekday=0
    ).monthdatescalendar(anio, mes)

    fecha_inicio = calendario_mes[0][0]
    fecha_fin = calendario_mes[-1][-1]

    eventos = Evento.objects.filter(
        fecha__range=(fecha_inicio, fecha_fin)
    ).select_related(
        "cotizacion",
        "cotizacion__cliente"
    ).order_by("hora_inicio")

    eventos_por_fecha = {}

    for evento in eventos:
        eventos_por_fecha.setdefault(evento.fecha, []).append(evento)

    semanas = []

    for semana in calendario_mes:
        dias = []

        for dia in semana:
            dias.append({
                "fecha": dia,
                "es_mes_actual": dia.month == mes,
                "es_hoy": dia == hoy,
                "eventos": eventos_por_fecha.get(dia, []),
            })

        semanas.append(dias)

    if mes == 1:
        mes_anterior, anio_anterior = 12, anio - 1
    else:
        mes_anterior, anio_anterior = mes - 1, anio

    if mes == 12:
        mes_siguiente, anio_siguiente = 1, anio + 1
    else:
        mes_siguiente, anio_siguiente = mes + 1, anio

    return render(request, "agenda/calendario.html", {
        "semanas": semanas,
        "nombre_mes": MESES[mes - 1],
        "anio": anio,
        "mes": mes,
        "mes_anterior": mes_anterior,
        "anio_anterior": anio_anterior,
        "mes_siguiente": mes_siguiente,
        "anio_siguiente": anio_siguiente,
    })


@login_required
def agendar_cotizacion(request, cotizacion_pk):
    cotizacion = get_object_or_404(
        Cotizacion,
        pk=cotizacion_pk,
        estado="PENDIENTE"
    )

    if request.method == "POST":
        formulario = EventoForm(request.POST)

        if formulario.is_valid():
            with transaction.atomic():
                evento = formulario.save(commit=False)
                evento.cotizacion = cotizacion
                evento.save()

                cotizacion.estado = "APROBADA"
                cotizacion.save()

            messages.success(
                request,
                "Cotización aprobada y evento agregado a la agenda."
            )

            return redirect("agenda:detalle", pk=evento.pk)

    else:
        formulario = EventoForm(initial={
            "fecha": cotizacion.fecha_evento
        })

    return render(request, "agenda/formulario_evento.html", {
        "formulario": formulario,
        "cotizacion": cotizacion,
        "titulo": "Aprobar y agendar cotización",
    })


@login_required
def detalle_evento(request, pk):
    evento = get_object_or_404(
        Evento.objects.select_related(
            "cotizacion",
            "cotizacion__cliente"
        ),
        pk=pk
    )

    return render(request, "agenda/detalle_evento.html", {
        "evento": evento,
    })


@login_required
def editar_evento(request, pk):
    evento = get_object_or_404(
        Evento,
        pk=pk,
        estado="PROGRAMADO"
    )

    if request.method == "POST":
        formulario = EventoForm(
            request.POST,
            instance=evento
        )

        if formulario.is_valid():
            formulario.save()
            messages.success(request, "Evento actualizado correctamente.")
            return redirect("agenda:detalle", pk=evento.pk)

    else:
        formulario = EventoForm(instance=evento)

    return render(request, "agenda/formulario_evento.html", {
        "formulario": formulario,
        "evento": evento,
        "cotizacion": evento.cotizacion,
        "titulo": "Editar evento",
    })


@login_required
@require_POST
def cancelar_evento(request, pk):
    evento = get_object_or_404(
        Evento,
        pk=pk,
        estado="PROGRAMADO"
    )

    evento.estado = "CANCELADO"
    evento.save()

    messages.success(request, "El evento fue cancelado.")
    return redirect("agenda:detalle", pk=evento.pk)
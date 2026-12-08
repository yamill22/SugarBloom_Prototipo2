from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Sum, F, Value, DecimalField
from django.db.models.functions import Coalesce
from django.shortcuts import render, redirect, get_object_or_404

from agenda.models import Evento
from .models import Pago
from .forms import PagoForm


@login_required
def lista_pagos(request):

    eventos = Evento.objects.select_related(
        "cotizacion",
        "cotizacion__cliente"
    ).annotate(
        total_abonado=Coalesce(
            Sum("pagos__monto"),
            Value(Decimal("0.00")),
            output_field=DecimalField(
                max_digits=12,
                decimal_places=2
            )
        )
    ).annotate(
        saldo_pendiente=F("cotizacion__total") - F("total_abonado")
    ).order_by("-fecha")

    return render(request, "pagos/lista.html", {
        "eventos": eventos,
    })


@login_required
def detalle_pagos(request, evento_pk):

    evento = get_object_or_404(
        Evento.objects.select_related(
            "cotizacion",
            "cotizacion__cliente"
        ),
        pk=evento_pk
    )

    abonos = evento.pagos.all()

    total_abonado = abonos.aggregate(
        total=Sum("monto")
    )["total"] or Decimal("0.00")

    saldo_pendiente = evento.cotizacion.total - total_abonado

    return render(request, "pagos/detalle.html", {
        "evento": evento,
        "abonos": abonos,
        "total_abonado": total_abonado,
        "saldo_pendiente": saldo_pendiente,
    })


@login_required
def registrar_pago(request, evento_pk):

    evento = get_object_or_404(
        Evento.objects.select_related("cotizacion"),
        pk=evento_pk
    )

    if evento.estado != "PROGRAMADO":
        messages.warning(
            request,
            "No se pueden registrar nuevos abonos para un evento cancelado."
        )
        return redirect("pagos:detalle", evento_pk=evento.pk)

    total_abonado = evento.pagos.aggregate(
        total=Sum("monto")
    )["total"] or Decimal("0.00")

    saldo = evento.cotizacion.total - total_abonado

    if saldo <= 0:
        messages.info(request, "Esta cotización ya está completamente pagada.")
        return redirect("pagos:detalle", evento_pk=evento.pk)

    if request.method == "POST":
        formulario = PagoForm(request.POST, evento=evento)

        if formulario.is_valid():
            with transaction.atomic():

                # Bloquea el evento mientras se verifica el saldo
                # para evitar registrar abonos simultáneos que lo superen.
                evento_bloqueado = Evento.objects.select_for_update().select_related(
                    "cotizacion"
                ).get(pk=evento.pk)

                abonado_actual = evento_bloqueado.pagos.aggregate(
                    total=Sum("monto")
                )["total"] or Decimal("0.00")

                saldo_actual = evento_bloqueado.cotizacion.total - abonado_actual
                monto = formulario.cleaned_data["monto"]

                if evento_bloqueado.estado != "PROGRAMADO":
                    formulario.add_error(
                        None,
                        "El evento fue cancelado y no admite nuevos abonos."
                    )

                elif monto > saldo_actual:
                    formulario.add_error(
                        "monto",
                        f"El saldo actual es ${saldo_actual:,.0f}. "
                        "Ingresa un monto igual o inferior."
                    )

                else:
                    pago = formulario.save(commit=False)
                    pago.evento = evento_bloqueado
                    pago.save()

                    messages.success(
                        request,
                        "El abono se registró correctamente."
                    )

                    return redirect(
                        "pagos:detalle",
                        evento_pk=evento.pk
                    )

    else:
        formulario = PagoForm(evento=evento)

    return render(request, "pagos/formulario.html", {
        "formulario": formulario,
        "evento": evento,
        "saldo": saldo,
    })

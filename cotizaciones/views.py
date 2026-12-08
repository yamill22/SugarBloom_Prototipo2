from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404

from catalogo.models import Producto
from .models import Cotizacion, DetalleCotizacion
from .forms import CotizacionForm, DetalleCotizacionFormSet


@login_required
def lista_cotizaciones(request):
    cotizaciones = Cotizacion.objects.select_related(
        "cliente"
    ).order_by("-fecha_emision")

    busqueda = request.GET.get("q", "").strip()
    estado = request.GET.get("estado", "")

    if busqueda:
        cotizaciones = cotizaciones.filter(
            Q(numero__icontains=busqueda)
            | Q(cliente__nombre__icontains=busqueda)
            | Q(tipo_evento__icontains=busqueda)
        )

    if estado:
        cotizaciones = cotizaciones.filter(estado=estado)

    return render(request, "cotizaciones/lista.html", {
        "cotizaciones": cotizaciones,
        "busqueda": busqueda,
        "estado_seleccionado": estado,
    })


@login_required
def crear_cotizacion(request):
    instancia = Cotizacion()

    if request.method == "POST":
        formulario = CotizacionForm(request.POST)
        formset = DetalleCotizacionFormSet(
            request.POST,
            instance=instancia
        )

        formulario_valido = formulario.is_valid()
        detalles_validos = formset.is_valid()

        if formulario_valido and detalles_validos:
            with transaction.atomic():
                cotizacion = formulario.save(commit=False)
                cotizacion.estado = "PENDIENTE"
                cotizacion.save()

                formset.instance = cotizacion
                formset.save()

                cotizacion.recalcular_totales()

            messages.success(
                request,
                "La cotización se creó correctamente."
            )
            return redirect(
                "cotizaciones:detalle",
                pk=cotizacion.pk
            )

    else:
        formulario = CotizacionForm()
        formset = DetalleCotizacionFormSet(instance=instancia)

    productos_data = [
        {
            "id": producto.pk,
            "nombre": producto.nombre,
            "precio": str(producto.precio_unitario),
        }
        for producto in Producto.objects.all()
    ]

    return render(request, "cotizaciones/formulario.html", {
        "formulario": formulario,
        "formset": formset,
        "productos_data": productos_data,
        "titulo": "Nueva cotización",
    })


@login_required
def editar_cotizacion(request, pk):
    cotizacion = get_object_or_404(
        Cotizacion,
        pk=pk,
        estado="PENDIENTE"
    )

    if request.method == "POST":
        formulario = CotizacionForm(
            request.POST,
            instance=cotizacion
        )
        formset = DetalleCotizacionFormSet(
            request.POST,
            instance=cotizacion
        )

        formulario_valido = formulario.is_valid()
        detalles_validos = formset.is_valid()

        if formulario_valido and detalles_validos:
            with transaction.atomic():
                cotizacion = formulario.save()
                formset.save()
                cotizacion.recalcular_totales()

            messages.success(
                request,
                "La cotización se actualizó correctamente."
            )
            return redirect(
                "cotizaciones:detalle",
                pk=cotizacion.pk
            )

    else:
        formulario = CotizacionForm(instance=cotizacion)
        formset = DetalleCotizacionFormSet(instance=cotizacion)

    productos_data = [
        {
            "id": producto.pk,
            "nombre": producto.nombre,
            "precio": str(producto.precio_unitario),
        }
        for producto in Producto.objects.all()
    ]

    return render(request, "cotizaciones/formulario.html", {
        "formulario": formulario,
        "formset": formset,
        "productos_data": productos_data,
        "titulo": "Editar cotización",
        "cotizacion": cotizacion,
    })


@login_required
def detalle_cotizacion(request, pk):
    cotizacion = get_object_or_404(
        Cotizacion.objects.select_related("cliente"),
        pk=pk
    )

    detalles = DetalleCotizacion.objects.filter(
        cotizacion=cotizacion
    ).select_related("producto")

    return render(request, "cotizaciones/detalle.html", {
        "cotizacion": cotizacion,
        "detalles": detalles,
    })
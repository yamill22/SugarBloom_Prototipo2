
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models.deletion import ProtectedError
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods

from .models import Cliente
from .forms import ClienteForm


@login_required
def lista_clientes(request):
    busqueda = request.GET.get("q", "").strip()

    clientes = Cliente.objects.all()

    if busqueda:
        clientes = clientes.filter(
            Q(nombre__icontains=busqueda) |
            Q(rut__icontains=busqueda) |
            Q(telefono__icontains=busqueda) |
            Q(correo__icontains=busqueda)
        )

    contexto = {
        "clientes": clientes,
        "busqueda": busqueda,
        "total_clientes": clientes.count(),
    }

    return render(
        request,
        "clientes/lista.html",
        contexto
    )


@login_required
def crear_cliente(request):
    form = ClienteForm(request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Cliente registrado correctamente."
            )

            return redirect("clientes:lista")

    return render(
        request,
        "clientes/formulario.html",
        {
            "form": form,
            "titulo": "Registrar cliente",
            "accion": "Guardar cliente",
        }
    )


@login_required
def editar_cliente(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)

    form = ClienteForm(
        request.POST or None,
        instance=cliente
    )

    if request.method == "POST":
        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Información del cliente actualizada."
            )

            return redirect("clientes:lista")

    return render(
        request,
        "clientes/formulario.html",
        {
            "form": form,
            "titulo": "Editar cliente",
            "accion": "Guardar cambios",
            "cliente": cliente,
        }
    )


@login_required
@require_http_methods(["GET", "POST"])
def eliminar_cliente(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)

    if request.method == "POST":
        try:
            cliente.delete()

            messages.success(
                request,
                "Cliente eliminado correctamente."
            )

        except ProtectedError:
            messages.error(
                request,
                "No se puede eliminar este cliente porque "
                "tiene cotizaciones asociadas. Su historial "
                "debe conservarse."
            )

        return redirect("clientes:lista")

    return render(
        request,
        "clientes/confirmar_eliminacion.html",
        {"cliente": cliente}
    )

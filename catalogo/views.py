
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .models import Producto
from .forms import ProductoForm


@login_required
def lista_productos(request):

    busqueda = request.GET.get("q", "").strip()
    estado = request.GET.get("estado", "activos")

    productos = Producto.objects.all()

    if busqueda:
        productos = productos.filter(
            Q(nombre__icontains=busqueda) |
            Q(descripcion__icontains=busqueda)
        )

    if estado == "activos":
        productos = productos.filter(activo=True)

    elif estado == "inactivos":
        productos = productos.filter(activo=False)

    contexto = {
        "productos": productos,
        "busqueda": busqueda,
        "estado": estado,
        "total_productos": productos.count(),
    }

    return render(
        request,
        "catalogo/lista.html",
        contexto
    )


@login_required
def crear_producto(request):

    form = ProductoForm(request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Producto agregado correctamente."
            )

            return redirect("catalogo:lista")

    return render(
        request,
        "catalogo/formulario.html",
        {
            "form": form,
            "titulo": "Agregar producto",
            "accion": "Guardar producto",
        }
    )


@login_required
def editar_producto(request, pk):

    producto = get_object_or_404(Producto, pk=pk)

    form = ProductoForm(
        request.POST or None,
        instance=producto
    )

    if request.method == "POST":
        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Producto actualizado correctamente."
            )

            return redirect("catalogo:lista")

    return render(
        request,
        "catalogo/formulario.html",
        {
            "form": form,
            "titulo": "Editar producto",
            "accion": "Guardar cambios",
            "producto": producto,
        }
    )


@login_required
@require_POST
def cambiar_estado_producto(request, pk):

    producto = get_object_or_404(Producto, pk=pk)

    producto.activo = not producto.activo
    producto.save(update_fields=["activo", "actualizado_en"])

    messages.success(
        request,
        f"El producto fue {'activado' if producto.activo else 'desactivado'} correctamente."
    )

    return redirect("catalogo:lista")


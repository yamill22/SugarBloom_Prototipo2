
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from clientes.models import Cliente
from catalogo.models import Producto
from cotizaciones.models import Cotizacion


@login_required
def dashboard(request):

    contexto = {
        "clientes_total": Cliente.objects.count(),

        "productos_activos": Producto.objects.filter(
            activo=True
        ).count(),

        "cotizaciones_total": Cotizacion.objects.count(),

        "cotizaciones_pendientes": Cotizacion.objects.filter(
            estado="PENDIENTE"
        ).count(),

        "ultimas_cotizaciones": (
            Cotizacion.objects
            .select_related("cliente")
            .order_by("-creado_en")[:5]
        ),
    }

    return render(
        request,
        "core/dashboard.html",
        contexto
    )

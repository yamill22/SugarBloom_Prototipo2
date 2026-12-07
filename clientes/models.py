from django.db import models



class Cliente(models.Model):

    TIPO_CLIENTE = [
        ("PARTICULAR", "Particular"),
        ("EMPRESA", "Empresa"),
    ]

    nombre = models.CharField(max_length=120)
    rut = models.CharField(max_length=12, blank=True)
    telefono = models.CharField(max_length=20, blank=True)
    correo = models.EmailField(blank=True)
    tipo_cliente = models.CharField(
        max_length=12,
        choices=TIPO_CLIENTE,
        default="PARTICULAR"
    )
    observaciones = models.TextField(blank=True)

    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"
        ordering = ["nombre"]


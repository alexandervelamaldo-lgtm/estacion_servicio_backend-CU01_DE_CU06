from decimal import Decimal

from django.conf import settings
from django.db import models


CATALOGO_COMBUSTIBLES = {
    'gasolina_especial': {
        'nombre': 'Gasolina Especial',
        'precio_unitario': Decimal('3.74'),
        'unidad': 'LT',
    },
    'gasolina_premium_plus': {
        'nombre': 'Gasolina Premium Plus',
        'precio_unitario': Decimal('4.79'),
        'unidad': 'LT',
    },
    'diesel_oil': {
        'nombre': 'Diésel Oil',
        'precio_unitario': Decimal('3.72'),
        'unidad': 'LT',
    },
    'gnv': {
        'nombre': 'GNV',
        'precio_unitario': Decimal('1.66'),
        'unidad': 'M3',
    },
}


def obtener_catalogo_combustibles():
    return [
        {
            'codigo': codigo,
            'nombre': detalle['nombre'],
            'precio_unitario': detalle['precio_unitario'],
            'unidad': detalle['unidad'],
        }
        for codigo, detalle in CATALOGO_COMBUSTIBLES.items()
    ]


class Compra(models.Model):
    class TipoCombustible(models.TextChoices):
        GASOLINA_ESPECIAL = 'gasolina_especial', 'Gasolina Especial'
        GASOLINA_PREMIUM_PLUS = 'gasolina_premium_plus', 'Gasolina Premium Plus'
        DIESEL_OIL = 'diesel_oil', 'Diésel Oil'
        GNV = 'gnv', 'GNV'

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='compras'
    )
    tipo_combustible = models.CharField(max_length=40, choices=TipoCombustible.choices)
    cantidad = models.DecimalField(max_digits=10, decimal_places=2)
    unidad = models.CharField(max_length=10)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=12, decimal_places=2)
    observacion = models.TextField(blank=True, null=True)
    fecha_hora = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'compras'
        verbose_name = 'Compra'
        verbose_name_plural = 'Compras'
        ordering = ['-fecha_hora']

    def __str__(self):
        return f'{self.get_tipo_combustible_display()} - {self.usuario.email}'

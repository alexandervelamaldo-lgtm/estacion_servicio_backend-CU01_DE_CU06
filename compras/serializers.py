from decimal import Decimal, ROUND_HALF_UP

from rest_framework import serializers

from .models import CATALOGO_COMBUSTIBLES, Compra


class CompraSerializer(serializers.ModelSerializer):
    usuario_nombre = serializers.CharField(source='usuario.nombre', read_only=True)
    usuario_email = serializers.EmailField(source='usuario.email', read_only=True)
    combustible_detalle = serializers.SerializerMethodField()

    class Meta:
        model = Compra
        fields = [
            'id',
            'usuario',
            'usuario_nombre',
            'usuario_email',
            'tipo_combustible',
            'cantidad',
            'unidad',
            'precio_unitario',
            'total',
            'observacion',
            'fecha_hora',
            'combustible_detalle',
        ]
        read_only_fields = [
            'id',
            'usuario',
            'usuario_nombre',
            'usuario_email',
            'unidad',
            'precio_unitario',
            'total',
            'fecha_hora',
            'combustible_detalle',
        ]

    def get_combustible_detalle(self, obj):
        detalle = CATALOGO_COMBUSTIBLES.get(obj.tipo_combustible, {})
        return {
            'codigo': obj.tipo_combustible,
            'nombre': detalle.get('nombre', obj.get_tipo_combustible_display()),
            'unidad': obj.unidad,
            'precio_unitario': obj.precio_unitario,
        }

    def validate_tipo_combustible(self, value):
        if value not in CATALOGO_COMBUSTIBLES:
            raise serializers.ValidationError('Seleccione un tipo de combustible válido.')
        return value

    def validate_cantidad(self, value):
        if value <= 0:
            raise serializers.ValidationError('La cantidad debe ser mayor a cero.')
        return value

    def create(self, validated_data):
        request = self.context['request']
        detalle = CATALOGO_COMBUSTIBLES[validated_data['tipo_combustible']]
        cantidad = validated_data['cantidad']
        precio_unitario = detalle['precio_unitario']
        total = (cantidad * precio_unitario).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

        return Compra.objects.create(
            usuario=request.user,
            unidad=detalle['unidad'],
            precio_unitario=precio_unitario,
            total=total,
            **validated_data,
        )

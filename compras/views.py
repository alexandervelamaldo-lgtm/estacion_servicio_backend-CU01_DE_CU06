from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from seguridad.models import Bitacora

from .models import Compra, obtener_catalogo_combustibles
from .serializers import CompraSerializer


class CompraViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, viewsets.GenericViewSet):
    serializer_class = CompraSerializer
    permission_classes = [IsAuthenticated]
    queryset = Compra.objects.select_related('usuario')

    def get_permissions(self):
        if self.action == 'catalogo':
            return [AllowAny()]
        return super().get_permissions()

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user

        if not user.is_authenticated:
            return queryset.none()

        if user.is_superuser:
            return queryset

        return queryset.filter(usuario=user)

    @action(detail=False, methods=['get'], permission_classes=[AllowAny])
    def catalogo(self, request):
        return Response(obtener_catalogo_combustibles())

    def perform_create(self, serializer):
        compra = serializer.save()
        request = self.request
        Bitacora.objects.create(
            usuario=request.user,
            usuario_email=request.user.email,
            usuario_nombre=request.user.nombre,
            accion='CREAR',
            estado='EXITO',
            ip_address=getattr(request, 'ip_address', None),
            user_agent=getattr(request, 'user_agent', '')[:500]
        )
        return compra

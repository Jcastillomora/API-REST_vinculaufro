from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import viewsets
from rest_framework.authentication import TokenAuthentication
from rest_framework.exceptions import NotFound
from rest_framework.generics import RetrieveAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Academico, Proyectos, Publicaciones
from .serializer import (AcademicoResponseSerializer, AcademicoSerializer,
                         ProyectosSerializer, PublicacionesSerializer)

# La API es de solo lectura: los datos se cargan desde el admin
# (importación CSV/Excel). Los consumidores externos solo leen.

FILTROS_FECHA = {'fecha_actualizacion': ['gte', 'lte']}


class AcademicoDetailView(RetrieveAPIView):
    """Detalle de un académico buscado por email."""
    queryset = Academico.objects.all()
    serializer_class = AcademicoSerializer
    lookup_field = 'email'

    def get_object(self):
        # email no es único en el modelo: si hay duplicados se toma el primero
        # en vez de fallar con MultipleObjectsReturned (500).
        academico = (self.get_queryset()
                     .filter(email=self.kwargs['email'])
                     .order_by('identificador').first())
        if academico is None:
            raise NotFound('No se encontró ningún académico con ese email.')
        self.check_object_permissions(self.request, academico)
        return academico


@extend_schema(
    parameters=[
        OpenApiParameter(
            'email', OpenApiTypes.STR,
            description='Si se indica, devuelve un único objeto (sin el campo email) o 404.',
        ),
    ],
)
class AcademicoView(viewsets.ReadOnlyModelViewSet):
    queryset = Academico.objects.all().order_by('identificador')
    serializer_class = AcademicoSerializer
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def list(self, request, *args, **kwargs):
        email = request.query_params.get('email')

        # Comportamiento histórico: con ?email= se responde un solo objeto,
        # sin el campo email. Se mantiene por compatibilidad con los consumidores.
        if email:
            academico = self.get_queryset().filter(email=email).first()
            if academico:
                return Response(AcademicoResponseSerializer(academico).data)
            return Response(
                {"detail": "No se encontró ningún académico con ese email."},
                status=404,
            )

        return super().list(request, *args, **kwargs)


class PublicacionesView(viewsets.ReadOnlyModelViewSet):
    queryset = Publicaciones.objects.all().order_by('identificador_publicacion')
    serializer_class = PublicacionesSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = FILTROS_FECHA
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)


class ProyectosView(viewsets.ReadOnlyModelViewSet):
    queryset = Proyectos.objects.all().order_by('identificador_interno')
    serializer_class = ProyectosSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = FILTROS_FECHA
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

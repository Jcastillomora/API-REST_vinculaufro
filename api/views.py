
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.generics import RetrieveAPIView
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import IsAuthenticated

from .models import Academico, Proyectos, Publicaciones
from .serializer import (AcademicoResponseSerializer, AcademicoSerializer,
                         ProyectosSerializer, PublicacionesSerializer)

# Create your views here.

class GenerateTokenView(APIView):
    def post(self, request, *args, **kwargs):
        token, created = Token.objects.get_or_create(user=None)  
        return Response({'token': token.key}, status=status.HTTP_201_CREATED)


class AcademicoDetailView(RetrieveAPIView):
    queryset = Academico.objects.all()
    serializer_class = AcademicoSerializer
    lookup_field = 'email' 
    

class AcademicoView(viewsets.ModelViewSet):
    queryset = Academico.objects.all()
    serializer_class = AcademicoSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = {'email': ['exact']}
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        email = self.request.query_params.get('email')

        if email:
            academico = queryset.filter(email=email).first()
            if academico:
                serializer = AcademicoResponseSerializer(academico)
                return Response(serializer.data)
            else:
                return Response({"detail": "No se encontró ningún académico con ese email."}, status=404)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

class PublicacionesView(viewsets.ModelViewSet):
    queryset = Publicaciones.objects.all()
    serializer_class = PublicacionesSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = {
        'fecha_actualizacion': ['gte', 'lte']  
    }
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        queryset = super().get_queryset()

        desde = self.request.query_params.get('fecha_actualizacion__gte')
        hasta = self.request.query_params.get('fecha_actualizacion__lte')

        if desde:
            queryset = queryset.filter(fecha_actualizacion__gte=desde)

        if hasta:
            queryset = queryset.filter(fecha_actualizacion__lte=hasta)

        return queryset

    def list(self, request):
        queryset = self.get_queryset()

        serializer = PublicacionesSerializer(queryset, many=True)
        return Response(serializer.data)

class ProyectosView(viewsets.ModelViewSet):
    queryset = Proyectos.objects.all()
    serializer_class = ProyectosSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = {
        'fecha_actualizacion': ['gte', 'lte']  
    }
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        queryset = super().get_queryset()

        desde = self.request.query_params.get('fecha_actualizacion__gte')
        hasta = self.request.query_params.get('fecha_actualizacion__lte')

        if desde:
            queryset = queryset.filter(fecha_actualizacion__gte=desde)

        if hasta:
            queryset = queryset.filter(fecha_actualizacion__lte=hasta)

        return queryset

    def list(self, request):
        queryset = self.get_queryset()

        serializer = ProyectosSerializer(queryset, many=True)
        return Response(serializer.data)
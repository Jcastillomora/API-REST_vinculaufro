from rest_framework import serializers

from .models import Academico, Proyectos, Publicaciones


class AcademicoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Academico
        fields = '__all__'

class AcademicoResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Academico
        exclude = ('email',)


class PublicacionesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Publicaciones
        fields = '__all__'

class ProyectosSerializer(serializers.ModelSerializer):
    class Meta:
        model = Proyectos
        fields = '__all__'
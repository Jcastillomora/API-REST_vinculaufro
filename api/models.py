from django.db import models

# Create your models here.
class Academico(models.Model):

    TIPO_IDENTIFICADOR_CHOICES = [
        ('RUT', 'RUT'), 
        ('pasaporte', 'pasaporte')
        ]
    
    GENERO_CHOICES = [
        ('M', 'Masculino'),
        ('F', 'Femenino'),
        ]

    identificador = models.CharField(max_length=10, primary_key=True, verbose_name='identificador')
    tipo_identificador = models.CharField(max_length=9, choices=TIPO_IDENTIFICADOR_CHOICES, default='RUT', verbose_name='tipo de identificador')
    email = models.CharField(max_length=50, verbose_name='email')
    identificador_interno = models.CharField(max_length=8, verbose_name='identificador interno')
    nombres = models.CharField(max_length=50, verbose_name='nombres')
    apellido_paterno = models.CharField(max_length=50, verbose_name='apellido paterno')
    apellido_materno = models.CharField(max_length=50, null=True, verbose_name='apellido materno')
    ano_nacimiento = models.IntegerField(verbose_name='año de nacimiento', null=True)
    genero = models.CharField(max_length=1, null=True, choices=GENERO_CHOICES, verbose_name='género')
    cargo = models.CharField(max_length=50, null=True, verbose_name='cargo')
    vigencia = models.BooleanField(verbose_name='vigencia')
    fecha_actualizacion = models.DateField(verbose_name='fecha de actualización')
    
class Publicaciones(models.Model):
    identificador_publicacion = models.CharField(max_length=20, primary_key=True, verbose_name='identificador publicación')    
    identificadores_internos_autores = models.CharField(max_length=500, verbose_name='identificadores internos autores')
    titulo = models.CharField(max_length=200, verbose_name='título')
    abstract = models.CharField(max_length=1000, null=True, verbose_name='abstract')
    keywords = models.CharField(max_length=200, verbose_name='keywords')
    autores = models.CharField(max_length=200, verbose_name='autores')
    doi = models.CharField(max_length=50, null=True, verbose_name='doi')
    año_publicacion = models.IntegerField(verbose_name='año de publicación')
    fecha_actualizacion = models.DateField(verbose_name='fecha de actualización')

class Proyectos(models.Model):
    identificador_interno = models.CharField(max_length=8, primary_key=True, verbose_name='identificador interno')
    identificador_interno_autores = models.CharField(max_length=500, verbose_name='identificador interno autores')
    titulo = models.CharField(max_length=200, verbose_name='título')
    abstract = models.CharField(max_length=500, null=True, verbose_name='abstract')
    keywords = models.CharField(max_length=200, verbose_name='keywords')
    tipo_proyecto = models.CharField(max_length=50, verbose_name='tipo de proyecto')
    año_inicio = models.IntegerField(verbose_name='año de inicio')
    fecha_actualizacion = models.DateField(verbose_name='fecha de actualización')
from django.contrib import admin

from .models import Academico, Proyectos, Publicaciones

# Register your models here.

class AcademicoAdmin(admin.ModelAdmin):
    list_display = ('identificador', 'tipo_identificador', 'identificador_interno', 'nombres', 'apellido_paterno', 'apellido_materno', 'ano_nacimiento', 'genero', 'cargo', 'vigencia', 'fecha_actualizacion')

class ProyectosAdmin(admin.ModelAdmin):
    list_display = ('identificador_interno', 'identificador_interno_autores', 'titulo', 'keywords', 'tipo_proyecto', 'año_inicio', 'fecha_actualizacion')

class PublicacionesAdmin(admin.ModelAdmin):
    list_display = ('identificador_publicacion', 'identificadores_internos_autores', 'titulo', 'keywords', 'autores', 'doi', 'año_publicacion', 'fecha_actualizacion')


admin.site.register(Academico, AcademicoAdmin)
admin.site.register(Publicaciones, PublicacionesAdmin)
admin.site.register(Proyectos, ProyectosAdmin)

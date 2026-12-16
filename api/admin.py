from django.contrib import admin
from import_export.admin import ImportExportModelAdmin
from .models import Academico, Proyectos, Publicaciones
from .resource import AcademicoResource, PublicacionesResource, ProyectosResource

# Register your models here.

class AcademicoAdmin(ImportExportModelAdmin, admin.ModelAdmin):
    list_display = ('identificador', 'tipo_identificador', 'identificador_interno', 'nombres', 'apellido_paterno', 'apellido_materno', 'ano_nacimiento', 'genero', 'cargo', 'vigencia', 'fecha_actualizacion')
    list_filter = ('email','nombres')
    resource_class = AcademicoResource

class ProyectosAdmin(ImportExportModelAdmin, admin.ModelAdmin):
    list_display = ('identificador_interno', 'identificador_interno_autores', 'titulo', 'keywords', 'tipo_proyecto', 'año_inicio', 'fecha_actualizacion')
    resource_class = ProyectosResource

class PublicacionesAdmin(ImportExportModelAdmin, admin.ModelAdmin):
    list_display = ('identificador_publicacion', 'identificadores_internos_autores', 'titulo', 'keywords', 'autores', 'doi', 'año_publicacion', 'fecha_actualizacion')
    resource_class = PublicacionesResource


admin.site.register(Academico, AcademicoAdmin)
admin.site.register(Publicaciones, PublicacionesAdmin)
admin.site.register(Proyectos, ProyectosAdmin)

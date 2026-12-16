from import_export import resources, fields
from .models import Academico, Publicaciones, Proyectos

class AcademicoResource(resources.ModelResource):
    class Meta:
        model = Academico
        skip_unchanged = True
        report_skipped = True
        import_id_fields = ('identificador',)

class PublicacionesResource(resources.ModelResource):
    class Meta:
        model = Publicaciones
        import_id_fields = ('identificador_publicacion',)


class ProyectosResource(resources.ModelResource):
    class Meta:
        model = Proyectos
        import_id_fields = ('identificador_interno',)

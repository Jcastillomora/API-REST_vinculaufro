from django.urls import include, path
from rest_framework import routers
from rest_framework.routers import DefaultRouter
from .views import (AcademicoDetailView, AcademicoView,
                    ProyectosView, PublicacionesView)

router = routers.DefaultRouter()
router.register(r'academicos', AcademicoView)
router.register(r'publicaciones', PublicacionesView)
router.register(r'proyectos', ProyectosView, basename='proyectos')


urlpatterns = [
    path('', include(router.urls)),
    path('academico/<str:email>/', AcademicoDetailView.as_view(), name='academico-detail')
]

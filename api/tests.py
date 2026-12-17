from datetime import date

from django.contrib.auth.models import User
from django.core.cache import cache
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from .models import Academico, Proyectos, Publicaciones


class BaseAPITest(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.usuario = User.objects.create_user('consumidor', password='clave-segura-123')
        cls.token = Token.objects.create(user=cls.usuario)

        cls.academico = Academico.objects.create(
            identificador='11111111-1', email='ana@ufro.cl', identificador_interno='A001',
            nombres='Ana', apellido_paterno='Pérez', vigencia=True,
            fecha_actualizacion=date(2026, 1, 10),
        )
        Publicaciones.objects.create(
            identificador_publicacion='P1', identificadores_internos_autores='A001,A002,A003',
            titulo='Antigua', keywords='k', autores='Ana; Juan; Rosa', año_publicacion=2020,
            fecha_actualizacion=date(2025, 6, 1),
        )
        Publicaciones.objects.create(
            identificador_publicacion='P2', identificadores_internos_autores='A001',
            titulo='Reciente', keywords='k', autores='Ana', año_publicacion=2026,
            fecha_actualizacion=date(2026, 3, 1),
        )
        Proyectos.objects.create(
            identificador_interno='PR1', identificador_interno_autores='A001',
            titulo='Proyecto', keywords='k', tipo_proyecto='Fondecyt', año_inicio=2024,
            fecha_actualizacion=date(2026, 2, 1),
        )

    def setUp(self):
        cache.clear()  # reinicia los contadores de throttling
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')


class AutenticacionTests(BaseAPITest):
    def test_sin_token_responde_401(self):
        self.client.credentials()
        for url in ('/api/v1/academicos/', '/api/v1/publicaciones/',
                    '/api/v1/proyectos/', '/api/v1/academico/ana@ufro.cl/'):
            with self.subTest(url=url):
                self.assertIn(self.client.get(url).status_code, (401, 403))

    def test_obtener_token(self):
        self.client.credentials()
        r = self.client.post('/api-token-auth/',
                             {'username': 'consumidor', 'password': 'clave-segura-123'})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data['token'], self.token.key)

    def test_docs_requieren_autenticacion(self):
        self.client.credentials()
        self.assertIn(self.client.get('/api/schema/').status_code, (401, 403))

    def test_schema_con_token(self):
        self.assertEqual(self.client.get('/api/schema/').status_code, 200)


class SoloLecturaTests(BaseAPITest):
    def test_escritura_no_permitida(self):
        casos = [
            ('post', '/api/v1/academicos/'),
            ('put', '/api/v1/academicos/11111111-1/'),
            ('patch', '/api/v1/academicos/11111111-1/'),
            ('delete', '/api/v1/academicos/11111111-1/'),
            ('post', '/api/v1/publicaciones/'),
            ('delete', '/api/v1/publicaciones/P1/'),
            ('post', '/api/v1/proyectos/'),
            ('delete', '/api/v1/proyectos/PR1/'),
        ]
        for metodo, url in casos:
            with self.subTest(metodo=metodo, url=url):
                r = getattr(self.client, metodo)(url, {}, format='json')
                self.assertEqual(r.status_code, 405)
        self.assertTrue(Academico.objects.filter(pk='11111111-1').exists())
        self.assertEqual(Publicaciones.objects.count(), 2)


class AcademicoTests(BaseAPITest):
    def test_listado(self):
        r = self.client.get('/api/v1/academicos/')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.data), 1)

    def test_filtro_email_devuelve_objeto_sin_email(self):
        r = self.client.get('/api/v1/academicos/', {'email': 'ana@ufro.cl'})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data['identificador'], '11111111-1')
        self.assertNotIn('email', r.data)

    def test_filtro_email_inexistente_404(self):
        r = self.client.get('/api/v1/academicos/', {'email': 'nadie@ufro.cl'})
        self.assertEqual(r.status_code, 404)

    def test_detalle_por_email(self):
        # Antes devolvía 500 por DEFAULT_FILTER_BACKENDS mal definido.
        r = self.client.get('/api/v1/academico/ana@ufro.cl/')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data['email'], 'ana@ufro.cl')

    def test_detalle_por_email_inexistente_404(self):
        r = self.client.get('/api/v1/academico/nadie@ufro.cl/')
        self.assertEqual(r.status_code, 404)

    def test_detalle_por_email_duplicado_no_falla(self):
        Academico.objects.create(
            identificador='22222222-2', email='ana@ufro.cl', identificador_interno='A009',
            nombres='Ana', apellido_paterno='Otra', vigencia=False,
            fecha_actualizacion=date(2026, 1, 10),
        )
        r = self.client.get('/api/v1/academico/ana@ufro.cl/')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data['identificador'], '11111111-1')


class FiltrosFechaTests(BaseAPITest):
    def test_listado_sin_filtro_es_lista(self):
        r = self.client.get('/api/v1/publicaciones/')
        self.assertEqual(r.status_code, 200)
        self.assertIsInstance(r.data, list)
        self.assertEqual(len(r.data), 2)

    def test_filtro_gte(self):
        r = self.client.get('/api/v1/publicaciones/', {'fecha_actualizacion__gte': '2026-01-01'})
        self.assertEqual([p['identificador_publicacion'] for p in r.data], ['P2'])

    def test_filtro_lte(self):
        r = self.client.get('/api/v1/publicaciones/', {'fecha_actualizacion__lte': '2026-01-01'})
        self.assertEqual([p['identificador_publicacion'] for p in r.data], ['P1'])

    def test_filtro_proyectos(self):
        r = self.client.get('/api/v1/proyectos/', {'fecha_actualizacion__gte': '2026-03-01'})
        self.assertEqual(r.data, [])

    def test_fecha_invalida_responde_400(self):
        # Antes devolvía 500 (ValidationError sin capturar).
        for url in ('/api/v1/publicaciones/', '/api/v1/proyectos/'):
            with self.subTest(url=url):
                r = self.client.get(url, {'fecha_actualizacion__gte': 'no-es-fecha'})
                self.assertEqual(r.status_code, 400)


class PaginacionTests(BaseAPITest):
    def test_paginacion_opcional_con_limit(self):
        r = self.client.get('/api/v1/publicaciones/', {'limit': 1})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data['count'], 2)
        self.assertEqual(len(r.data['results']), 1)
        self.assertIsNotNone(r.data['next'])

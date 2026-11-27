import json
from django.test import TestCase, Client
from django.contrib.auth.hashers import make_password
from .models import Usuario, Proyecto, Contacto, Tool, Categoria


class LoginApiTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = Usuario.objects.create(
            correo="admin@ejemplo.com",
            contrasena=make_password("secreto123")
        )

    def test_health_check(self):
        response = self.client.get('/api/health/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['status'], 'ok')

    def test_login_exitoso(self):
        response = self.client.post(
            '/login/',
            data=json.dumps({
                'correo': 'admin@ejemplo.com',
                'contrasena': 'secreto123'
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertIn('token', data)
        self.assertEqual(data['user']['correo'], 'admin@ejemplo.com')

    def test_login_credenciales_incorrectas(self):
        response = self.client.post(
            '/login/',
            data=json.dumps({
                'correo': 'admin@ejemplo.com',
                'contrasena': 'clave_erronea'
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 401)
        data = response.json()
        self.assertFalse(data['success'])
        self.assertIn('Credenciales incorrectas', data['error'])

    def test_login_campos_incompletos(self):
        response = self.client.post(
            '/login/',
            data=json.dumps({
                'correo': ''
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertFalse(data['success'])


class CrudApiTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = Usuario.objects.create(
            correo="admin@ejemplo.com",
            contrasena=make_password("secreto123")
        )
        login_res = self.client.post(
            '/api/login/',
            data=json.dumps({'correo': 'admin@ejemplo.com', 'contrasena': 'secreto123'}),
            content_type='application/json'
        )
        self.token = login_res.json()['token']
        self.auth_headers = {'HTTP_AUTHORIZATION': f'Bearer {self.token}'}

    def test_proyecto_long_text_insert_and_update(self):
        """Verifica que descripcion y reto > 255 caracteres (caso SoftVar de logs_app.txt) no generen DataError 500."""
        long_desc = (
            "SoftVar es un sistema web integral diseñado para la gestión automatizada del control de asistencia "
            "y la liquidación de nómina, enfocado en las PyMES colombianas. La plataforma centraliza la "
            "administración de recursos humanos mediante la integración de tecnologías avanzadas como el "
            "reconocimiento facial biométrico y la validación geográfica por GPS, garantizando registros precisos. "
            "Además, automatiza el cálculo de nómina en estricto cumplimiento con el Código Sustantivo del Trabajo "
            "(CST) de Colombia, permitiendo la generación masiva de desprendibles en PDF y la exportación de "
            "archivos ACH para pagos bancarios, todo bajo una interfaz moderna y un panel de reportes interactivo."
        )
        long_reto = (
            "El principal reto que resuelve SoftVar es la ineficiencia, el fraude (como la suplantación) y los "
            "errores humanos en el control de asistencia y el procesamiento de nómina dentro de las PyMES. "
            "Tradicionalmente, estos procesos son manuales, consumen mucho tiempo y son propensos a inexactitudes "
            "legales. El desafío consistía en crear una solución tecnológica accesible y segura que eliminara el "
            "robo de tiempo mediante biometría y geolocalización, y que al mismo tiempo simplificara la compleja "
            "carga administrativa y legal que implica liquidar la nómina colombiana."
        )
        create_res = self.client.post(
            '/api/proyectos/',
            data=json.dumps({
                'nombre': 'Softvar',
                'descripcion': long_desc,
                'herramientas': ['Python', 'Django', 'Vue 3'],
                'demo': 'https://softvar.adsoproject.dev/',
                'github': 'https://github.com/Patrick750/softvar.git',
                'estado': True,
                'reto': long_reto,
            }),
            content_type='application/json',
            **self.auth_headers
        )
        self.assertEqual(create_res.status_code, 201)
        pid = create_res.json()['id']

        update_res = self.client.put(
            f'/api/proyectos/{pid}/',
            data=json.dumps({
                'nombre': 'Softvar Updated',
                'descripcion': long_desc + " Texto adicional.",
                'reto': long_reto + " Reto adicional.",
                'herramientas': ['Python', 'PostgreSQL'],
                'estado': False,
            }),
            content_type='application/json',
            **self.auth_headers
        )
        self.assertEqual(update_res.status_code, 200)
        p = Proyecto.objects.get(pk=pid)
        self.assertTrue(len(p.descripcion) > 600)
        self.assertTrue(len(p.reto) > 550)

    def test_proyecto_invalid_payload_returns_400(self):
        res_non_dict = self.client.post(
            '/api/proyectos/',
            data=json.dumps(['invalido']),
            content_type='application/json',
            **self.auth_headers
        )
        self.assertEqual(res_non_dict.status_code, 400)

        res_long_name = self.client.post(
            '/api/proyectos/',
            data=json.dumps({'nombre': 'A' * 300}),
            content_type='application/json',
            **self.auth_headers
        )
        self.assertEqual(res_long_name.status_code, 400)

    def test_tools_long_herramientas_and_progreso_validation(self):
        cat = Categoria.objects.create(nombre='Backend & APIs')
        long_chips = ', '.join([f'Tech_{i}' for i in range(60)])
        res = self.client.post(
            '/api/tools/',
            data=json.dumps({
                'area': 'Arquitectura Backend',
                'herramientas': long_chips,
                'id_categorias': cat.id,
                'progreso': 85,
            }),
            content_type='application/json',
            **self.auth_headers
        )
        self.assertEqual(res.status_code, 201)
        self.assertTrue(len(res.json()['herramientas']) > 300)

        bad_prog = self.client.post(
            '/api/tools/',
            data=json.dumps({
                'area': 'Invalid',
                'herramientas': 'Python',
                'progreso': 150,
            }),
            content_type='application/json',
            **self.auth_headers
        )
        self.assertEqual(bad_prog.status_code, 400)

    def test_logout_blacklists_token(self):
        logout_res = self.client.post('/api/logout/', **self.auth_headers)
        self.assertEqual(logout_res.status_code, 200)

        protected_res = self.client.post(
            '/api/categorias/',
            data=json.dumps({'nombre': 'Nueva'}),
            content_type='application/json',
            **self.auth_headers
        )
        self.assertEqual(protected_res.status_code, 401)



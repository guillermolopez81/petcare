import os
from datetime import timedelta
from unittest import mock

from django.contrib.auth.models import User
from django.core import mail
from django.core.management import CommandError, call_command
from django.test import TestCase
from django.utils import timezone

from .models import Mascota, Perfil, Registro, Reserva, Servicio

CLAVE = 'Prueba12345*'


class PetCareTest(TestCase):
    def setUp(self):
        self.dueno = User.objects.create_user('laura', 'laura@example.com', CLAVE)
        self.vet = User.objects.create_user('vet', 'vet@example.com', CLAVE)
        Perfil.objects.create(usuario=self.dueno, rol='dueno')
        Perfil.objects.create(usuario=self.vet, rol='proveedor')
        self.mascota = Mascota.objects.create(dueno=self.dueno, nombre='Toby', tipo='Perro', edad=3)
        self.servicio = Servicio.objects.create(
            proveedor=self.vet, nombre='Vacunacion', descripcion='Vacunas', horario='8 a 5', precio=50000)

    def crear_reserva(self, estado='Pendiente'):
        return Reserva.objects.create(mascota=self.mascota, servicio=self.servicio, estado=estado,
                                      fecha=timezone.now() + timedelta(hours=5))

    def test_registro_de_usuario(self):
        self.client.post('/registro/', {'username': 'nuevo', 'email': 'n@example.com',
                                        'password1': CLAVE, 'password2': CLAVE, 'rol': 'dueno'})
        self.assertTrue(Perfil.objects.filter(usuario__username='nuevo').exists())

    def test_paginas_del_dueno(self):
        self.client.login(username='laura', password=CLAVE)
        for url in ['/', '/mascotas/', '/servicios/?buscar=vac', '/reservas/',
                    f'/servicios/{self.servicio.id}/', f'/mascotas/{self.mascota.id}/historia/']:
            self.assertEqual(self.client.get(url).status_code, 200, url)
        respuesta = self.client.get('/solicitudes/')
        self.assertContains(respuesta, 'No tienes acceso', status_code=403)

    def test_registrar_mascota_reservar_y_cancelar(self):
        manana = timezone.localtime() + timedelta(days=1)
        self.client.login(username='laura', password=CLAVE)
        self.client.post('/mascotas/', {'nombre': 'Mia', 'tipo': 'Gato', 'edad': 2})
        self.client.post(f'/servicios/{self.servicio.id}/',
                         {'mascota': self.mascota.id, 'fecha': manana.strftime('%Y-%m-%dT%H:%M')})
        reserva = Reserva.objects.get()
        self.client.post(f'/reservas/{reserva.id}/cancelar/')
        reserva.refresh_from_db()
        self.assertEqual(reserva.estado, 'Cancelada')
        self.assertEqual(Mascota.objects.count(), 2)

    def test_no_deja_reservar_en_fecha_pasada(self):
        self.client.login(username='laura', password=CLAVE)
        respuesta = self.client.post(f'/servicios/{self.servicio.id}/',
                                     {'mascota': self.mascota.id, 'fecha': '2020-01-10T10:00'})
        self.assertContains(respuesta, 'La fecha de la cita debe ser futura.')
        self.assertEqual(Reserva.objects.count(), 0)

    def test_proveedor_acepta_y_agrega_vacuna(self):
        reserva = self.crear_reserva()
        self.client.login(username='vet', password=CLAVE)
        self.assertContains(self.client.get('/'), 'Solicitudes pendientes')
        self.assertEqual(self.client.get('/solicitudes/').status_code, 200)
        self.client.post(f'/solicitudes/{reserva.id}/responder/', {'accion': 'aceptar'})
        self.client.post(f'/mascotas/{self.mascota.id}/historia/',
                         {'tipo': 'Vacuna', 'nombre': 'Rabia', 'fecha': '2026-12-01'})
        reserva.refresh_from_db()
        self.assertEqual(reserva.estado, 'Aceptada')
        self.assertEqual(Registro.objects.count(), 1)

    def test_proveedor_rechaza_y_crea_servicio(self):
        reserva = self.crear_reserva()
        self.client.login(username='vet', password=CLAVE)
        self.client.post(f'/solicitudes/{reserva.id}/responder/',
                         {'accion': 'rechazar', 'motivo': 'Sin cupo'})
        self.client.post('/mis-servicios/', {'nombre': 'Baño', 'descripcion': 'Baño',
                                             'horario': '9 a 4', 'precio': 30000})
        reserva.refresh_from_db()
        self.assertEqual(reserva.estado, 'Rechazada')
        self.assertEqual(Servicio.objects.count(), 2)

    def test_otro_usuario_no_ve_la_historia(self):
        User.objects.create_user('otro', password=CLAVE)
        self.client.login(username='otro', password=CLAVE)
        respuesta = self.client.get(f'/mascotas/{self.mascota.id}/historia/')
        self.assertEqual(respuesta.status_code, 403)

    def test_recordatorio(self):
        self.crear_reserva('Aceptada')
        self.crear_reserva('Cancelada')
        call_command('recordatorios')
        call_command('recordatorios')
        self.assertEqual(len(mail.outbox), 1)

    def test_crear_usuarios_demo(self):
        call_command('crear_usuarios_demo')
        call_command('crear_usuarios_demo')  # la segunda vez no los duplica
        self.assertEqual(User.objects.filter(username__in=['actividad3@yo.com', 'admin@yao.com']).count(), 2)
        self.assertTrue(User.objects.get(username='admin@yao.com').is_superuser)
        self.assertTrue(self.client.login(username='actividad3@yo.com', password='Usuario2026*'))

    def test_clave_admin_en_servidor(self):
        with mock.patch.dict('os.environ', {'DJANGO_DEBUG': '0', 'PETCARE_CLAVE_ADMIN': 'OtraClave2026*'}):
            call_command('crear_usuarios_demo')
        self.assertTrue(self.client.login(username='admin@yao.com', password='OtraClave2026*'))
        self.assertFalse(self.client.login(username='admin@yao.com', password='Admin2026*'))
        with mock.patch.dict('os.environ', {'DJANGO_DEBUG': '0'}):
            os.environ.pop('PETCARE_CLAVE_ADMIN', None)
            with self.assertRaises(CommandError):
                call_command('crear_usuarios_demo')

    def test_cargar_datos_demo(self):
        call_command('cargar_datos_demo')
        call_command('cargar_datos_demo')  # se puede repetir sin duplicar
        self.assertEqual(Servicio.objects.filter(proveedor__username='patitas@yo.com').count(), 2)
        self.assertEqual(Mascota.objects.filter(dueno__username='actividad3@yo.com').count(), 2)
        self.assertEqual(Reserva.objects.filter(mascota__dueno__username='actividad3@yo.com').count(), 5)
        self.assertTrue(self.client.login(username='laura@yo.com', password='Demo2026*'))
        self.assertContains(self.client.get('/reservas/'), 'Pendiente')

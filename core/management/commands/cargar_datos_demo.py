from datetime import date, timedelta

from django.contrib.auth.models import User
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models import Mascota, Perfil, Registro, Reserva, Servicio

# clave de los usuarios de ejemplo nuevos (solo para uso local)
CLAVE_DEMO = 'Demo2026*'

# correo y nombre
PROVEEDORES = [('vet.amigos@yo.com', 'Veterinaria Amigos'), ('patitas@yo.com', 'Peluquería Patitas'),
               ('vet24@yo.com', 'Vet 24 Horas')]
DUENOS = [('laura@yo.com', 'Laura Gómez'), ('andres@yo.com', 'Andrés Ruiz')]

# proveedor, nombre, descripcion, horario, precio
SERVICIOS = [
    ('vet.amigos@yo.com', 'Veterinaria Amigos', 'Consulta general, vacunación y desparasitación.',
     'Lun–Sáb 8:00 a. m. – 6:00 p. m.', 60000),
    ('vet.amigos@yo.com', 'Vacunación a domicilio', 'Aplicamos las vacunas de tu mascota en casa.',
     'Lun–Vie 9:00 a. m. – 4:00 p. m.', 45000),
    ('patitas@yo.com', 'Peluquería Patitas', 'Baño, corte de pelo y uñas.',
     'Lun–Vie 9:00 a. m. – 5:00 p. m.', 40000),
    ('patitas@yo.com', 'Baño medicado', 'Baño con champú especial para piel sensible.',
     'Sáb 9:00 a. m. – 1:00 p. m.', 35000),
    ('vet24@yo.com', 'Urgencias Vet 24 Horas', 'Atención de urgencias y hospitalización.',
     'Todos los días, 24 horas', 90000),
    ('admin@yao.com', 'Consulta especializada', 'Dermatología y nutrición para mascotas.',
     'Mar y Jue 2:00 p. m. – 6:00 p. m.', 80000),
]

# dueno, nombre, tipo, edad
MASCOTAS = [
    ('actividad3@yo.com', 'Firulais', 'Perro', 3),
    ('actividad3@yo.com', 'Garfield', 'Gato', 2),
    ('laura@yo.com', 'Luna', 'Perro', 5),
    ('laura@yo.com', 'Copito', 'Conejo', 1),
    ('andres@yo.com', 'Toby', 'Perro', 7),
    ('andres@yo.com', 'Kiwi', 'Ave', 2),
]

# mascota, servicio, dias desde hoy, hora, estado, motivo
RESERVAS = [
    ('Firulais', 'Veterinaria Amigos', 2, 15, 'Pendiente', ''),
    ('Firulais', 'Peluquería Patitas', 5, 10, 'Aceptada', ''),
    ('Garfield', 'Vacunación a domicilio', 1, 11, 'Aceptada', ''),
    ('Firulais', 'Urgencias Vet 24 Horas', -10, 20, 'Rechazada', 'No hay cupo ese día'),
    ('Garfield', 'Baño medicado', -3, 9, 'Cancelada', ''),
    ('Luna', 'Veterinaria Amigos', 3, 9, 'Pendiente', ''),
    ('Copito', 'Consulta especializada', 4, 14, 'Pendiente', ''),
    ('Toby', 'Veterinaria Amigos', 6, 16, 'Aceptada', ''),
    ('Kiwi', 'Consulta especializada', 8, 15, 'Aceptada', ''),
]

# mascota, tipo, nombre, dias atras, detalle
REGISTROS = [
    ('Firulais', 'Vacuna', 'Rabia', 90, 'Próxima dosis en 1 año'),
    ('Firulais', 'Vacuna', 'Parvovirus', 150, ''),
    ('Firulais', 'Medicamento', 'Antiparasitario', 30, 'Cada 3 meses'),
    ('Garfield', 'Vacuna', 'Triple felina', 60, ''),
    ('Luna', 'Vacuna', 'Rabia', 200, ''),
    ('Luna', 'Medicamento', 'Omeprazol', 10, '1 tableta diaria por 15 días'),
    ('Toby', 'Medicamento', 'Condroprotector', 45, 'Media tableta diaria'),
]


class Command(BaseCommand):
    help = 'Carga usuarios, servicios, mascotas, reservas e historias de ejemplo'

    def crear_usuario(self, correo, nombre, rol):
        usuario, creado = User.objects.get_or_create(username=correo, defaults={'email': correo})
        usuario.first_name = nombre
        if creado:
            usuario.set_password(CLAVE_DEMO)
        usuario.save()
        Perfil.objects.update_or_create(usuario=usuario, defaults={'rol': rol})
        return usuario

    def handle(self, *args, **options):
        # primero los dos usuarios principales (actividad3 y admin)
        call_command('crear_usuarios_demo', stdout=self.stdout)

        for correo, nombre in PROVEEDORES:
            self.crear_usuario(correo, nombre, 'proveedor')
        for correo, nombre in DUENOS:
            self.crear_usuario(correo, nombre, 'dueno')

        servicios = {}
        for correo, nombre, descripcion, horario, precio in SERVICIOS:
            servicios[nombre], _ = Servicio.objects.update_or_create(
                nombre=nombre, proveedor=User.objects.get(username=correo),
                defaults={'descripcion': descripcion, 'horario': horario, 'precio': precio})

        mascotas = {}
        for correo, nombre, tipo, edad in MASCOTAS:
            mascotas[nombre], _ = Mascota.objects.update_or_create(
                nombre=nombre, dueno=User.objects.get(username=correo),
                defaults={'tipo': tipo, 'edad': edad})

        # las reservas y registros se reemplazan para que las fechas queden cerca de hoy
        Reserva.objects.filter(mascota__in=mascotas.values()).delete()
        Registro.objects.filter(mascota__in=mascotas.values()).delete()

        hoy = timezone.localtime().replace(minute=0, second=0, microsecond=0)
        for mascota, servicio, dias, hora, estado, motivo in RESERVAS:
            Reserva.objects.create(
                mascota=mascotas[mascota], servicio=servicios[servicio],
                fecha=(hoy + timedelta(days=dias)).replace(hour=hora),
                estado=estado, motivo=motivo)

        for mascota, tipo, nombre, dias, detalle in REGISTROS:
            Registro.objects.create(mascota=mascotas[mascota], tipo=tipo, nombre=nombre,
                                    fecha=date.today() - timedelta(days=dias), detalle=detalle)

        self.stdout.write(f'Datos cargados: {len(SERVICIOS)} servicios, {len(MASCOTAS)} mascotas, '
                          f'{len(RESERVAS)} reservas y {len(REGISTROS)} registros')

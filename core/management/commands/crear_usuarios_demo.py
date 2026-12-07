import os

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError

from core.models import Perfil

# usuarios de ejemplo para mostrar el proyecto
USUARIOS = [
    # correo, nombre, clave, rol, es administrador
    ('actividad3@yo.com', 'Guillermo', 'Usuario2026*', 'dueno', False),
    ('admin@yao.com', 'Administrador', 'Admin2026*', 'proveedor', True),
]


def clave_admin(clave_local):
    """En el servidor la clave del administrador sale de la variable PETCARE_CLAVE_ADMIN,
    porque la de ejemplo está escrita en el repositorio público."""
    clave = os.environ.get('PETCARE_CLAVE_ADMIN')
    if clave:
        return clave
    # en el computador local (sin DJANGO_DEBUG=0) se usa la clave de ejemplo
    if os.environ.get('DJANGO_DEBUG', '1') == '1':
        return clave_local
    raise CommandError('Defina PETCARE_CLAVE_ADMIN antes de crear el administrador en el servidor.')


class Command(BaseCommand):
    help = 'Crea un usuario dueño y un administrador de ejemplo'

    def handle(self, *args, **options):
        for correo, nombre, clave, rol, es_admin in USUARIOS:
            if es_admin:
                clave = clave_admin(clave)
            # el usuario se llama igual que el correo para entrar con el correo
            usuario, creado = User.objects.get_or_create(username=correo, defaults={'email': correo})
            usuario.first_name = nombre
            usuario.set_password(clave)
            usuario.is_staff = es_admin
            usuario.is_superuser = es_admin
            usuario.save()
            Perfil.objects.update_or_create(usuario=usuario, defaults={'rol': rol})
            accion = 'creado' if creado else 'actualizado'
            self.stdout.write(f'Usuario {correo} {accion}')

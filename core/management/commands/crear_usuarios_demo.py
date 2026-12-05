from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from core.models import Perfil

# usuarios de ejemplo para mostrar el proyecto (solo para uso local)
USUARIOS = [
    # correo, clave, rol, es administrador
    ('actividad3@yo.com', 'Usuario2026*', 'dueno', False),
    ('admin@yao.com', 'Admin2026*', 'proveedor', True),
]


class Command(BaseCommand):
    help = 'Crea un usuario dueño y un administrador de ejemplo'

    def handle(self, *args, **options):
        for correo, clave, rol, es_admin in USUARIOS:
            # el usuario se llama igual que el correo para entrar con el correo
            usuario, creado = User.objects.get_or_create(username=correo, defaults={'email': correo})
            usuario.set_password(clave)
            usuario.is_staff = es_admin
            usuario.is_superuser = es_admin
            usuario.save()
            Perfil.objects.update_or_create(usuario=usuario, defaults={'rol': rol})
            accion = 'creado' if creado else 'actualizado'
            self.stdout.write(f'Usuario {correo} {accion}')

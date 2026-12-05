from django.contrib import admin

from .models import Mascota, Perfil, Registro, Reserva, Servicio

admin.site.register([Perfil, Mascota, Servicio, Reserva, Registro])

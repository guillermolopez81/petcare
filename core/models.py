from django.contrib.auth.models import User
from django.db import models


class Perfil(models.Model):
    ROLES = [('dueno', 'Dueño de mascota'), ('proveedor', 'Proveedor')]
    usuario = models.OneToOneField(User, on_delete=models.CASCADE)
    rol = models.CharField(max_length=20, choices=ROLES)


class Mascota(models.Model):
    dueno = models.ForeignKey(User, on_delete=models.CASCADE)
    nombre = models.CharField(max_length=50)
    tipo = models.CharField(max_length=30)
    edad = models.PositiveIntegerField()

    def __str__(self):
        return self.nombre


class Servicio(models.Model):
    proveedor = models.ForeignKey(User, on_delete=models.CASCADE)
    nombre = models.CharField(max_length=80)
    descripcion = models.TextField()
    horario = models.CharField(max_length=80)
    precio = models.PositiveIntegerField()

    def __str__(self):
        return self.nombre


class Reserva(models.Model):
    mascota = models.ForeignKey(Mascota, on_delete=models.CASCADE)
    servicio = models.ForeignKey(Servicio, on_delete=models.CASCADE)
    fecha = models.DateTimeField()
    estado = models.CharField(max_length=20, default='Pendiente')
    motivo = models.CharField(max_length=200, blank=True)
    recordatorio_enviado = models.BooleanField(default=False)


class Registro(models.Model):
    # vacunas y medicamentos en la misma tabla
    TIPOS = [('Vacuna', 'Vacuna'), ('Medicamento', 'Medicamento')]
    mascota = models.ForeignKey(Mascota, on_delete=models.CASCADE)
    tipo = models.CharField(max_length=20, choices=TIPOS)
    nombre = models.CharField(max_length=80)
    fecha = models.DateField()
    detalle = models.CharField('dosis, frecuencia o próxima dosis', max_length=200, blank=True)

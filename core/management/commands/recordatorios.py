from datetime import timedelta

from django.core.mail import send_mail
from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models import Reserva


class Command(BaseCommand):
    help = 'Envia recordatorios de las citas de las proximas 24 horas'

    def handle(self, *args, **options):
        ahora = timezone.now()
        citas = Reserva.objects.filter(
            estado='Aceptada', recordatorio_enviado=False,
            fecha__gt=ahora, fecha__lte=ahora + timedelta(hours=24))
        for cita in citas:
            fecha = timezone.localtime(cita.fecha).strftime('%d/%m/%Y %H:%M')
            send_mail('Recordatorio de cita PetCare',
                      f'Tienes una cita para {cita.mascota.nombre} el {fecha}',
                      'petcare@example.com', [cita.mascota.dueno.email])
            cita.recordatorio_enviado = True
            cita.save()
        self.stdout.write(f'Recordatorios enviados: {len(citas)}')

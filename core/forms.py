from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils import timezone

from .models import Mascota, Perfil, Registro, Reserva, Servicio


class RegistroUsuarioForm(UserCreationForm):
    email = forms.EmailField(label='Correo')
    rol = forms.ChoiceField(choices=Perfil.ROLES)

    class Meta:
        model = User
        fields = ['username', 'email']


class MascotaForm(forms.ModelForm):
    class Meta:
        model = Mascota
        fields = ['nombre', 'tipo', 'edad']


class ServicioForm(forms.ModelForm):
    class Meta:
        model = Servicio
        fields = ['nombre', 'descripcion', 'horario', 'precio']


class ReservaForm(forms.ModelForm):
    class Meta:
        model = Reserva
        fields = ['mascota', 'fecha']
        widgets = {'fecha': forms.DateTimeInput(attrs={'type': 'datetime-local'})}

    def __init__(self, usuario, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # solo las mascotas del usuario
        self.fields['mascota'].queryset = Mascota.objects.filter(dueno=usuario)
        self.fields['mascota'].empty_label = 'Selecciona tu mascota'

    def clean_fecha(self):
        fecha = self.cleaned_data['fecha']
        # no se puede pedir una cita en una fecha que ya paso
        if fecha < timezone.now():
            raise forms.ValidationError('La fecha de la cita debe ser futura.')
        return fecha


class HistoriaForm(forms.ModelForm):
    class Meta:
        model = Registro
        fields = ['tipo', 'nombre', 'fecha', 'detalle']
        widgets = {'fecha': forms.DateInput(attrs={'type': 'date'})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # quitar la opcion vacia de la lista
        self.fields['tipo'].choices = Registro.TIPOS

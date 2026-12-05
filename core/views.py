from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import HistoriaForm, MascotaForm, RegistroUsuarioForm, ReservaForm, ServicioForm
from .models import Mascota, Perfil, Reserva, Servicio


def validar_rol(request, rol):
    if not Perfil.objects.filter(usuario=request.user, rol=rol).exists():
        raise PermissionDenied


def inicio(request):
    if not request.user.is_authenticated:
        return redirect('login')
    perfil = Perfil.objects.filter(usuario=request.user).first()
    datos = {'perfil': perfil}
    if perfil and perfil.rol == 'proveedor':
        datos['pendientes'] = Reserva.objects.filter(
            servicio__proveedor=request.user, estado='Pendiente').count()
        datos['total_servicios'] = Servicio.objects.filter(proveedor=request.user).count()
    else:
        # las 3 citas mas cercanas que siguen activas
        datos['proximas'] = Reserva.objects.filter(
            mascota__dueno=request.user, estado__in=['Pendiente', 'Aceptada'],
            fecha__gte=timezone.now()).order_by('fecha')[:3]
        datos['servicios'] = Servicio.objects.all()[:3]
    return render(request, 'inicio.html', datos)


def registro(request):
    form = RegistroUsuarioForm(request.POST or None)
    if form.is_valid():
        usuario = form.save()
        Perfil.objects.create(usuario=usuario, rol=form.cleaned_data['rol'])
        login(request, usuario)
        return redirect('inicio')
    return render(request, 'formulario.html', {'form': form, 'titulo': 'Crear cuenta'})


@login_required
def mascotas(request):
    validar_rol(request, 'dueno')
    form = MascotaForm(request.POST or None)
    if form.is_valid():
        mascota = form.save(commit=False)
        mascota.dueno = request.user
        mascota.save()
        messages.success(request, 'Mascota registrada')
        return redirect('mascotas')
    lista = Mascota.objects.filter(dueno=request.user)
    return render(request, 'mascotas.html', {'form': form, 'lista': lista})


@login_required
def historia(request, id):
    mascota = get_object_or_404(Mascota, id=id)
    es_dueno = mascota.dueno == request.user
    # el proveedor la ve si tiene una reserva con esa mascota
    es_proveedor = Reserva.objects.filter(
        mascota=mascota, servicio__proveedor=request.user,
        estado__in=['Pendiente', 'Aceptada']).exists()
    if not es_dueno and not es_proveedor:
        raise PermissionDenied

    form = None
    if es_proveedor:
        form = HistoriaForm(request.POST or None)
        if form.is_valid():
            dato = form.save(commit=False)
            dato.mascota = mascota
            dato.save()
            return redirect('historia', id=mascota.id)

    datos = mascota.registro_set.order_by('-fecha')
    return render(request, 'historia.html', {'mascota': mascota, 'datos': datos, 'form': form})


@login_required
def servicios(request):
    buscar = request.GET.get('buscar', '')
    lista = Servicio.objects.all()
    if buscar:
        lista = lista.filter(nombre__icontains=buscar)
    return render(request, 'servicios.html', {'lista': lista, 'buscar': buscar})


@login_required
def detalle_servicio(request, id):
    servicio = get_object_or_404(Servicio, id=id)
    es_dueno = Perfil.objects.filter(usuario=request.user, rol='dueno').exists()
    form = None
    if es_dueno:
        form = ReservaForm(request.user, request.POST or None)
        if form.is_valid():
            reserva = form.save(commit=False)
            reserva.servicio = servicio
            reserva.save()
            messages.success(request, 'Solicitud enviada')
            return redirect('mis_reservas')
    return render(request, 'detalle.html', {'servicio': servicio, 'form': form})


@login_required
def mis_servicios(request, id=None):
    validar_rol(request, 'proveedor')
    servicio = None
    if id:
        servicio = get_object_or_404(Servicio, id=id, proveedor=request.user)
    form = ServicioForm(request.POST or None, instance=servicio)
    if form.is_valid():
        nuevo = form.save(commit=False)
        nuevo.proveedor = request.user
        nuevo.save()
        messages.success(request, 'Servicio guardado')
        return redirect('mis_servicios')
    lista = Servicio.objects.filter(proveedor=request.user)
    return render(request, 'mis_servicios.html', {'form': form, 'lista': lista})


@login_required
def mis_reservas(request):
    validar_rol(request, 'dueno')
    lista = Reserva.objects.filter(mascota__dueno=request.user).order_by('fecha')
    return render(request, 'reservas.html', {'lista': lista})


@login_required
@require_POST
def cancelar_reserva(request, id):
    reserva = get_object_or_404(Reserva, id=id, mascota__dueno=request.user)
    if reserva.estado != 'Rechazada':
        reserva.estado = 'Cancelada'
        reserva.save()
    return redirect('mis_reservas')


@login_required
def solicitudes(request):
    validar_rol(request, 'proveedor')
    lista = Reserva.objects.filter(servicio__proveedor=request.user).order_by('fecha')
    return render(request, 'solicitudes.html', {'lista': lista})


@login_required
@require_POST
def responder(request, id):
    reserva = get_object_or_404(Reserva, id=id, servicio__proveedor=request.user)
    accion = request.POST.get('accion')
    if reserva.estado == 'Pendiente':
        if accion == 'aceptar':
            reserva.estado = 'Aceptada'
        elif accion == 'rechazar':
            reserva.estado = 'Rechazada'
            reserva.motivo = request.POST.get('motivo', '')[:200]
        reserva.save()
    return redirect('solicitudes')

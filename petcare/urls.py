from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path

from core import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.inicio, name='inicio'),
    path('registro/', views.registro, name='registro'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('mascotas/', views.mascotas, name='mascotas'),
    path('mascotas/<int:id>/historia/', views.historia, name='historia'),
    path('servicios/', views.servicios, name='servicios'),
    path('servicios/<int:id>/', views.detalle_servicio, name='detalle_servicio'),
    path('mis-servicios/', views.mis_servicios, name='mis_servicios'),
    path('mis-servicios/<int:id>/', views.mis_servicios, name='editar_servicio'),
    path('reservas/', views.mis_reservas, name='mis_reservas'),
    path('reservas/<int:id>/cancelar/', views.cancelar_reserva, name='cancelar_reserva'),
    path('solicitudes/', views.solicitudes, name='solicitudes'),
    path('solicitudes/<int:id>/responder/', views.responder, name='responder'),
]

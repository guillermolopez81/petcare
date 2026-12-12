# PetCare

Proyecto final de Análisis y diseño de sistemas, Corporación Universitaria Iberoamericana, 2026.

Equipo: Royer Steban Ríos Fonseca, José Guillermo Lopez Ibáñez y Walter Avellaneda Peña.
Profesora: Tatiana Cabrera.

## Qué hace

PetCare es una página web para buscar servicios para mascotas y pedir citas.

El dueño de la mascota:
- registra sus mascotas
- busca veterinarias y peluquerías
- pide una cita y la puede cancelar
- ve si la cita quedó pendiente, aceptada o rechazada
- ve las vacunas y medicamentos de su mascota

El proveedor:
- publica sus servicios
- acepta o rechaza las citas
- registra vacunas y medicamentos

Un día antes de cada cita aceptada se manda un recordatorio por correo.

## Con qué lo hicimos

- Python y Django
- HTML, CSS y Bootstrap 5
- SQLite
- coverage para las pruebas
- GitHub Actions

El diseño lo hicimos primero en Figma y lo probamos con usuarios en Maze:
https://www.figma.com/design/0CVXOSNBPZFUVypHt7wA3d

## Cómo está organizado

```
petcare/
  core/
    models.py       tablas: Perfil, Mascota, Servicio, Reserva y Registro
    views.py        lo que hace cada pantalla
    forms.py        formularios y validaciones
    tests.py        pruebas
    management/commands/   recordatorios y datos de ejemplo
  templates/        pantallas en HTML
  static/css/       estilos
  petcare/          configuración del proyecto
```

Lo hicimos con Django porque ya trae el inicio de sesión, la base de datos y los formularios, y así nos enfocamos en las funciones del MVP. Separamos el código en modelos, vistas, formularios y plantillas para que cada uno pueda cambiar una parte sin dañar las otras.

## Cómo correrlo

Dentro de la carpeta del proyecto:

```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py cargar_datos_demo
python manage.py runserver
```

En Windows se activa con `venv\Scripts\activate`.

Después se abre http://127.0.0.1:8000

Los usuarios de prueba y más detalles están en el archivo LEEME.txt.

## Pruebas

```
coverage run manage.py test
coverage report
```

Son 11 pruebas y todas pasan. La cobertura está en 97 % y el mínimo que pusimos es 85 %.

Cada vez que se sube algo a GitHub se corren solas las pruebas en la pestaña Actions.

## Ramas

- `main`: lo que entregamos
- `dev-guillermo`, `dev-royer`, `dev-walter`: el trabajo de cada uno

Cada uno trabaja en su rama y luego se une a main con un pull request.

## Página publicada

https://petcareibero.pythonanywhere.com

La subimos en PythonAnywhere. Los pasos están en DESPLIEGUE.txt.

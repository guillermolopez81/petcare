# PetCare

Proyecto de Análisis y diseño de sistemas. Django + Bootstrap + SQLite.

## Como ejecutarlo

    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py runserver

Abrir http://127.0.0.1:8000

## Pruebas

    coverage run manage.py test
    coverage report

La configuración está en `.coveragerc`: si la cobertura baja del 85 %, `coverage report` falla.

## Integración continua (CI)

El archivo `.github/workflows/ci.yml` se ejecuta en GitHub en cada push o pull request a `main` o `develop`:
revisa el proyecto, corre las pruebas y valida la cobertura mínima del 85 %. Si algo falla, la rama queda en rojo
y no se debe desplegar ni aprobar el pull request.

Flujo de ramas: cada integrante trabaja en una rama `feature/...`, abre un pull request hacia `develop`,
otro compañero lo revisa y, con el CI en verde, se une. `main` queda para la versión entregada.

## Recordatorios

    python manage.py recordatorios

(el correo sale en la consola, se debe programar con cron para que sea automatico)

## Usuarios de ejemplo

    python manage.py crear_usuarios_demo

Crea dos usuarios para mostrar el proyecto. Se entra escribiendo el correo en el campo "Usuario".
Las claves están en `core/management/commands/crear_usuarios_demo.py`.

- `actividad3@yo.com`: dueño de mascota.
- `admin@yao.com`: administrador (entra también a /admin/) con rol de proveedor.

Son solo para uso local; no usarlos si el proyecto se publica.

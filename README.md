# Auto Rent — Backend (API REST)

API del sistema de alquiler de autos, hecha con **Python (Flask)** y **MySQL**: usuarios con login JWT y roles (cliente y administrador), autos con búsqueda por ciudad y fechas libres, y reservas con validación de fechas pasadas y solapadas.

**[Demo en línea](https://front-end-autos-abc123.vercel.app)** · API: https://backend-autos-snowy.vercel.app · [Frontend (React)](https://github.com/ErikaHolzm/front-end-autos)

## Endpoints

| Método | Ruta | Descripción | Acceso |
| --- | --- | --- | --- |
| POST | `/usuarios` | Registrarse (`nombre`, `email`, `contrasena`) | Público |
| POST | `/login` | Iniciar sesión; devuelve un token JWT (vence en 1 hora) | Público |
| GET | `/usuarios` | Listar usuarios | Admin |
| GET | `/autos` | Listar autos; filtros opcionales `ubicacion`, `fechaInicio`, `fechaFin` | Público |
| GET | `/autos/<id>` | Detalle de un auto | Público |
| POST | `/autos` | Agregar un auto | Admin |
| PUT | `/autos/<id>` | Editar un auto | Admin |
| PUT | `/autos/<id>/desactivar` | Dar de baja un auto (baja lógica) | Admin |
| POST | `/reservas` | Reservar (`auto_id`, `fecha_inicio`, `fecha_fin`) | Con sesión |
| GET | `/reservas` | Mis reservas | Con sesión |
| PUT | `/reservas/<id>` | Cancelar una reserva | Con sesión |
| GET | `/reservas/historial` | Mi historial | Con sesión |
| GET | `/reservas/admin` | Todas las reservas | Admin |
| GET | `/reservas/admin/historial` | Historial completo con filtros | Admin |
| POST | `/checkout` | Confirmar una reserva con pago simulado | Con sesión |

Las rutas con sesión piden el header `Authorization: Bearer <token>`.

## Cómo correrlo en tu computadora

Necesitás Python 3 y MySQL (por ejemplo, con XAMPP).

```bash
python -m venv venv
venv\Scripts\activate          # en Windows
pip install -r requirements.txt
flask --app app run            # http://localhost:5000
```

Creá un archivo `.env` con:

```
SECRET_KEY=un-secreto-largo-y-aleatorio
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=
MYSQL_DB=autos
```

Para una base en la nube como TiDB Cloud, sumá `MYSQL_PORT=4000` y `MYSQL_SSL=1` (conexión cifrada).

## Publicación

- **API:** Vercel, con Python (`vercel.json`). Las variables de entorno se cargan en el proyecto de Vercel.
- **Base de datos:** TiDB Cloud Starter, compatible con MySQL y con plan gratuito.

## Hallazgos de pruebas

Al publicar la API en la nube aparecieron errores que en la computadora local no se veían:

| Caso | Resultado | Estado |
| --- | --- | --- |
| Registrarse en la versión publicada | Fallaba: la tabla exigía un teléfono que el formulario no manda. MySQL de XAMPP lo dejaba pasar en silencio y TiDB (modo estricto) no | Corregido: el teléfono tiene valor por defecto |
| Registrarse dos veces con el mismo email | Se creaban dos cuentas | Corregido: responde 409 y la base tiene un índice único |
| Error inesperado al registrarse | Se mostraba el error interno de la base | Corregido: mensaje genérico y el detalle queda en el log |
| Frontend publicado | Buscaba la API en `localhost`, así que la demo no funcionaba | Corregido: la dirección se configura con una variable de entorno |
| Imagen de un auto | El sitio de origen bloqueaba que otras páginas la mostraran | Corregido: foto con licencia libre de Wikimedia Commons |

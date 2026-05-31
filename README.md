# FreeRADIUS + FastAPI + PostgreSQL

Proyecto de laboratorio para gestionar autenticación RADIUS con FreeRADIUS 3.2.x, persistencia en PostgreSQL y una API HTTP en FastAPI para crear usuarios y perfiles de servicio.

## Objetivo

El stack combina tres piezas:

- `freeradius`: servidor AAA que autentica clientes RADIUS y registra accounting.
- `postgres`: backend SQL usado por FreeRADIUS para `radcheck`, `radgroupreply`, `radacct`, `radpostauth`, etc.
- `products_api`: API FastAPI que escribe directamente en tablas del esquema de FreeRADIUS.

El caso de uso principal es:

1. Crear usuarios RADIUS en `radcheck`.
2. Crear perfiles de servicio en `radgroupreply`.
3. Hacer que FreeRADIUS consulte PostgreSQL para autenticación, accounting y límites de sesión/tráfico.

## Arquitectura

```text
NAS / AP / Router
      |
      | RADIUS UDP 1812/1813
      v
+-----------------------+
| FreeRADIUS            |
| - authorize           |
| - accounting          |
| - post-auth           |
+----------+------------+
           |
           | SQL
           v
+-----------------------+
| PostgreSQL            |
| - radcheck            |
| - radgroupreply       |
| - radusergroup        |
| - radacct             |
| - radpostauth         |
+----------+------------+
           ^
           | SQLAlchemy
+----------+------------+
| FastAPI products_api  |
| - /users              |
| - /products           |
| - /health             |
+-----------------------+
```

## Estructura relevante

```text
.
├── docker-compose.yml
├── api/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── api
│       │   └── routes
│       │       ├── nas.py
│       │       ├── products.py
│       │       ├── sessions.py
│       │       └── users.py
│       ├── core
│       │   └── config.py
│       ├── db
│       │   ├── base.py
│       │   └── session.py
│       ├── main.py
│       ├── models
│       │   ├── nas.py
│       │   ├── radcheck.py
│       │   └── radgroupreply.py
│       ├── radius
│       │   └── dictionary
│       ├── repositories
│       │   ├── nas_repository.py
│       │   ├── product_repository.py
│       │   └── user_repository.py
│       └── services
│           ├── nas_service.py
│           ├── product_service.py
│           └── user_service.py
├── freeradius/
│   ├── radiusd.conf
│   ├── clients.conf
│   ├── mods-enabled/
│   │   ├── sql
│   │   └── sqlcounter
│   └── sites-enabled/
│       └── default
└── radius-demo/
    └── freeradius/
        ├── clients.conf
        └── users
```

## Servicios y puertos

| Servicio | Imagen / build | Puerto host | Función |
| --- | --- | --- | --- |
| `freeradius` | `freeradius/freeradius-server:latest` | `1812/udp`, `1813/udp` | Autenticación y accounting RADIUS |
| `postgres` | `postgres:14` | `5432` | Base de datos backend |
| `products_api` | `./api` | `9000` | API HTTP |
| `pgadmin` | `dpage/pgadmin4` | `8080` | Administración visual de PostgreSQL |

## Requisitos

- Docker
- Docker Compose
- Red Docker externa `h3_net`

El `docker-compose.yml` espera una red externa ya creada:

```bash
docker network create h3_net
```

## Variables de entorno

La API usa `api/.env` y además recibe variables desde `docker-compose.yml`.

Variables observadas:

```env
API_KEY=supersecret
DB_HOST=postgres
DB_PORT=5432
DB_USER=radius
DB_PASS=radiuspass
DB_NAME=radius
ADMIN_USER=admin
ADMIN_PASS=changeme
JWT_SECRET=ultra-long-random-secret-change-me
JWT_EXPIRE_MIN=480
```

Notas importantes:

- La API actualmente usa `DB_*`.
- `API_KEY`, `ADMIN_*` y `JWT_*` están definidos pero no se usan en las rutas actuales.
- Hay secretos por defecto que deben cambiarse antes de cualquier uso no local.

## Arranque

### 1. Crear la red Docker

```bash
docker network create h3_net
```

### 2. Levantar PostgreSQL

```bash
docker compose up -d postgres
```

### 3. Inicializar el esquema SQL de FreeRADIUS

El contenedor de PostgreSQL no carga el esquema automáticamente. Hay que importar el esquema PostgreSQL incluido en el repo:

```bash
docker compose exec -T postgres psql -U radius -d radius < freeradius/mods-config/sql/main/postgresql/schema.sql
```

Esto crea, entre otras, las tablas:

- `radcheck`
- `radgroupcheck`
- `radgroupreply`
- `radreply`
- `radusergroup`
- `radacct`
- `radpostauth`
- `nas`

### 4. Levantar el resto del stack

```bash
docker compose up -d
```

### 5. Verificar estado

```bash
docker compose ps
curl http://localhost:9000/health
```

Respuesta esperada:

```json
{
  "status": "ok",
  "service": "freeradius-api",
  "time": "2026-05-31T12:34:56.000000"
}
```

## API HTTP

Base URL local:

```text
http://localhost:9000
```

Swagger UI:

```text
http://localhost:9000/docs
```

Rutas activas detectadas:

- `GET /health`
- `GET /users/{username}`
- `POST /users`
- `POST /products`
- `GET /nas`
- `GET /nas/search`
- `POST /nas`

### `GET /health`

Healthcheck simple del servicio.

### `GET /users/{username}`

Busca atributos del usuario en `radcheck`.

Ejemplo:

```bash
curl http://localhost:9000/users/alice
```

Respuesta:

```json
{
  "username": "alice",
  "attributes": [
    {
      "attribute": "Cleartext-Password",
      "op": ":=",
      "value": "secret123"
    }
  ]
}
```

### `POST /users`

Crea un usuario RADIUS insertando una fila en `radcheck`.

```bash
curl -X POST http://localhost:9000/users \
  -H "Content-Type: application/json" \
  -d '{
    "username": "alice",
    "password": "secret123"
  }'
```

Efecto en base de datos:

- inserta `Cleartext-Password := <password>` en `radcheck`

### `POST /products`

Crea un perfil de servicio en `radgroupreply`.

```bash
curl -X POST http://localhost:9000/products \
  -H "Content-Type: application/json" \
  -d '{
    "name": "plan_1h",
    "seconds": 3600,
    "rate": "5M/5M"
  }'
```

Efecto en base de datos:

- `Session-Timeout := seconds`
- `Max-All-Session := seconds`
- `Mikrotik-Rate-Limit := rate`

Respuesta:

```json
{
  "product": "plan_1h",
  "seconds": 3600,
  "rate": "5M/5M"
}
```

### `GET /nas`

Lista los registros de la tabla `nas`.

```bash
curl http://localhost:9000/nas
```

Respuesta típica:

```json
[
  {
    "id": 1,
    "nasname": "10.0.0.10",
    "shortname": "mikrotik-1",
    "type": "mikrotik",
    "ports": 1812,
    "secret": "superSecret123",
    "server": null,
    "community": null,
    "description": "router principal"
  }
]
```

### `GET /nas/search?q=<texto>`

Busca por coincidencia parcial en `nasname`, `shortname` o `description`.

```bash
curl "http://localhost:9000/nas/search?q=mikro"
```

Devuelve una lista de objetos `nas` que cumplan el filtro.

### `POST /nas`

Crea un NAS en la tabla `nas`.

```bash
curl -X POST http://localhost:9000/nas \
  -H "Content-Type: application/json" \
  -d '{
    "nasname": "10.0.0.10",
    "shortname": "mikrotik-1",
    "secret": "superSecret123",
    "description": "router principal"
  }'
```

Comportamiento observado:

- `type` se fija por defecto a `mikrotik`
- `ports` se fija por defecto a `1812`
- `server` queda en `null` si no se informa

Respuesta:

```json
{
  "id": 1,
  "nasname": "10.0.0.10",
  "shortname": "mikrotik-1"
}
```

## Modelo de datos operativo

### Usuarios

La API crea usuarios en `radcheck` con esta semántica:

- `UserName = <username>`
- `Attribute = Cleartext-Password`
- `op = :=`
- `Value = <password>`

### Productos / perfiles

La API crea perfiles en `radgroupreply` usando `groupname = name`.

Ejemplo lógico para `plan_1h`:

| GroupName | Attribute | Value |
| --- | --- | --- |
| `plan_1h` | `Session-Timeout` | `3600` |
| `plan_1h` | `Max-All-Session` | `3600` |
| `plan_1h` | `Mikrotik-Rate-Limit` | `5M/5M` |

### Asociación usuario-perfil

El repo no implementa todavía la asociación entre usuarios y perfiles. En FreeRADIUS esa relación se hace en `radusergroup`.

Ejemplo manual:

```sql
INSERT INTO radusergroup (username, groupname, priority)
VALUES ('alice', 'plan_1h', 1);
```

Sin esa asociación:

- el usuario existe y puede autenticarse si tiene credenciales válidas
- el perfil creado en `radgroupreply` no se aplicará automáticamente al usuario

### Accounting

FreeRADIUS registra sesiones en `radacct`. Esa tabla es clave para:

- límites acumulados de tiempo
- cálculo de tráfico consumido
- contadores SQL definidos en `sqlcounter`

### NAS

La API ya permite gestionar registros de la tabla `nas`.

Campos expuestos hoy por `POST /nas`:

- `nasname`
- `shortname`
- `secret`
- `description`

Campos presentes en el modelo SQLAlchemy pero no expuestos por la ruta actual:

- `type`
- `ports`
- `server`
- `community`

## Configuración FreeRADIUS aplicada

### SQL backend

`freeradius/mods-enabled/sql` está configurado con:

- `dialect = "postgresql"`
- `driver = "rlm_sql_postgresql"`
- `radius_db = "dbname=radius host=postgres user=radius password=radiuspass"`

Tablas usadas:

- `radcheck`
- `radgroupcheck`
- `radreply`
- `radgroupreply`
- `radusergroup`
- `radacct`
- `radpostauth`

### Counters habilitados

En `freeradius/mods-enabled/sqlcounter` están definidos:

- `dailycounter`
- `weeklycounter`
- `monthlycounter`
- `noresetcounter`
- `expire_on_login`
- `allcounter`
- `alloctetscounter`

### Flujo en `sites-enabled/default`

Configuración relevante detectada:

- En `authorize`:
  - `dailycounter`
  - `sql`
  - cálculo dinámico de `Mikrotik-Total-Limit` a partir de `reply:Data-Limit - SUM(acctinputoctets + acctoutputoctets)`
- En `accounting`:
  - `-sql`
- En `session`:
  - `sql`
- En `post-auth`:
  - `allcounter`
  - `alloctetscounter`
  - `-sql`

Implicaciones:

- FreeRADIUS consulta la base para autorizar.
- El accounting alimenta `radacct`.
- Los contadores acumulados dependen de que lleguen correctamente paquetes de accounting.
- `Mikrotik-Total-Limit` solo tendrá sentido si existe `Data-Limit` en la respuesta o en la lógica de perfil.

## Configuración de clientes RADIUS

El archivo principal activo es `freeradius/clients.conf`.

Actualmente el cliente explícito observado es:

- `localhost` con `secret = testing123`

El directorio `radius-demo/` contiene ejemplos de clientes y usuarios, pero no forma parte del stack activo montado por `docker-compose.yml`.

Ejemplo de cliente de demo:

```text
client mikrotik_1 {
  ipaddr = 10.0.0.10
  secret = superSecret123
  nas_type = other
}
```

## Desarrollo local de la API

La API se ejecuta con:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 9000 --reload
```

Imagen base:

- `python:3.11-slim`

Dependencias Python:

- `fastapi`
- `uvicorn[standard]`
- `sqlalchemy`
- `psycopg2-binary`
- `pydantic-settings`
- `python-dotenv`
- `PyJWT`
- `passlib[bcrypt]`
- `pyrad`
- `mysql-connector-python`

Observaciones:

- Aunque existe `mysql-connector-python`, la configuración activa usa PostgreSQL.
- `pyrad`, `PyJWT` y `passlib` no están integrados todavía en las rutas actuales.

## Pruebas manuales recomendadas

### Crear usuario

```bash
curl -X POST http://localhost:9000/users \
  -H "Content-Type: application/json" \
  -d '{"username":"testing","password":"password"}'
```

### Crear perfil

```bash
curl -X POST http://localhost:9000/products \
  -H "Content-Type: application/json" \
  -d '{"name":"demo_plan","seconds":3600,"rate":"5M/5M"}'
```

### Asignar perfil manualmente

```bash
docker compose exec postgres psql -U radius -d radius -c \
"INSERT INTO radusergroup (username, groupname, priority) VALUES ('testing', 'demo_plan', 1);"
```

### Validar datos

```bash
docker compose exec postgres psql -U radius -d radius -c "SELECT * FROM radcheck;"
docker compose exec postgres psql -U radius -d radius -c "SELECT * FROM radgroupreply;"
docker compose exec postgres psql -U radius -d radius -c "SELECT * FROM radusergroup;"
docker compose exec postgres psql -U radius -d radius -c "SELECT * FROM radacct ORDER BY radacctid DESC LIMIT 20;"
```

### Arrancar FreeRADIUS en foreground para debug

El compose ya usa:

```text
freeradius -X
```

Eso facilita ver en logs:

- autenticaciones aceptadas o rechazadas
- consultas SQL
- carga de módulos
- errores de sintaxis en configuración

Logs:

```bash
docker compose logs -f freeradius
docker compose logs -f products_api
```

## Limitaciones actuales

- No hay migraciones ni bootstrap automático del esquema PostgreSQL.
- No existe endpoint para asignar un producto a un usuario en `radusergroup`.
- No hay autenticación ni autorización en la API HTTP.
- `sessions.router` existe pero no está expuesto.
- `NasRepository` y `NasService` implementan `get_by_id`, `update` y `delete`, pero esas operaciones aún no tienen endpoint HTTP.
- No hay tests automáticos.
- Los secretos y credenciales del entorno son de laboratorio.
- `docker-compose.yml` usa `freeradius/freeradius-server:latest`, lo que reduce reproducibilidad frente a una versión fija.
- El modelo ORM no replica exactamente el esquema oficial de FreeRADIUS: las tablas reales incluyen columna `id`, mientras que los modelos SQLAlchemy usan claves compuestas lógicas. Para inserciones simples funciona, pero conviene alinearlo si se va a evolucionar la API.

## Riesgos operativos

- Si `radacct` no recibe accounting desde el NAS, los contadores de tiempo/tráfico no serán fiables.
- Si no existe fila en `radusergroup`, los atributos del producto no se aplicarán al usuario.
- Si se expone la API sin protección, cualquiera podría crear usuarios o perfiles.
- El secreto `testing123` no debe usarse fuera de pruebas locales.

## Siguientes mejoras recomendadas

1. Añadir bootstrap automático del esquema de PostgreSQL.
2. Implementar endpoints para `radusergroup`.
3. Añadir autenticación real a la API.
4. Fijar versiones de imágenes Docker.
5. Añadir tests de integración para API y flujo SQL.
6. Separar configuración de laboratorio y producción.

## Referencias internas útiles

- API principal: [api/app/main.py](/home/luis/Projects/FreeRadius/api/app/main.py)
- Compose: [docker-compose.yml](/home/luis/Projects/FreeRadius/docker-compose.yml)
- Sitio RADIUS activo: [freeradius/sites-enabled/default](/home/luis/Projects/FreeRadius/freeradius/sites-enabled/default)
- SQL module: [freeradius/mods-enabled/sql](/home/luis/Projects/FreeRadius/freeradius/mods-enabled/sql)
- SQL counters: [freeradius/mods-enabled/sqlcounter](/home/luis/Projects/FreeRadius/freeradius/mods-enabled/sqlcounter)
- Esquema PostgreSQL: [freeradius/mods-config/sql/main/postgresql/schema.sql](/home/luis/Projects/FreeRadius/freeradius/mods-config/sql/main/postgresql/schema.sql)

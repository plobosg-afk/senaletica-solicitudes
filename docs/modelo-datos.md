# Modelo de datos

Plataforma de Solicitudes para Clientes (Grupo 1). Motor: MySQL 8.x, InnoDB, `utf8mb4`.
Base de datos: `senaletica_solicitudes`. Nombres en español y `snake_case`.

Estado del documento: **propuesta del rol 3 (Arquitectura y datos)**. Fuente de los requisitos: `requerimientos-base.md`. Los IDs de requisito (RF-xx) deben alinearse con `docs/requerimientos.md` cuando el rol 2 lo publique.

## Entidades y relaciones

| Entidad | Campos y tipos | PK / FK | Restricciones |
| --- | --- | --- | --- |
| `area` | `id` INT UNSIGNED, `nombre` VARCHAR(100), `descripcion` VARCHAR(255) NULL, `activa` TINYINT(1) | PK `id` | `nombre` único. |
| `usuario` | `id`, `nombre_completo` VARCHAR(120), `email` VARCHAR(150), `password_hash` VARCHAR(255), `rol` ENUM('cliente','interno'), `empresa` VARCHAR(120) NULL, `area_id` INT UNSIGNED NULL, `activo` TINYINT(1), `creado_en` DATETIME | PK `id`; FK `area_id` → `area.id` | `email` único (sin distinguir mayúsculas). CHECK: `interno` exige `area_id`; `cliente` exige `area_id` NULL. |
| `tipo_senal` | `id`, `nombre` VARCHAR(100), `descripcion` VARCHAR(255) NULL, `area_id` INT UNSIGNED, `activo` TINYINT(1) | PK `id`; FK `area_id` → `area.id` | `nombre` único. Cada tipo define el área de destino. |
| `estado_solicitud` | `id`, `codigo` VARCHAR(30), `nombre` VARCHAR(60), `orden` TINYINT UNSIGNED | PK `id` | `codigo` único. Catálogo: permite añadir estados sin cambiar el esquema. |
| `solicitud` | `id`, `cliente_id`, `tipo_senal_id`, `area_id`, `estado_id`, `titulo` VARCHAR(150), `descripcion` TEXT, `cantidad` INT UNSIGNED, `medidas` VARCHAR(150) NULL, `ubicacion` VARCHAR(255) NULL, `fecha_deseada` DATE NULL, `observaciones` TEXT NULL, `creado_en` DATETIME, `actualizado_en` DATETIME | PK `id`; FK `cliente_id` → `usuario.id`; FK `tipo_senal_id` → `tipo_senal.id`; FK `area_id` → `area.id`; FK `estado_id` → `estado_solicitud.id` | CHECK `cantidad` entre 1 y 10000. Índices por (`cliente_id`, `creado_en`) y (`area_id`, `estado_id`). |
| `adjunto` | `id`, `solicitud_id`, `subido_por`, `nombre_original` VARCHAR(255), `nombre_almacenado` VARCHAR(80), `tipo_mime` VARCHAR(50), `tamano_bytes` INT UNSIGNED, `sha256` CHAR(64) NULL, `subido_en` DATETIME | PK `id`; FK `solicitud_id` → `solicitud.id`; FK `subido_por` → `usuario.id` | `nombre_almacenado` único. CHECK `tamano_bytes` entre 1 y 5 242 880 (5 MB). CHECK `tipo_mime` en `application/pdf`, `image/png`, `image/jpeg`. |
| `historial_estado` | `id`, `solicitud_id`, `estado_anterior_id` NULL, `estado_nuevo_id`, `usuario_id`, `comentario` VARCHAR(500) NULL, `cambiado_en` DATETIME | PK `id`; FK `solicitud_id` → `solicitud.id`; FK `estado_anterior_id` y `estado_nuevo_id` → `estado_solicitud.id`; FK `usuario_id` → `usuario.id` | Solo se inserta; nunca se actualiza ni se borra. La primera fila de cada solicitud tiene `estado_anterior_id` NULL. |

Cardinalidades:

- Un `area` tiene muchos `usuario` internos y muchos `tipo_senal`.
- Un `tipo_senal` pertenece a un `area` y tiene muchas `solicitud`.
- Un `usuario` cliente crea muchas `solicitud`; una `solicitud` pertenece a un solo cliente.
- Una `solicitud` tiene 0..N `adjunto` y 1..N filas de `historial_estado`.
- Cada fila de `historial_estado` la genera un `usuario` (cliente al crear, interno al cambiar estado).

## Diagrama relacional

```mermaid
erDiagram
    AREA ||--o{ USUARIO : "agrupa internos"
    AREA ||--o{ TIPO_SENAL : "atiende"
    AREA ||--o{ SOLICITUD : "recibe"
    USUARIO ||--o{ SOLICITUD : "crea (cliente)"
    TIPO_SENAL ||--o{ SOLICITUD : "clasifica"
    ESTADO_SOLICITUD ||--o{ SOLICITUD : "estado actual"
    SOLICITUD ||--o{ ADJUNTO : "tiene"
    USUARIO ||--o{ ADJUNTO : "sube"
    SOLICITUD ||--|{ HISTORIAL_ESTADO : "registra"
    USUARIO ||--o{ HISTORIAL_ESTADO : "realiza"
    ESTADO_SOLICITUD ||--o{ HISTORIAL_ESTADO : "anterior / nuevo"

    AREA { int id PK
           string nombre UK }
    USUARIO { int id PK
              string email UK
              string password_hash
              enum rol
              int area_id FK }
    TIPO_SENAL { int id PK
                 string nombre UK
                 int area_id FK }
    ESTADO_SOLICITUD { int id PK
                       string codigo UK }
    SOLICITUD { int id PK
                int cliente_id FK
                int tipo_senal_id FK
                int area_id FK
                int estado_id FK
                string titulo
                int cantidad }
    ADJUNTO { int id PK
              int solicitud_id FK
              string nombre_almacenado UK
              string tipo_mime
              int tamano_bytes }
    HISTORIAL_ESTADO { int id PK
                       int solicitud_id FK
                       int estado_anterior_id FK
                       int estado_nuevo_id FK
                       int usuario_id FK
                       datetime cambiado_en }
```

## Reglas de negocio que el modelo no puede garantizar solo

Estas reglas las debe aplicar la API (backend). Quedan aquí para que el contrato y las pruebas las cubran.

| Regla | Dónde se aplica |
| --- | --- |
| Al crear una solicitud, `solicitud.area_id` se copia de `tipo_senal.area_id`. La solicitud conserva su destino aunque el catálogo cambie. | API, al crear. |
| Un cliente solo lee y descarga lo suyo (`solicitud.cliente_id` = usuario autenticado). | API, en cada consulta. |
| Un usuario interno solo ve y cambia solicitudes de su área (`solicitud.area_id` = `usuario.area_id`). | API, en cada consulta. |
| Cambiar de estado actualiza `solicitud.estado_id` **e** inserta una fila en `historial_estado` en la misma transacción. | API, transacción. |
| Se permite retroceder o reabrir: cualquier estado puede pasar a otro distinto del actual. | API. |
| El `nombre_almacenado` lo genera el servidor (UUID + extensión); nunca se usa el nombre del cliente en disco. | API, al subir. |
| Se valida el tipo real del archivo (firma/contenido), no solo la extensión ni el `Content-Type` enviado. | API, al subir. |
| Las contraseñas se guardan con bcrypt; jamás en texto plano. | API, al crear usuarios. |

## Estados definidos

| Código | Nombre | Uso |
| --- | --- | --- |
| `recibido` | Recibido | Estado inicial al crear. |
| `en_revision` | En revisión | El área responsable la está revisando. |
| `finalizado` | Finalizado | Atendida. Puede reabrirse. |
| `rechazado` | Rechazado | No procede. |

## Decisiones tomadas y pendientes

Confirmadas por el responsable del grupo:

- Perfiles `cliente` e `interno`. **No hay rol `admin`**: las cuentas nuevas se crean con `backend/scripts/crear_usuario.py` (sin SQL manual). Si el cliente pide un administrador, hay que ampliar el `ENUM` de `usuario.rol` con una migración.
- Cada tipo de señal pertenece a un área; el usuario interno ve solo su área. El área de una solicitud no cambia.
- Los clientes se cargan por seed o con el script (sin registro público) por ahora.
- Se permite retroceder estados (incluso reabrir una solicitud finalizada); el historial guarda fecha y hora. Retroceder exige un comentario; el motivo de rechazo es opcional.
- Varios adjuntos por solicitud (máximo 5): PDF, PNG o JPG, hasta 5 MB cada uno.
- Los tipos de señal son los cuatro del supuesto de `requerimientos.md`.

Confirmadas con la información entregada por la empresa:

- El adjunto es **opcional**.
- El comentario del usuario interno es **visible para el cliente**.
- El cliente **no edita ni cancela** solicitudes: lo gestiona el personal de la empresa (el interno puede pasar la solicitud a `rechazado` con comentario).

Supuestos míos, por confirmar:

- `medidas` y `ubicacion` son dos campos opcionales separados (el requisito decía "medidas o ubicación"). El cliente aún no lo ha confirmado.
- Zona horaria: **la API fija y entrega todas las fechas con hora en UTC** (sufijo `Z`), sin depender de la zona del servidor; el frontend las convierte a hora local. Los valores por defecto de `schema.sql` solo se usan en inserciones manuales.
- Límite de `cantidad`: 1 a 10 000 (valor arbitrario).
- La solicitud no se borra nunca (no hay DELETE); no se edita tras crearla, salvo el estado.
- La API no usa DELETE, por eso el usuario MySQL de la aplicación no tiene ese permiso.

## SQL y datos de prueba

Archivos en `database/`:

| Archivo | Función |
| --- | --- |
| `schema.sql` | Crea la base y las 7 tablas. Idempotente (no borra datos). |
| `seed.sql` | Datos ficticios: 3 áreas, 4 estados, 4 tipos de señal (los del supuesto de `requerimientos.md`), 2 clientes, 3 internos, 3 solicitudes con historial. Ejecutar una sola vez. |
| `crear_usuario_app.sql.example` | Plantilla del usuario MySQL limitado (SELECT, INSERT, UPDATE). La clave se pone fuera del repositorio. |

Reproducir (en Ubuntu Server, desde la raíz del repositorio):

```bash
sudo mysql < database/schema.sql
sudo mysql senaletica_solicitudes < database/seed.sql
# Usuario de la aplicación: ver instrucciones dentro de crear_usuario_app.sql.example
```

Cuentas de demostración del seed. La contraseña **no está en el repositorio** (solo su hash bcrypt); la entrega el responsable de Back-End por un canal privado. No usar fuera del laboratorio:

| Correo | Rol | Área |
| --- | --- | --- |
| `cliente1@example.com` | cliente | — |
| `cliente2@example.com` | cliente | — |
| `interno.seguridad@example.com` | interno | Seguridad y Evacuación |
| `interno.informativa@example.com` | interno | Informativa y Corporativa |
| `interno.vial@example.com` | interno | Señalética Vial |

Verificación realizada: el esquema, el seed y las restricciones se probaron en MariaDB 10.11 (CHECK de rol/área, límite y tipo de adjunto, cantidad inválida, email duplicado, FK inexistente, permisos del usuario limitado). **Pendiente:** repetir la ejecución en MySQL real sobre Ubuntu Server y registrar la evidencia.

## Respaldo y restauración

Dos scripts en `database/` (se ejecutan con `bash`, en Ubuntu Server, con un usuario con `sudo`; sin contraseñas en la línea de comandos):

| Script | Función |
| --- | --- |
| `respaldo.sh` | Copia consistente (`--single-transaction`) de la base, comprimida y verificada. Si se define `UPLOAD_DIR`, respalda también los adjuntos (viven en disco, no en MySQL). Archivos con permisos 600, fuera del repositorio; borra respaldos de más de 14 días. |
| `restaurar_prueba.sh` | Carga un respaldo en una base **separada** (`senaletica_restauracion`) y compara el número de filas de las 7 tablas con la original. Se niega a operar sobre la base original, sobre nombres que no empiecen con `senaletica_` o con un archivo dañado. |

```bash
BACKUP_DIR=$HOME/respaldos_senaletica UPLOAD_DIR=/var/lib/senaletica/adjuntos bash database/respaldo.sh
bash database/restaurar_prueba.sh $HOME/respaldos_senaletica/senaletica_solicitudes_AAAAMMDD_HHMMSS.sql.gz
sudo mysql -e "DROP DATABASE senaletica_restauracion;"     # limpiar la base de prueba
```

Verificado en MariaDB 10.11: respaldo, restauración en base separada con las 7 tablas idénticas (tildes incluidas) y rechazo de los tres casos erróneos. **Pendiente:** repetir en MySQL sobre Ubuntu Server y Responsable de ejecutarlo: el beta tester del equipo (con apoyo del rol 6 para `sudo`); propuesta de frecuencia: una vez al día y antes de cada demostración.

## Cambios futuros

Si se habilita el registro público de clientes o cambian los estados, se agregará un script de migración numerado en `database/migraciones/` sin modificar el seed ya aplicado.

-- =====================================================================
-- Plataforma de Solicitudes de Señalética (Grupo 1) - Esquema MySQL
-- Archivo: database/schema.sql
-- Motor: MySQL 8.x (InnoDB, utf8mb4). Probado también en MariaDB 10.11.
--
-- Uso (desde la raíz del repositorio, en Ubuntu Server):
--   sudo mysql < database/schema.sql
--   sudo mysql senaletica_solicitudes < database/seed.sql
--
-- El script es idempotente: usa IF NOT EXISTS y NO borra datos.
-- Para reiniciar el laboratorio desde cero (solo datos ficticios):
--   sudo mysql -e "DROP DATABASE IF EXISTS senaletica_solicitudes;"
--
-- Este archivo NO contiene credenciales. El usuario de la aplicación
-- se crea con database/crear_usuario_app.sql.example.
-- Fechas y horas: se almacenan en la zona horaria del servidor MySQL
-- (propuesta: UTC). Ver docs/modelo-datos.md.
-- =====================================================================

-- Fuerza UTF-8 en la conexión, para que las tildes no se corrompan según el cliente.
SET NAMES utf8mb4;

CREATE DATABASE IF NOT EXISTS senaletica_solicitudes
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE senaletica_solicitudes;

-- ---------------------------------------------------------------------
-- area: área interna de la empresa que atiende solicitudes (destino)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS area (
  id          INT UNSIGNED NOT NULL AUTO_INCREMENT,
  nombre      VARCHAR(100) NOT NULL,
  descripcion VARCHAR(255) NULL,
  activa      TINYINT(1)   NOT NULL DEFAULT 1,
  PRIMARY KEY (id),
  UNIQUE KEY uq_area_nombre (nombre)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- usuario: clientes y usuarios internos (un solo mecanismo de acceso)
--   rol 'cliente'  -> area_id debe ser NULL
--   rol 'interno'  -> area_id obligatorio (solo ve solicitudes de su área)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS usuario (
  id              INT UNSIGNED NOT NULL AUTO_INCREMENT,
  nombre_completo VARCHAR(120) NOT NULL,
  email           VARCHAR(150) NOT NULL,
  password_hash   VARCHAR(255) NOT NULL,
  rol             ENUM('cliente','interno') NOT NULL,
  empresa         VARCHAR(120) NULL,
  area_id         INT UNSIGNED NULL,
  activo          TINYINT(1)   NOT NULL DEFAULT 1,
  creado_en       DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_usuario_email (email),
  KEY ix_usuario_area (area_id),
  CONSTRAINT fk_usuario_area FOREIGN KEY (area_id) REFERENCES area (id),
  CONSTRAINT ck_usuario_rol_area CHECK (
    (rol = 'interno' AND area_id IS NOT NULL)
    OR (rol = 'cliente' AND area_id IS NULL)
  )
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- tipo_senal: catálogo de tipos; cada tipo define el área de destino
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS tipo_senal (
  id          INT UNSIGNED NOT NULL AUTO_INCREMENT,
  nombre      VARCHAR(100) NOT NULL,
  descripcion VARCHAR(255) NULL,
  area_id     INT UNSIGNED NOT NULL,
  activo      TINYINT(1)   NOT NULL DEFAULT 1,
  PRIMARY KEY (id),
  UNIQUE KEY uq_tipo_senal_nombre (nombre),
  KEY ix_tipo_senal_area (area_id),
  CONSTRAINT fk_tipo_senal_area FOREIGN KEY (area_id) REFERENCES area (id)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- estado_solicitud: catálogo de estados (permite añadir estados sin
-- cambiar el esquema). 'orden' solo sirve para mostrarlos.
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS estado_solicitud (
  id     INT UNSIGNED NOT NULL AUTO_INCREMENT,
  codigo VARCHAR(30)  NOT NULL,
  nombre VARCHAR(60)  NOT NULL,
  orden  TINYINT UNSIGNED NOT NULL,
  PRIMARY KEY (id),
  UNIQUE KEY uq_estado_codigo (codigo)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- solicitud: pedido de señalética de un cliente
--   area_id se copia desde tipo_senal al crear (la solicitud conserva
--   su destino aunque luego cambie el catálogo). Lo valida la API.
--   estado_id = estado actual; el detalle de cambios está en
--   historial_estado.
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS solicitud (
  id             INT UNSIGNED NOT NULL AUTO_INCREMENT,
  cliente_id     INT UNSIGNED NOT NULL,
  tipo_senal_id  INT UNSIGNED NOT NULL,
  area_id        INT UNSIGNED NOT NULL,
  estado_id      INT UNSIGNED NOT NULL,
  titulo         VARCHAR(150) NOT NULL,
  descripcion    TEXT         NOT NULL,
  cantidad       INT UNSIGNED NOT NULL,
  medidas        VARCHAR(150) NULL,
  ubicacion      VARCHAR(255) NULL,
  fecha_deseada  DATE         NULL,
  observaciones  TEXT         NULL,
  creado_en      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  actualizado_en DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
                              ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY ix_solicitud_cliente (cliente_id, creado_en),
  KEY ix_solicitud_area_estado (area_id, estado_id),
  KEY ix_solicitud_tipo (tipo_senal_id),
  CONSTRAINT fk_solicitud_cliente FOREIGN KEY (cliente_id)    REFERENCES usuario (id),
  CONSTRAINT fk_solicitud_tipo    FOREIGN KEY (tipo_senal_id) REFERENCES tipo_senal (id),
  CONSTRAINT fk_solicitud_area    FOREIGN KEY (area_id)       REFERENCES area (id),
  CONSTRAINT fk_solicitud_estado  FOREIGN KEY (estado_id)     REFERENCES estado_solicitud (id),
  CONSTRAINT ck_solicitud_cantidad CHECK (cantidad BETWEEN 1 AND 10000)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- adjunto: metadatos de archivos de especificación (el archivo vive en
-- disco, fuera del repositorio; aquí solo se guarda su referencia).
-- nombre_almacenado = UUID + extensión generado por el servidor (nunca
-- el nombre que envía el cliente).
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS adjunto (
  id                INT UNSIGNED NOT NULL AUTO_INCREMENT,
  solicitud_id      INT UNSIGNED NOT NULL,
  subido_por        INT UNSIGNED NOT NULL,
  nombre_original   VARCHAR(255) NOT NULL,
  nombre_almacenado VARCHAR(80)  NOT NULL,
  tipo_mime         VARCHAR(50)  NOT NULL,
  tamano_bytes      INT UNSIGNED NOT NULL,
  sha256            CHAR(64)     NULL,
  subido_en         DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_adjunto_almacenado (nombre_almacenado),
  KEY ix_adjunto_solicitud (solicitud_id),
  CONSTRAINT fk_adjunto_solicitud FOREIGN KEY (solicitud_id) REFERENCES solicitud (id),
  CONSTRAINT fk_adjunto_usuario   FOREIGN KEY (subido_por)   REFERENCES usuario (id),
  CONSTRAINT ck_adjunto_tamano CHECK (tamano_bytes BETWEEN 1 AND 5242880),
  CONSTRAINT ck_adjunto_mime   CHECK (tipo_mime IN ('application/pdf','image/png','image/jpeg'))
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- historial_estado: bitácora inmutable de cambios de estado
--   La primera fila de cada solicitud tiene estado_anterior_id NULL
--   (creación). La API solo inserta; nunca actualiza ni borra.
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS historial_estado (
  id                 INT UNSIGNED NOT NULL AUTO_INCREMENT,
  solicitud_id       INT UNSIGNED NOT NULL,
  estado_anterior_id INT UNSIGNED NULL,
  estado_nuevo_id    INT UNSIGNED NOT NULL,
  usuario_id         INT UNSIGNED NOT NULL,
  comentario         VARCHAR(500) NULL,
  cambiado_en        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY ix_historial_solicitud (solicitud_id, cambiado_en),
  CONSTRAINT fk_historial_solicitud FOREIGN KEY (solicitud_id)       REFERENCES solicitud (id),
  CONSTRAINT fk_historial_anterior  FOREIGN KEY (estado_anterior_id) REFERENCES estado_solicitud (id),
  CONSTRAINT fk_historial_nuevo     FOREIGN KEY (estado_nuevo_id)    REFERENCES estado_solicitud (id),
  CONSTRAINT fk_historial_usuario   FOREIGN KEY (usuario_id)         REFERENCES usuario (id)
) ENGINE=InnoDB;

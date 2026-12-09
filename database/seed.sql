-- =====================================================================
-- Datos FICTICIOS de demostración - Plataforma de Solicitudes
-- Archivo: database/seed.sql
-- Requiere haber ejecutado database/schema.sql antes.
--
--   sudo mysql senaletica_solicitudes < database/seed.sql
--
-- Ejecutar UNA sola vez sobre una base vacía (los correos son únicos y
-- un segundo intento fallará). Para repetir: ver instrucciones de
-- reinicio en schema.sql.
--
-- Todas las cuentas usan una contraseña de DEMOSTRACIÓN que NO está en el repositorio:
-- solo se guarda su hash bcrypt. La entrega el responsable de Back-End al equipo por un
-- canal privado. Para usar otra, genere el hash y reemplácelo, o cree cuentas con
-- backend/scripts/crear_usuario.py. NO usar estas cuentas fuera del laboratorio.
-- Los correos usan el dominio reservado example.com (no existen).
-- No se insertan adjuntos: se crean durante la demostración.
-- =====================================================================

-- Fuerza UTF-8 en la conexión, para que las tildes no se corrompan según el cliente.
SET NAMES utf8mb4;

USE senaletica_solicitudes;

INSERT INTO area (id, nombre, descripcion) VALUES
  (1, 'Seguridad y Evacuación', 'Señales de seguridad, evacuación y prohibición'),
  (2, 'Informativa y Corporativa', 'Señales informativas, de orientación y corporativas'),
  (3, 'Señalética Vial',        'Señales viales y de tránsito');

INSERT INTO estado_solicitud (id, codigo, nombre, orden) VALUES
  (1, 'recibido',    'Recibido',    1),
  (2, 'en_revision', 'En revisión', 2),
  (3, 'finalizado',  'Finalizado',  3),
  (4, 'rechazado',   'Rechazado',   4);

-- Catálogo alineado con docs/requerimientos.md (supuesto por confirmar con la empresa).
-- Cada tipo define el área de destino (decisión pendiente de coordinar con el rol 2).
INSERT INTO tipo_senal (id, nombre, descripcion, area_id) VALUES
  (1, 'Seguridad Industrial',      'Seguridad, evacuación y prohibición',        1),
  (2, 'Vial / Tránsito',           'Tránsito interno y estacionamientos',        3),
  (3, 'Informativa / Orientación', 'Indicaciones, directorios y nombres de áreas', 2),
  (4, 'Corporativa',               'Identidad corporativa y rotulación institucional', 2);

-- Usuarios: 1-2 clientes, 3-5 internos (uno por área)
INSERT INTO usuario (id, nombre_completo, email, password_hash, rol, empresa, area_id) VALUES
  (1, 'Cliente Demo Uno',    'cliente1@example.com',
      '$2b$12$et92OxnhsYw5b0jNKdm3a.W3bOmetYd7vEJ3xjYEoYbEjMB5Kv3lS', 'cliente', 'Empresa Ficticia Uno S.A.', NULL),
  (2, 'Cliente Demo Dos',    'cliente2@example.com',
      '$2b$12$WziHuR3uyw/V5dhNzwHWQuY7AiuhNDvLT3sF7xie6XWPoYpkyeOey', 'cliente', 'Empresa Ficticia Dos Ltda.', NULL),
  (3, 'Interno Seguridad',   'interno.seguridad@example.com',
      '$2b$12$86sthhW4wpeo9U/T/4l1w.ceDCwN8iorXC9OD5qcI4MHlktRHjg.6', 'interno', NULL, 1),
  (4, 'Interno Informativa', 'interno.informativa@example.com',
      '$2b$12$2c2X/iqtYpY3tzA8GcRjHuZ8Tokvk0q8/coXnpogfOVva8uQXymja', 'interno', NULL, 2),
  (5, 'Interno Vial',        'interno.vial@example.com',
      '$2b$12$uU34up03sUSM9GCtLiKUH.m8PSXOHuOW1Z1/ValOPuhd13cUpeaqS', 'interno', NULL, 3);

-- Solicitud 1: finalizada (cliente 1, Seguridad Industrial -> área 1)
-- Solicitud 2: en revisión tras ser reabierta (cliente 1, Vial / Tránsito -> área 3)
-- Solicitud 3: recién recibida (cliente 2, Seguridad Industrial -> área 1)
INSERT INTO solicitud
  (id, cliente_id, tipo_senal_id, area_id, estado_id, titulo, descripcion,
   cantidad, medidas, ubicacion, fecha_deseada, observaciones, creado_en, actualizado_en)
VALUES
  (1, 1, 1, 1, 3, 'Señales de evacuación bodega norte',
   'Señales fotoluminiscentes para las vías de evacuación de la bodega.',
   12, '30x15 cm', 'Bodega norte, pasillos A y B', '2026-11-30', NULL,
   '2026-11-02 09:15:00', '2026-11-09 16:40:00'),
  (2, 1, 2, 3, 2, 'Señales de tránsito estacionamiento',
   'Límite de velocidad y sentido de circulación en el estacionamiento.',
   6, '60x60 cm', 'Estacionamiento principal', '2026-12-15', 'Instalación en poste existente.',
   '2026-11-10 11:00:00', '2026-11-25 10:05:00'),
  (3, 2, 1, 1, 1, 'Prohibido fumar en sala de calderas',
   'Letrero de prohibición para el acceso a la sala de calderas.',
   2, NULL, 'Sala de calderas', NULL, NULL,
   '2026-11-28 15:30:00', '2026-11-28 15:30:00');

-- Historial (la primera fila de cada solicitud tiene estado_anterior_id NULL)
INSERT INTO historial_estado
  (solicitud_id, estado_anterior_id, estado_nuevo_id, usuario_id, comentario, cambiado_en)
VALUES
  (1, NULL, 1, 1, 'Solicitud creada',                         '2026-11-02 09:15:00'),
  (1, 1,    2, 3, 'Se revisan medidas y materiales',          '2026-11-04 10:00:00'),
  (1, 2,    3, 3, 'Fabricación y entrega completadas',        '2026-11-09 16:40:00'),
  (2, NULL, 1, 1, 'Solicitud creada',                         '2026-11-10 11:00:00'),
  (2, 1,    2, 5, 'En revisión técnica',                      '2026-11-12 09:30:00'),
  (2, 2,    3, 5, 'Finalizada',                               '2026-11-20 14:00:00'),
  (2, 3,    2, 5, 'Reabierta: el cliente pidió ajustar medidas', '2026-11-25 10:05:00'),
  (3, NULL, 1, 2, 'Solicitud creada',                         '2026-11-28 15:30:00');

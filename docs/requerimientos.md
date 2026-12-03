# Requerimientos del prototipo

## Necesidad y fuente
A partir de `requerimientos-base.md`, la empresa de señalética requiere digitalizar la recepción de pedidos mediante una plataforma web centralizada. Actualmente, la falta de un canal estructurado retrasa la derivación de los requerimientos hacia el área interna correspondiente y dificulta que los clientes conozcan el avance de sus pedidos. El prototipo busca permitir que los clientes ingresen solicitudes con sus especificaciones técnicas y consulten su estado en línea, reduciendo los tiempos de respuesta inicial.

## Alcance y usuarios

### Usuarios del sistema (cuentas ficticias de demostración)
* **Cliente:** Usuario externo autenticado que registra nuevas solicitudes de señalética, adjunta archivos de respaldo y consulta exclusivamente el estado e historial de sus propios requerimientos.
* **Usuario Interno (Operador):** Personal de la empresa autenticado que visualiza la bandeja general de solicitudes ingresadas, revisa los archivos adjuntos y actualiza el estado de avance de cada pedido.

### Funciones obligatorias (MVP)
* Autenticación básica por perfil (Cliente y Usuario Interno) con aislamiento de datos por usuario.
* Catálogo simple de tipos de señalética seleccionable desde el formulario de solicitud.
* Formulario de registro de solicitud persistido en base de datos relacional (MySQL).
* Carga de archivo adjunto ficticio (formato PDF o imagen, con límite de tamaño validado) persistiendo sus metadatos en MySQL y permitiendo descarga autorizada.
* Cambio de estado de la solicitud por parte del usuario interno y visualización actualizada para el cliente.
* Vista de historial de solicitudes anteriores del cliente.

### Funciones opcionales
* Filtro por estado en la bandeja del usuario interno.
* Vista de detalle individual de una solicitud con registro de fecha de última actualización.

### Supuestos por confirmar con la empresa
* **Catálogo inicial de tipos de señal:** Se asumen cuatro categorías base (`Seguridad Industrial`, `Vial / Tránsito`, `Informativa / Orientación` y `Corporativa`).
* **Áreas de destino:** Se definen tres áreas internas referenciales (`Atención Comercial`, `Diseño Gráfico` y `Producción`).
* **Flujo de estados:** Se establece un ciclo simple de tres estados (`Recibido`, `En revisión` y `Finalizado`).
* **Reglas de archivos adjuntos:** Se asume un máximo de 1 archivo por solicitud, formatos permitidos `.pdf`, `.jpg`, `.jpeg`, `.png` y tamaño máximo de `5 MB`.

### Fuera de alcance
* Envío de correos electrónicos reales o notificaciones automáticas.
* Integración con sistemas ERP, facturación, cotizaciones o pasarelas de pago.
* Almacenamiento de archivos en servicios externos en la nube (S3, Firebase, etc.).
* Uso de datos personales, clientes o documentos reales de la empresa.

## Requisitos funcionales

| ID | Requisito | Prioridad | Criterio de aceptación |
| --- | --- | --- | --- |
| RF-01 | Autenticación de usuarios y control de acceso | Alta | El sistema permite iniciar sesión con cuentas ficticias de Cliente o Usuario Interno. Un cliente autenticado solo puede listar y ver sus propias solicitudes; si intenta acceder a una ajena, el sistema rechaza la petición. |
| RF-02 | Selección de tipos de señal | Alta | Al crear una solicitud, el cliente visualiza un listado desplegable cargado desde la base de datos con los tipos de señal disponibles y debe elegir uno obligatoriamente. |
| RF-03 | Creación de solicitudes | Alta | El cliente completa título/asunto, tipo de señal, área de destino sugerida, cantidad y descripción técnica. Al enviar, el registro se guarda en MySQL con estado inicial `Recibido` y fecha de creación. |
| RF-04 | Adjuntar especificaciones | Alta | El formulario permite subir un archivo ficticio (`.pdf`, `.png`, `.jpg`, `.jpeg`) de hasta 5 MB. Si el formato o peso no cumple, se bloquea y muestra error; si es válido, se guarda localmente (fuera de Git) y sus metadatos (nombre, ruta/identificador, tipo, tamaño) quedan en MySQL con descarga solo para usuarios autorizados. |
| RF-05 | Seguimiento del estado | Alta | El usuario interno puede cambiar el estado de cualquier solicitud (`Recibido`, `En revisión`, `Finalizado`). El cambio persiste en MySQL y se refleja inmediatamente al consultar como cliente. |
| RF-06 | Historial de requerimientos | Alta | El cliente dispone de una vista con todas sus solicitudes previas ordenadas cronológicamente, mostrando identificador, tipo de señal, fecha, archivo adjunto y estado actual. |

## Requisitos no funcionales
* **Seguridad:** Validación de entradas tanto en cliente como en servidor; consultas parametrizadas para prevenir SQL Injection; escape de contenido para mitigar XSS; control de autorización en endpoints de consulta y descarga de adjuntos; credenciales y configuración sensible gestionadas mediante variables de entorno (`.env` excluido del repositorio).
* **Persistencia y laboratorio:** Persistencia transaccional en MySQL ejecutado en servicio Linux de laboratorio. Los archivos adjuntos de prueba se almacenan en un directorio local del servidor ignorado en `.gitignore`.
* **Usabilidad:** Interfaz web clara y responsiva en React + Vite con retroalimentación explícita ante carga, éxito y errores de validación.
* **Mantenibilidad:** Contrato de API documentado automáticamente en FastAPI (`/docs`) y arquitectura modular dividida en capas (Front-End, Back-End y Base de Datos).

## Historias de usuario y preguntas abiertas

### Historias de usuario
* **HU-01 (Acceso):** Como **Cliente**, quiero iniciar sesión con mis credenciales para gestionar mis pedidos de señalética de forma privada.
* **HU-02 (Solicitud):** Como **Cliente**, quiero crear una solicitud seleccionando el tipo de señal, completando los detalles y adjuntando un plano o referencia en PDF/imagen para que el área correspondiente la evalúe.
* **HU-03 (Seguimiento e historial):** Como **Cliente**, quiero consultar el listado de todas mis solicitudes y ver si están en estado `Recibido`, `En revisión` o `Finalizado` para conocer su avance.
* **HU-04 (Gestión interna):** Como **Usuario Interno**, quiero revisar las solicitudes recibidas, descargar sus especificaciones adjuntas y actualizar su estado para dar respuesta oportuna al cliente.

### Preguntas abiertas (pendientes de validación con la empresa)
1. ¿Cada tipo de señalética exige campos técnicos específicos adicionales (por ejemplo, materialidad, dimensiones en centímetros o tipo de soporte)?
2. ¿El área de destino debe ser seleccionada por el cliente o asignarse automáticamente según el tipo de señal elegida?
3. ¿Se requiere registrar un comentario o motivo visible para el cliente cuando el usuario interno cambia el estado de la solicitud?
4. ¿El archivo de especificaciones debe ser estrictamente obligatorio en todos los pedidos o puede ser opcional?
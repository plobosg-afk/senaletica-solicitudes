# Diseño de interfaz y experiencia de usuario

## Perfiles y recorridos

### Perfiles de usuario
* **Cliente:** Accede a su portal personal para crear requerimientos y monitorear el estado e historial de sus solicitudes. No tiene acceso a pedidos de otros clientes ni a controles de cambio de estado.
* **Usuario Interno (Operador):** Accede al panel operativo general donde visualiza todas las solicitudes registradas en el sistema, descarga los adjuntos y actualiza el estado de cada requerimiento.

### Recorrido de demostración (flujo principal)
1. **Ingreso como Cliente:** El usuario inicia sesión con una cuenta ficticia de cliente (ej. `cliente1@demo.cl`) y accede a su vista de historial.
2. **Creación de solicitud con adjunto:** Hace clic en "Nueva Solicitud", selecciona un tipo de señal del catálogo, completa los campos obligatorios, adjunta un archivo ficticio válido (PDF o imagen <= 5 MB) y envía el formulario. Verifica que la solicitud aparezca en su listado en estado `Recibido`.
3. **Ingreso como Usuario Interno:** Cierra sesión e ingresa con una cuenta ficticia de operador interno (ej. `operador@senaletica.cl`).
4. **Actualización de estado:** En el panel interno, ubica la solicitud recién creada, verifica sus datos/adjunto y cambia su estado de `Recibido` a `En revisión` (o `Finalizado`).
5. **Verificación de persistencia e historial:** Vuelve a iniciar sesión como el cliente original y comprueba en su historial que el estado actualizado se mantiene tras recargar la página.

## Pantallas

| Pantalla | Objetivo | Acciones | Validaciones / estados |
| --- | --- | --- | --- |
| 1. Inicio de Sesión (`/login`) | Autenticar al usuario e identificar su rol (Cliente o Interno). | Ingresar correo/usuario y contraseña; enviar formulario de acceso. | Campos obligatorios; mensaje de error claro ante credenciales incorrectas; estado de carga mientras valida la sesión. |
| 2. Mis Solicitudes e Historial (`/cliente/solicitudes`) | Mostrar al cliente todas sus solicitudes históricas y su estado actual. | Consultar tabla/listado, descargar su archivo adjunto, navegar a "Nueva Solicitud" y cerrar sesión. | Muestra únicamente registros del cliente autenticado; estado vacío si aún no tiene solicitudes; estado de carga y error de red. |
| 3. Nueva Solicitud (`/cliente/nueva-solicitud`) | Registrar un nuevo pedido de señalética con especificaciones adjuntas. | Seleccionar tipo de señal y área destino, ingresar título, cantidad y descripción, adjuntar PDF/imagen y guardar. | Valida campos obligatorios, cantidad > 0, extensión permitida (`.pdf`, `.jpg`, `.jpeg`, `.png`) y peso máximo (5 MB) antes y después de enviar; alerta de éxito o error. |
| 4. Panel Interno de Solicitudes (`/interno/solicitudes`) | Permitir al personal interno gestionar todas las solicitudes recibidas. | Visualizar listado global, filtrar por estado (opcional), descargar archivo adjunto y seleccionar nuevo estado (`Recibido`, `En revisión`, `Finalizado`). | Solo accesible para perfil Interno; confirma actualización de estado en base de datos con feedback visual; manejo de estado vacío y errores. |

## Bocetos y navegación

### Mapa de navegación
```text
[ /login ]
   ├── (Rol: Cliente) ──> [ /cliente/solicitudes (Historial) ]
   │                             └──> [ /cliente/nueva-solicitud (Formulario) ]
   │
   └── (Rol: Interno) ──> [ /interno/solicitudes (Bandeja de gestión y cambio de estado) ]
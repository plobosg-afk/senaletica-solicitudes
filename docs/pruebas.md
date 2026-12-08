# Plan y Registro de Pruebas de Integración — Grupo 1

## 1. Objetivo y alcance
Validar la integración funcional y de seguridad entre **React + Vite** (Front-End), **FastAPI** (Back-End) y **MySQL** (Ubuntu Server) para la **Plataforma de Solicitudes para Clientes**, comprobando autenticación, aislamiento de datos por cliente, validación de archivos adjuntos, cambio de estados por usuarios internos y persistencia en base de datos.

## 2. Entorno de pruebas
- **Servidor de aplicación y BD:** Ubuntu Server (VM de laboratorio).
- **Motor de BD:** MySQL Server en `127.0.0.1:3306`.
- **API:** FastAPI ejecutándose en `http://IP_UBUNTU:8000`.
- **Cliente web:** React + Vite ejecutándose en equipo de desarrollo.
- **Datos de prueba:** Usuarios, solicitudes y archivos adjuntos estrictamente ficticios (`.pdf` y `.png`/`.jpg` ligeros; sin datos reales).

## 3. Matriz de casos de prueba funcionales y de seguridad

| ID | Módulo / Requisito | Caso de prueba | Pasos de ejecución | Resultado esperado | Estado | Resultado real / Evidencia |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **CP-01** | Autenticación | Inicio de sesión válido e inválido | 1. Ir al login.<br>2. Ingresar credenciales de cliente ficticio válido.<br>3. Repetir con contraseña incorrecta. | Acceso concedido con token/sesión válida en el caso correcto; rechazo con error controlado (HTTP 401) en el incorrecto. | Pendiente | *Por ejecutar tras integración de API y Front-End.* |
| **CP-02** | Autorización y aislamiento | Acceso exclusivo a solicitudes propias | 1. Iniciar sesión como Cliente A.<br>2. Consultar listado de solicitudes.<br>3. Intentar consultar por URL o API una solicitud del Cliente B o sin token. | El sistema muestra únicamente las solicitudes del Cliente A y bloquea (HTTP 401/403) el acceso no autorizado. | Pendiente | *Por ejecutar tras integración de API y Front-End.* |
| **CP-03** | Creación de solicitud | Registro con tipo de señal desde catálogo | 1. Iniciar sesión como cliente.<br>2. Completar formulario seleccionando un tipo de señal del catálogo.<br>3. Enviar formulario y consultar tabla en MySQL. | La solicitud se registra en MySQL con estado inicial (ej. *Recibido*) y aparece en el listado del cliente. | Pendiente | *Por ejecutar tras integración de API y Front-End.* |
| **CP-04** | Adjuntar especificaciones | Carga de archivo ficticio permitido | 1. En el formulario de solicitud, adjuntar un archivo ficticio válido (PDF o imagen dentro del límite de tamaño).<br>2. Enviar y abrir/descargar desde el detalle. | El archivo y sus metadatos se almacenan correctamente y solo usuarios autorizados pueden acceder a él. | Pendiente | *Por ejecutar tras integración de API y Front-End.* |
| **CP-05** | Validación de entradas | Rechazo de archivo inválido o excedido | 1. Intentar adjuntar un archivo con extensión no permitida (ej. `.exe` o `.sh`) o que supere el tamaño máximo.<br>2. Intentar enviar campos obligatorios vacíos. | Front-End y Back-End rechazan la petición con error claro sin guardar registros corruptos en MySQL. | Pendiente | *Por ejecutar tras integración de API y Front-End.* |
| **CP-06** | Seguimiento e historial | Actualización de estado por usuario interno | 1. Iniciar sesión como usuario interno.<br>2. Cambiar el estado de la solicitud creada en CP-03 (ej. a *En revisión* y luego *Finalizado*).<br>3. Volver a entrar como el cliente dueño. | El cliente visualiza el estado actualizado y el historial conserva el registro del cambio. | Pendiente | *Por ejecutar tras integración de API y Front-End.* |
| **CP-07** | Persistencia | Continuidad tras recarga y reinicio | 1. Recargar el navegador (`F5`).<br>2. Reiniciar el servicio Uvicorn/FastAPI en Ubuntu Server.<br>3. Volver a consultar las solicitudes. | Todos los registros, metadatos de adjuntos y estados permanecen íntegros en MySQL. | Pendiente | *Por ejecutar tras integración de API y Front-End.* |

## 4. Auditoría de dependencias y build (Seguridad)
- **Revisión Front-End (`npm audit` y `npm run build`):** Pendiente de ejecución sobre `frontend/` integrado.
- **Revisión Back-End (`pip-audit` / revisión de seguridad):** Pendiente de ejecución sobre `backend/` integrado.
- **Verificación de secretos en repositorio:** Confirmado mediante `.gitignore` que `.env`, `.venv`, `node_modules` y adjuntos de prueba quedan excluidos del control de versiones.
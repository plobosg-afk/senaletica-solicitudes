# Plataforma de Solicitudes para Clientes (`senaletica-solicitudes`)

## Propósito y alcance
Prototipo web para que los clientes de una empresa de señalética puedan registrar solicitudes en línea, adjuntar especificaciones técnicas y consultar su estado e historial en tiempo real, permitiendo que los usuarios internos gestionen y actualicen cada requerimiento de forma centralizada.

- **Usuarios:** Clientes externos (creación y seguimiento de solicitudes propias) y usuarios internos (revisión y actualización de estados).
- **Límites del prototipo:** Entorno de demostración de laboratorio con usuarios, datos y archivos ficticios. No incluye envío de correos reales, pagos en línea, cotizaciones automáticas, integración con ERP ni almacenamiento en la nube.

## Tecnologías y requisitos
- **Servidor (Back-End y Base de Datos):** Ubuntu Server (VM de laboratorio).
- **Base de Datos:** MySQL Server (puerto `3306` restringido a `localhost`).
- **Back-End:** Python 3.11+ con FastAPI y Uvicorn (puerto `8000` en red privada).
- **Front-End:** Node.js LTS, React + Vite (ejecutado en equipos de desarrollo).
- **Control de versiones:** Git y GitHub.

## Estructura del repositorio
```text
senaletica-solicitudes/
├── backend/               # API REST en FastAPI, validaciones, autenticación y lógica de negocio
├── database/              # Scripts SQL reproducibles (esquema, tablas y datos ficticios)
├── docs/                  # Documentación técnica (requerimientos, diseño, arquitectura, API, operación y pruebas)
├── frontend/              # Aplicación web SPA desarrollada con React + Vite
├── AGENTS.md              # Reglas de contexto y convenciones del equipo para agentes IA
├── README.md              # Guía principal de instalación, ejecución y verificación del proyecto
└── requerimientos-base.md # Requerimientos iniciales entregados para el Grupo 1
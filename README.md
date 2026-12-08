# Aevyron Inventory

**Bilingual inventory management platform / Plataforma bilingüe de gestión de inventarios**

> 🚧 **Status / Estado:** Early development — MVP in progress. Not yet production-ready. / Desarrollo inicial — MVP en construcción. Aún no está listo para producción.

[Español](#español) · [English](#english)

## Español

Aevyron Inventory es un proyecto de portafolio **full stack** para pequeñas y medianas empresas. Su objetivo es facilitar el control de productos, entradas, salidas y existencias desde una interfaz clara, con futuras capacidades de análisis e inteligencia artificial.

El proyecto parte de necesidades habituales de gestión de almacén, pero se desarrolla con **datos de demostración**, no con información de empresas reales.

### Alcance del MVP

- Catálogo de productos con SKU, nombre, categoría, precio y stock mínimo.
- Registro de entradas y salidas, con historial de movimientos.
- Panel de indicadores y avisos de stock bajo.
- API REST documentada y validaciones.
- Interfaz adaptada a dispositivos móviles, en español e inglés.
- Pruebas automatizadas para operaciones críticas.

### Stack propuesto

- **Frontend:** React, TypeScript, Vite.
- **Backend:** Python, FastAPI.
- **Base de datos:** PostgreSQL (SQLite durante el desarrollo local, si conviene).
- **Calidad:** pytest, GitHub Actions.
- **Despliegue:** Docker, sujeto a validación del entorno.

### Después del MVP

Gestión de proveedores, autenticación y roles, exportación a CSV/Excel/PDF, códigos de barras y un asistente de IA para consultar el inventario en lenguaje natural. Estas características **aún no están implementadas**. El backend inicial usa SQLite persistente y transacciones atómicas.

### Estructura prevista

```text
frontend/       # React + TypeScript
backend/        # FastAPI + modelos de datos
docs/           # Arquitectura, decisiones y capturas
.github/        # Automatización y CI
```

### Principios

1. Registrar movimientos de inventario de forma trazable; evitar modificar el stock sin historial.
2. Validar cantidades y evitar salidas superiores a existencias disponibles.
3. Usar datos ficticios en demostraciones y pruebas.
4. Mantener claves y secretos fuera del repositorio.
5. Documentar claramente lo que funciona y lo que está planificado.

---

## English

Aevyron Inventory is a **full-stack portfolio project** for small and medium-sized businesses. It aims to simplify product management, stock receipts, stock issues and inventory tracking, with planned analytics and AI-assisted workflows.

Development and demonstrations will use **synthetic data**, not confidential business records.

### MVP scope

- Product catalog with SKU, name, category, price and minimum stock.
- Stock-in and stock-out transactions with an audit trail.
- Metrics dashboard and low-stock alerts.
- Documented REST API with input validation.
- Responsive Spanish/English interface.
- Automated tests for critical inventory operations.

### Proposed stack

React, TypeScript, Vite · Python, FastAPI · PostgreSQL · pytest · GitHub Actions · Docker.

### Roadmap

1. Product and inventory transaction domain.
2. Backend REST API and persistence.
3. Frontend dashboard and bilingual UI.
4. Validation, tests and CI.
5. Authentication, reporting and deployment.
6. Optional AI assistant with explicitly controlled data access.

The initial backend uses persistent SQLite and atomic transactions. **Remaining planned features are not implemented yet.** This README describes the product direction, not a completed application.

### Author

Developed as a learning and professional portfolio project by [Jhon Stiven Goez Miranda](https://github.com/Camilolk).

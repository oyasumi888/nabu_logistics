# Nabu Logistics API 📦🏛️

Sistema B2B backend altamente escalable para la gestión integral de inventarios, múltiples bodegas, órdenes de compra y control estricto de documentos de entrega y bitácoras de auditoría.

## 🚀 Stack Tecnológico
* **Lenguaje:** Python 3.10
* **Framework Web:** FastAPI
* **Base de Datos:** PostgreSQL 16
* **ORM:** SQLAlchemy
* **Seguridad:** JWT (JSON Web Tokens) & Passlib (Bcrypt)
* **Gestión de Entorno:** Conda

## 🏗️ Arquitectura del Proyecto
El proyecto sigue una estructura de separación de responsabilidades:
* `/app/api/`: Rutas y endpoints de la API.
* `/app/core/`: Configuraciones globales y utilidades de seguridad.
* `/app/db/`: Conexión y manejo de sesiones de PostgreSQL.
* `/app/models/`: Modelos de SQLAlchemy (Mapeo de la BD).
* `/app/schemas/`: Modelos de Pydantic para validación de entrada/salida de datos.

## ⚙️ Configuración Local

1. **Clonar el repositorio y entrar a la carpeta:**
   git clone <tu-repo-url>
   cd nabu_logistics

2. **Crear y activar el entorno de Conda:**
   conda create --name nabu-logistics python=3.10 -y
   conda activate nabu-logistics

3. **Instalar dependencias:**
   conda install -c conda-forge fastapi uvicorn sqlalchemy psycopg2 passlib "bcrypt<4.0.0" python-jose python-multipart -y

4. **Variables de Entorno:**
   Crear un archivo `.env` en la raíz con las credenciales de Postgres (`POSTGRES_USER`, `POSTGRES_PASSWORD`, etc.) y una `SECRET_KEY` para la generación de tokens JWT.

5. **Levantar el servidor de desarrollo:**
   uvicorn app.main:app --reload

   La documentación interactiva (Swagger UI) estará disponible en: http://localhost:8000/docs
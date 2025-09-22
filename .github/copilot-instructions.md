# Copilot Instructions para Agentes AI

## Propósito y Arquitectura

Este backend expone una API (FastAPI + OpenAPI) para interactuar con el inventario central de la organización y procesar eventos de actualización de inventarios de tiendas. El sistema está diseñado para operar en infraestructura cloud (EKS/k8s), integrando colas SQS/SNS y una base de datos Postgres.

## Componentes Clave

-
- **API REST:** Implementada con FastAPI, documentada con OpenAPI.
- **Procesador de eventos:** Recibe y procesa eventos de inventario desde tiendas (SQS/SNS).
- **Persistencia:** Postgres como base de datos principal.
- **Integraciones:** Comunicación HTTP con servicios externos usando httpx.
- **Infraestructura:** Despliegue en pods EKS (Kubernetes), orquestado con Docker y docker-compose para desarrollo local.

## Flujos de trabajo críticos

-
- **Desarrollo local:**
  - Usa `docker-compose` para levantar servicios (API, Postgres, simuladores de colas).
  - Configura variables en `.env` para endpoints, credenciales y colas.
- **Pruebas unitarias:**
  - Ejecuta con `pytest` desde la raíz o usando Docker.
  - Ubica los tests en `tests/` siguiendo el patrón `test_*.py`.
- **Build y despliegue:**
  - Construye imágenes con `Dockerfile` y despliega en EKS vía manifiestos k8s.
  - Revisa los archivos `docker-compose.yml`, `Dockerfile` y `k8s/` para convenciones.

## Convenciones y patrones

-
- **Estructura recomendada:**
  - `src/` para código fuente principal (API, lógica de eventos, modelos).
  - `tests/` para pruebas unitarias.
  - `k8s/` para manifiestos de despliegue.
  - `Dockerfile` y `docker-compose.yml` en la raíz.
- **Documentación:**
  - Mantén actualizado el `README.md` con endpoints, variables y ejemplos de uso.
- **Dependencias:**
  - Usa `requirements.txt` para dependencias Python.
  - httpx para llamadas HTTP, pytest para tests.

## Estructura de pruebas (actualización)

Las pruebas unitarias deben organizarse por capa y seguir estos lineamientos:

- `tests/test_api_routes.py`: Pruebas de los endpoints y rutas del API.
- `tests/test_services.py`: Pruebas de la lógica de negocio y servicios.
- `tests/test_repositories.py`: Pruebas de los repositorios y persistencia.
- `tests/test_core.py`: Pruebas de utilidades y manejo de excepciones.

### Pruebas unitarias para repositorios

**Mocking recomendado:**

- Para pruebas unitarias de servicios, utiliza clases de mock para los repositorios (por ejemplo, `MockInventoryRepository`, `MockStoreRepository`) e inyecta estas clases en los servicios mediante el constructor.
- Para pruebas unitarias de los repositorios, utiliza stubs avanzados con `MagicMock` y `patch` para simular el comportamiento de la sesión SQLAlchemy (`SessionLocal`) y los modelos. Esto permite controlar los resultados y excepciones (como `IntegrityError`, `SQLAlchemyError`) sin requerir una base de datos real.

**Escenarios recomendados:**

- Cubre casos exitosos, errores de integridad, errores de base de datos, y edge cases (por ejemplo, entidad no encontrada, duplicados, rollback, etc).
- Simula el flujo real del repositorio: los stubs deben lanzar las excepciones en el método correcto (`session.commit`, `session.query`, etc) para que el repositorio capture y maneje el error como en producción.

**Ejemplo de stub para SQLAlchemy:**

```python
def get_dummy_session(items=None, stores=None, raise_integrity=False, raise_sqlalchemy=False):
  session = MagicMock()
  def query(model):
    q = MagicMock()
    # ...configura el stub según el modelo y el escenario...
    return q
  session.query.side_effect = query
  session.commit = MagicMock()
  if raise_integrity:
    session.commit.side_effect = IntegrityError("", None, None)
  if raise_sqlalchemy:
    session.commit.side_effect = SQLAlchemyError("SQLAlchemyError")
  # ...otros métodos stub...
  return session
```

**Cobertura:**

- Mantén la cobertura por encima del 90% y agrega pruebas para nuevas funcionalidades o caminos no cubiertos.

Para ejecutar todas las pruebas y obtener el reporte de cobertura:

```bash
pytest --cov=src tests/
```

## Migraciones y cambios en el modelo de datos

Para cualquier cambio futuro en los modelos de datos (agregar, modificar o eliminar campos/tablas), utiliza migraciones estructuradas con Alembic sobre SQLAlchemy.

-
- Genera los scripts de migración con Alembic (`alembic revision --autogenerate -m "mensaje"`).
- Aplica las migraciones con `alembic upgrade head`.
- Documenta los cambios y comandos en el README y en este archivo.
- No modifiques directamente la estructura de la base de datos desde el código, usa siempre migraciones para mantener la trazabilidad y compatibilidad.

Esto permite que la IA y los desarrolladores mantengan la integridad y evolución del esquema de la base de datos de forma controlada.

## Ejemplo de comandos útiles

- Levantar entorno local: `docker-compose up --build`
- Ejecutar tests: `pytest tests/`
- Construir imagen: `docker build -t inventory-back .`

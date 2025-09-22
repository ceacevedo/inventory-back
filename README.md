# API Central de Inventario

## Que soluciona el proyecto


Este backend resuelve la gestión centralizada y sincronizada del inventario de la organización, permitiendo que las tiendas y usuarios finales consulten y actualicen el inventario de forma segura y eficiente. El sistema soporta eventos de actualización desde tiendas y expone un API REST documentado para integraciones y consultas.

## Documentación del API

La documentación interactiva del API está disponible en:

[http://localhost:8000/docs](http://localhost:8000/docs)

Allí puedes consultar el detalle de los endpoints, parámetros y respuestas.


## Instrucciones para manejo de pruebas unitarias

Las pruebas unitarias están organizadas por capa:

- `tests/test_api_routes.py`: Pruebas de los endpoints y rutas del API.
- `tests/test_services.py`: Pruebas de la lógica de negocio y servicios.
- `tests/test_repositories.py`: Pruebas de los repositorios y persistencia.
- `tests/test_core.py`: Pruebas de utilidades y manejo de excepciones.


Para ejecutar todas las pruebas y obtener el reporte de cobertura (asegúrate de incluir src en el PYTHONPATH):

```bash
PYTHONPATH=src pytest --cov=src tests/
```

Se recomienda mantener la cobertura por encima del 90% y agregar pruebas para nuevas funcionalidades en el archivo correspondiente a la capa.


## Instrucciones para ejecución local y despliegue

Consulta el archivo [`run.md`](./run.md) para ver los pasos detallados para levantar el entorno local, instalar dependencias, crear la base de datos y ejecutar pruebas.


### Desarrollo local

Usa `docker-compose up --build` para levantar la API y la base de datos en contenedores.
Configura variables de entorno en `.env` para endpoints y credenciales.


### Despliegue en producción (Kubernetes)

Los manifiestos de K8s se encuentran en la carpeta `k8s/`.
El despliegue usa dos namespaces: uno para la API y otro para la base de datos.
El acceso externo se realiza mediante un Ingress con Istio como service mesh.
La base de datos usa almacenamiento persistente y secretos para credenciales.
El API puede escalar de 1 a 10 pods según la carga.


## Arquitectura actual

Actualmente, el sistema es un monolito donde cada tienda se comunica con el inventario central cada 15 minutos para sincronizar sus datos. El inventario central es responsable de consolidar la información y exponerla a los usuarios.

![Diagrama arquitectura actual](img/inventarioArqActual.png)


## Arquitectura propuesta

La nueva arquitectura es un sistema eventual y desacoplado, donde las tiendas se sincronizan con el inventario central mediante eventos (SQS/SNS). El inventario central (este backend) procesa los eventos y expone un API REST para usuarios finales y tiendas, permitiendo consultas y actualizaciones en tiempo real.

![Diagrama arquitectura actual](img/inventarioArqPropuesta.png)

### Principales ventajas

- Sincronización más rápida y confiable.
- Integración sencilla vía eventos y API REST.
- Escalabilidad y resiliencia en la gestión de inventario.


## Tecnologías usadas

- **Python 3.11**: Lógica principal y API REST.
- **FastAPI**: Framework para el API, con documentación OpenAPI.
- **Postgres**: Base de datos relacional.
- **SQLAlchemy**: ORM para persistencia y migraciones.
- **Docker y docker-compose**: Entorno local y desarrollo.
- **Kubernetes (EKS)**: Orquestación y despliegue en producción.
- **Istio**: Service mesh para control de tráfico y seguridad.
- **SQS/SNS**: Procesamiento de eventos de inventario.
- **pytest**: Pruebas unitarias y reporte de cobertura.

Para más detalles, consulta la documentación de cada componente y los manifiestos en la carpeta `k8s/`.


## Arquitectura y Tecnologías

- **Lenguaje:** Python
- **Framework:** FastAPI (documentado con OpenAPI)
- **Base de datos:** Postgres
- **Infraestructura:** Kubernetes (EKS), Docker, docker-compose
- **Colas:** SQS + SNS para eventos de inventario
- **Testing:** pytest


## Componentes principales

- API REST para CRUD de items de inventario
- Procesador de eventos para actualizaciones desde tiendas (SNS/SQS)
- Persistencia en Postgres
- Integración con servicios externos vía HTTP

## Estructura de pruebas

Las pruebas unitarias están organizadas por capa:

- `tests/test_api_routes.py`: Pruebas de los endpoints y rutas del API.
- `tests/test_services.py`: Pruebas de la lógica de negocio y servicios.
- `tests/test_repositories.py`: Pruebas de los repositorios y persistencia.
- `tests/test_core.py`: Pruebas de utilidades y manejo de excepciones.

Para ejecutar todas las pruebas y obtener el reporte de cobertura:

```bash
pytest --cov=src tests/
```

Se recomienda mantener la cobertura por encima del 90% y agregar pruebas para nuevas funcionalidades en el archivo correspondiente a la capa.


## Proceso de inicio de la base de datos y migraciones

### Creación automática de tablas

Al iniciar el contenedor de la API, las tablas necesarias en la base de datos Postgres se crean automáticamente si no existen, gracias al evento de startup de FastAPI. No es necesario ejecutar migraciones manuales en el primer despliegue.

**¿Qué ocurre si la base de datos está vacía?**

Al levantar el entorno con Docker Compose, si el volumen de la base de datos está vacío, las tablas se crearán automáticamente al iniciar el contenedor de la API.

**¿Cómo forzar la creación de tablas si la API ya está corriendo?**

Reinicia el contenedor de la API para que se ejecute el evento de creación:

```bash
docker-compose restart <servicio_api>
```

Reemplaza `<servicio_api>` por el nombre de tu servicio de API (por ejemplo, `api-1`).

### Migraciones posteriores

Si en el futuro agregas migraciones más avanzadas (por ejemplo, usando Alembic), deberás ejecutar los comandos de migración manualmente:

```bash
alembic upgrade head
```

Consulta la documentación de Alembic para detalles sobre migraciones estructuradas.

## Endpoints principales

Consulta la definición completa en [`openapi.yaml`](./openapi.yaml).

Puedes consultar y probar el detalle del API en la documentación interactiva generada automáticamente por FastAPI en:

[http://localhost:8000/docs](http://localhost:8000/docs)

Ejemplo de endpoints:

- `GET /items` - Consultar todos los items
- `POST /items` - Crear un nuevo item
- `GET /items/{item_id}` - Consultar item por ID
- `PUT /items/{item_id}` - Modificar item
- `DELETE /items/{item_id}` - Eliminar item
- `POST /events/inventory-update` - Recibir evento de actualización desde tienda


## Agentes IA

Se recomienda el uso de Copilot (GPT-4.1) y Gemini para generación y revisión de código. Documenta decisiones arquitectónicas y flujos en `.github/copilot-instructions.md` y en este archivo.

En el archivo `prompts.md` se encuentran los prompts usados para que el asistente de IA creara interactuara con el proyecto.

## Análisis estático

El proyecto fue analizado con Checkov y SonarQube para asegurar buenas prácticas en el código.

## Pruebas opcionales: procesamiento de eventos con LocalStack

El sistema puede funcionar tanto por API REST como de forma eventual procesando eventos desde una cola SQS. Para probar el flujo de eventos con LocalStack:


### Pruebas de eventos con Docker Compose y LocalStack


1. Levanta los servicios:
	```bash
	docker-compose up --build
	```
2. La cola SQS y dos eventos de prueba se crean automáticamente al iniciar LocalStack gracias al script `init_localstack.sh`.
	**Importante:** Si es la primera vez que clonas el proyecto, asegúrate de dar permisos de ejecución al script:
	```bash
	chmod +x init_localstack.sh
	```
	Sin este permiso, LocalStack no podrá ejecutar el script y la cola/eventos no se crearán.
	No necesitas crear la cola ni enviar mensajes manualmente: el consumidor procesará los eventos y mostrará el resultado en los logs.

#### Ejemplo de envío de evento SQS para actualizar/crear inventario

Para aumentar la cantidad de un SKU existente o crear uno nuevo para una tienda, envía un evento con el siguiente formato:

```bash
docker-compose exec localstack awslocal sqs send-message \
	--queue-url http://localhost:4566/000000000000/inventory-events \
	--message-body '{"tienda": "Tienda1", "items": [{"sku": "SKU-4", "cantidad": 10}]}'
```

El consumidor procesará el evento y hará PUT si el SKU existe, o POST si no existe para la tienda.

Puedes alternar entre el uso de la API REST y el procesamiento eventual por eventos según la necesidad de cada tienda.
## Variables de entorno para el consumidor SQS


Para procesar eventos de inventario desde una cola SQS, define las siguientes variables en tu archivo `.env`:

```
SQS_QUEUE_URL=http://localhost:4566/000000000000/inventory-events
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=test
AWS_SECRET_ACCESS_KEY=test
# (Opcional) Para desarrollo local con LocalStack:
SQS_ENDPOINT_URL=http://localhost:4566
```

`SQS_QUEUE_URL` es la URL de la cola SQS (puedes usar LocalStack para desarrollo local).
`AWS_REGION` es la región AWS donde está la cola.
`AWS_ACCESS_KEY_ID` y `AWS_SECRET_ACCESS_KEY` son credenciales dummy necesarias para que boto3 se conecte a LocalStack.
`SQS_ENDPOINT_URL` es opcional y solo debe usarse en desarrollo local con LocalStack. No la definas en producción.

## Configuración de la variable DATABASE_URL

Para que la aplicación funcione correctamente, debes definir la variable de entorno `DATABASE_URL` con la cadena de conexión de PostgreSQL. Ejemplo para desarrollo local y Docker Compose:

```
DATABASE_URL=postgresql://postgres:postgres@db:5432/inventory
```

Esta variable se puede definir en el archivo `.env` en la raíz del proyecto, el cual es leído automáticamente por Docker Compose.

Si ejecutas la app fuera de Docker, usa:

```
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/inventory
```


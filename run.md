## (Opcional) Pruebas de eventos con LocalStack

El sistema puede funcionar por API REST o procesando eventos de inventario desde una cola SQS. Para probar el flujo de eventos con LocalStack:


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

# Instrucciones para correr el proyecto en local

1. Instala las dependencias de Python usando pyenv y pip:

```bash
pyenv install 3.11.0
pyenv local 3.11.0
pip install --upgrade pip
pip install -r requirements.txt
```

2. Levanta los servicios con Docker Compose:

```bash
docker-compose up --build
```


3. Configura las variables de entorno necesarias:


**Con Docker Compose:**


Define las variables en el archivo `.env` en la raíz del proyecto:

```
DATABASE_URL=postgresql://postgres:postgres@db:5432/inventory
SQS_QUEUE_URL=http://localhost:4566/000000000000/inventory-events
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=test
AWS_SECRET_ACCESS_KEY=test
# (Opcional) Para desarrollo local con LocalStack:
SQS_ENDPOINT_URL=http://localhost:4566
```

**Sin Docker (local):**


Exporta las variables en tu terminal:

```bash
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/inventory"
export SQS_QUEUE_URL="http://localhost:4566/000000000000/inventory-events"
export AWS_REGION="us-east-1"
export AWS_ACCESS_KEY_ID="test"
export AWS_SECRET_ACCESS_KEY="test"
# (Opcional) Para desarrollo local con LocalStack:
export SQS_ENDPOINT_URL="http://localhost:4566"
```

4. Crea las tablas en la base de datos ejecutando:

```bash
pyenv exec python -c 'from src.db import Base, engine; from src.models.store import Store; from src.models.item import Item; Base.metadata.create_all(bind=engine)'
```

5. Accede a la API en:

[http://localhost:8000](http://localhost:8000)


6. Ejecuta las pruebas unitarias (incluye src en el PYTHONPATH para cobertura):

```bash
PYTHONPATH=src pytest --cov=src tests/
```

7. (Opcional) Detén los servicios:

```bash
docker-compose down
```

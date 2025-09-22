

# Prompts usados con copilot

Ayudame a actualizar el copilot-instructions para describir el siguiente proyecto:

* Este es un backend que permitirá por medio de API interactuar con el inventario central de la organización.
* También será el responsable de procesar los eventos sobre actualizaciones de las tiendas sobre sus inventarios.
* Tecnologías: Python, FastAPI, OpenAPI, k8s, Docker, docker-compose, BD Postgres, httpx y pytest para las unitarias.
* Agente IA: Copilot con GPT-4.1 y Gemini
* Infraestructura: Pods en EKS, Colas SQS + SNS, BD Postgres.

Ajusta todos los errores reportados por los linters en el proyecto.

---

creame un archivo de OpenAPI con la definición del API que tendrá el proyecto, definir servicios REST con ejemplos en los que se considere para modificar, actualizar, consultar y borrar items de un inventario, tener presente que este sistema servirá como centralizador del inventario que se tiene en las diferentes tiendas y las tiendas entregarán sus actualziaciones de inventario usando eventos (SNS+SQS).

---

OK, sigamos trabajando con el API:

* No necesito un endpoint para la actualización de eventos, porfa eliminalo.
* Necesito los endpoints para las tiendas, necesito registrar tiendas en las que se encontrarán los items del inventario (/store).
* Necesito endpoints para manejo de items por tienda (store/items), pero también para revisar el inventario completo (/items)
* Quiero un endpoint para actualizar el inventario dado que se hizo una venta, donde reciba un listado de items, cantidades y tiendas que se han vendido y actualice todo el inventario con esta información.

---

Súper, ahora ayudame creando la base del proyecto, ten presente las herramientas que se usarán y creame la base del código para el proyecto, inicialmente para el manejo del API, luego revisamos los eventos.
Usar una arquitectura hexagonal, patron repository para la BD, services para la lógica de negocio y reglas, usar un interceptor para capturar la excepciones de las difrentes capas y transformarlos en respuestas HTTP para el API, usa interfaces para desacoplar de tecnologías.
Ten presente las tecnologías y explciación en el copilot-instructions, agrega en este mismo archivo las indicaciones que consideres para que puedas tener presente en el futuro cuando se agreguen nuevas funcionalidades al microservicio.
Dejar definidos el dockerfile y docker compose para iniciar el servicio en local.
Dejar una carpeta para los manifiestos de k8s que crearemos luego.
Crea pruebas unitarias para todo el código.
Crea un requierements.txt para manejo de dependencias, pensando en que usaremos pyenv.

---

ayudame agregando en todas las consultas de /items el nombre de la tienda, no solo el ID.

---

Ayudame generando los manifiestos de k8s en la carpeta correspondiente para desplegar tanto la BD como este proyecto en un cluster.

Quiero que el acceso externo se de usando un Ingress, además considera que el cluster usa Istio como service mesh, también que se debe crear un name space para este deploy y para la base de datos.

Limita los recursos del pod para que no se desborde y quiero que pueda escalar de 1 a 10 pods si es necesario.

Crea secretos para la conexión a la BD.

---

ayudame a actualziar la documentación del proyecto, incluir:

* Que soluciona el proyecto.
* /docs para tener detalle del API que expone.
* instrucciones para manejo de test untarios.
* instrucciones para ejecución que están en el run.md
* contexto de desarrollo usando compose y despliegue en prod usando k8s.
* Explicación de la arquitectura actual del sistema (monolito y comunicación con el central cada 15 mins), diagrama img/inventarioArqActual.png
* Explicación de la arq propuesta que es un sistema eventual donde las tiendas se sincronizan con el inventario central (este software que construimos) usando eventos, además de que el inventario central expone un API para usuarios finales o tiendas (el API de /docs).
* Explicación de las tecnologías usadas.

---

ayudame revisando todos los problemas que reportan los linter en todo tipo de archivos, yaml, md, py, etc

---

ahora una ayuda extra, quiero que me ayudes a crear un nuevo controlador para que el sistema pueda procesar eventos que llegarán a una cola con actualziaciones de las tiendas.

Puedes modelar el evento como mejor te parezca, pero vendrán eventos con la siguiente información:
Tienda, Lista de items en el inventario (SKU y cantidad).

La idea sería reutilizar la lógica de negocio que ya tenemos construida para actualizar el inventario central (La BD) con los datos.

Tener presente que los eventos serán puestos por cada una de las tiendas para actualizar el inventario de forma eventual, será decisión de cada tienda cada cuando generará los eventos y los items del inventario que desea actualizar.

---
import os
import json
import time
import boto3
from src.services.inventory_event_service import InventoryEventService
from src.schemas_event import InventoryUpdateEvent, InventoryEventItem

SQS_QUEUE_URL = os.getenv("SQS_QUEUE_URL", "http://localhost:4566/000000000000/inventory-events")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
SQS_ENDPOINT_URL = os.getenv("SQS_ENDPOINT_URL")

class InventoryEventConsumer:
    def __init__(self):
        client_args = {"region_name": AWS_REGION}
        if SQS_ENDPOINT_URL:
            client_args["endpoint_url"] = SQS_ENDPOINT_URL
        self.sqs = boto3.client("sqs", **client_args)
        self.service = InventoryEventService()

    def run(self, poll_interval=5, max_retries=12):
        print(f"[SQS] Escuchando eventos en la cola: {SQS_QUEUE_URL}")
        retries = 0
        while True:
            try:
                response = self.sqs.receive_message(
                    QueueUrl=SQS_QUEUE_URL,
                    MaxNumberOfMessages=5,
                    WaitTimeSeconds=10
                )
                messages = response.get("Messages", [])
                for msg in messages:
                    try:
                        body = json.loads(msg["Body"])
                        event = InventoryUpdateEvent(**body)
                        result = self.service.process_inventory_event(event)
                        print(f"Evento procesado: {result}")
                    except Exception as e:
                        print(f"Error procesando evento: {e}")
                    finally:
                        self.sqs.delete_message(
                            QueueUrl=SQS_QUEUE_URL,
                            ReceiptHandle=msg["ReceiptHandle"]
                        )
                retries = 0
            except self.sqs.exceptions.QueueDoesNotExist as e:
                retries += 1
                print(f"[SQS] La cola no existe. Reintentando en 10s... (intento {retries})")
                if retries > max_retries:
                    print("[SQS] Máximo de reintentos alcanzado. Abortando consumidor.")
                    break
                time.sleep(10)
            except Exception as e:
                print(f"[SQS] Error inesperado: {e}")
                time.sleep(poll_interval)

if __name__ == "__main__":
    consumer = InventoryEventConsumer()
    consumer.run()

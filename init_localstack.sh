#!/bin/bash
# Script para crear la cola SQS automáticamente al iniciar el compose
set -e

awslocal sqs create-queue --queue-name inventory-events || true
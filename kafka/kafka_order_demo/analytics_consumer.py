import json
from confluent_kafka import Consumer


consumer = Consumer({
    "bootstrap.servers": "localhost:9092",
    "group.id": "analytics-service",
    "auto.offset.reset": "earliest"
})

consumer.subscribe(["order.paid"])

print("Analytics consumer started")

try:
    while True:
        msg = consumer.poll(1.0)

        if msg is None:
            continue

        if msg.error():
            print("Consumer error: {}".format(msg.error()))
            continue

        payload = json.loads(msg.value().decode("utf-8"))

        print(
            "ANALYTICS: Recorded sale for order #{} amount=${}".format(
                payload["order_id"],
                payload["amount"]
            )
        )

except KeyboardInterrupt:
    pass

finally:
    consumer.close()
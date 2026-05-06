import json
import time
from confluent_kafka import Producer


producer = Producer({
    "bootstrap.servers": "localhost:9092"
})


def delivery_report(err, msg):
    if err is not None:
        print("Delivery failed: {}".format(err))
        return

    print(
        "Produced event to topic={} partition={} offset={}".format(
            msg.topic(),
            msg.partition(),
            msg.offset()
        )
    )


def send_order_paid(order):
    producer.produce(
        topic="order.paid",
        key=str(order["order_id"]),
        value=json.dumps(order),
        callback=delivery_report
    )
    producer.flush()


if __name__ == "__main__":
    order_1 = {
        "order_id": 42,
        "customer_email": "raj@example.com",
        "items": ["MacBook Pro", "AirPods"],
        "amount": 2499.99,
        "status": "paid",
        "event_type": "order.paid",
        "created_at": int(time.time())
    }

    order_2 = {
        "order_id": 43,
        "customer_email": "alice@example.com",
        "items": ["iPad Air"],
        "amount": 599.00,
        "status": "paid",
        "event_type": "order.paid",
        "created_at": int(time.time())
    }

    send_order_paid(order_1)
    send_order_paid(order_2)
    

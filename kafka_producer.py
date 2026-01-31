from kafka import KafkaProducer
import json
import time
import random

producer = KafkaProducer(
    bootstrap_servers=['localhost:9092'],
    value_serializer=lambda x: json.dumps(x).encode('utf-8')
)

products = ['Laptop', 'Smartphone', 'Tablet', 'Monitor', 'Keyboard']

print("📡 Producer is sending data...")
while True:
    data = {"product": random.choice(products), "price": random.randint(100, 2000)}
    producer.send('pricing_events', value=data)
    print(f"📤 Sent: {data}")
    time.sleep(1)
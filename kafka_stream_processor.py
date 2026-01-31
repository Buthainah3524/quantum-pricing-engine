import json
import csv
import os
import numpy as np
from kafka import KafkaConsumer
from datetime import datetime
from sklearn.linear_model import LinearRegression

# --- Data Quality Rules ---
def is_data_valid(data):
    price = data.get('price')
    product = data.get('product')
    
    # Rule 1: Price must be a positive number
    if price is None or price <= 0:
        return False, "Invalid Price"
    
    # Rule 2: Product name must not be empty
    if not product or not isinstance(product, str):
        return False, "Invalid Product Name"
        
    return True, "Valid"

csv_file = 'live_pricing.csv'
prices_history = []
model = LinearRegression()

# Initialize CSV if not exists
if not os.path.exists(csv_file):
    with open(csv_file, mode='w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Timestamp', 'Product', 'Market_Price', 'Suggested_Price', 'Action', 'Quality_Status'])

consumer = KafkaConsumer(
    'pricing_events',
    bootstrap_servers=['localhost:9092'],
    auto_offset_reset='latest',
    value_deserializer=lambda x: json.loads(x.decode('utf-8'))
)

print("🛡️ Processor started with Data Quality Checks...")

try:
    for message in consumer:
        data = message.value
        
        # 1. Data Quality Check
        valid, status = is_data_valid(data)
        
        if not valid:
            print(f"⚠️ Data Quality Alert: {status} for data {data}")
            continue # Skip this message
            
        product = data['product']
        market_price = data['price']
        timestamp = datetime.now().strftime('%H:%M:%S')
        
        # 2. AI Logic
        prices_history.append(market_price)
        if len(prices_history) > 10:
            X = np.array(range(len(prices_history))).reshape(-1, 1)
            y = np.array(prices_history)
            model.fit(X, y)
            predicted_price = model.predict(np.array([[len(prices_history)]]))[0]
            suggested_price = predicted_price * 0.98
            action = "AI Optimized"
        else:
            suggested_price = market_price
            action = "Learning..."

        # 3. Save to CSV
        with open(csv_file, mode='a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([timestamp, product, market_price, f"{suggested_price:.2f}", action, status])
        
        print(f"✅ Data Passed: {product} | Price: ${market_price} | Status: {status}")

except KeyboardInterrupt:
    print("\nShutting down...")
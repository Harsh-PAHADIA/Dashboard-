# Script to generate dummy ERP data
import sqlite3
import pandas as pd
from faker import Faker
import random
import os
from datetime import datetime, timedelta
import numpy as np

# Create data directory if it doesn't exist
os.makedirs('data', exist_ok=True)

# Initialize Faker and Database connection
fake = Faker()
conn = sqlite3.connect('data/erp_database.db')
cursor = conn.cursor()

print("Generating simulated ERP data...")

# --- 1. Generate Sales Data ---
categories = ['Electronics', 'Mechanical Parts', 'Packaging', 'Raw Materials', 'Chemicals']
regions = ['North America', 'Europe', 'Asia', 'South America', 'Africa']
sales_data = []

start_date = datetime.now() - timedelta(days=365)

for i in range(2000): # 2000 sales records
    date = start_date + timedelta(days=random.randint(0, 365), hours=random.randint(0, 23))
    category = random.choice(categories)
    
    # Add some seasonality: more sales in Q4
    if date.month in [10, 11, 12]:
        qty = random.randint(100, 1000)
    else:
        qty = random.randint(10, 500)
        
    price_per_unit = round(random.uniform(5.0, 1000.0), 2)
    sales_data.append((
        fake.uuid4()[:8], date.strftime('%Y-%m-%d %H:%M:%S'), category, random.choice(regions), 
        qty, price_per_unit, round(qty * price_per_unit, 2)
    ))

df_sales = pd.DataFrame(sales_data, columns=['order_id', 'date', 'category', 'region', 'quantity', 'price', 'total_revenue'])
df_sales.to_sql('sales', conn, if_exists='replace', index=False)

# --- 2. Generate Production Load & Orders Data ---
departments = ['Assembly', 'Machining', 'Quality Control', 'Packaging', 'Logistics']
statuses = ['Completed', 'Processing', 'Pending', 'Delayed', 'Cancelled']
production_data = []

for _ in range(1200):
    date = start_date + timedelta(days=random.randint(180, 365))
    status = random.choices(statuses, weights=[70, 15, 5, 8, 2])[0]
    
    # Realistic lead times
    if status == 'Completed':
        lead_time = random.randint(2, 20)
    elif status == 'Delayed':
        lead_time = random.randint(21, 45)
    else:
        lead_time = None
    
    production_data.append((
        fake.uuid4()[:8], date.strftime('%Y-%m-%d %H:%M:%S'), random.choice(departments), 
        random.randint(40, 100), # Machine utilization %
        status, lead_time
    ))

df_prod = pd.DataFrame(production_data, columns=['job_id', 'start_date', 'department', 'utilization_rate', 'status', 'lead_time_days'])
df_prod.to_sql('production', conn, if_exists='replace', index=False)

# --- 3. Generate Error Logs ---
error_types = [
    'Sensor Calibration Fault', 
    'Network Timeout', 
    'Database Constraint Violation', 
    'Missing Attribute: SKU',
    'Hardware Disconnect'
]
error_data = []

for _ in range(500):
    date = start_date + timedelta(days=random.randint(270, 365))
    error_data.append((
        date.strftime('%Y-%m-%d %H:%M:%S'),
        random.choice(departments),
        random.choice(error_types),
        random.choice(['High', 'Medium', 'Low'])
    ))

df_errors = pd.DataFrame(error_data, columns=['timestamp', 'department', 'error_type', 'severity'])
df_errors.to_sql('error_logs', conn, if_exists='replace', index=False)

conn.close()
print("Database created successfully at 'data/erp_database.db'")
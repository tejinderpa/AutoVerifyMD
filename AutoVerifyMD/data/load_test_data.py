import sqlite3
import pandas as pd
import os

# Get the directory of this script
script_dir = os.path.dirname(__file__)

# Load test provider data
csv_path = os.path.join(script_dir, "test_providers.csv")
df = pd.read_csv(csv_path)

# Connect to SQLite database
db_path = os.path.join(script_dir, "providers.db")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Drop existing table if it exists
cursor.execute("DROP TABLE IF EXISTS providers")

# Create provider table
cursor.execute('''
CREATE TABLE IF NOT EXISTS providers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    address TEXT,
    phone TEXT,
    email TEXT,
    license_id TEXT,
    specialty TEXT,
    hospital TEXT,
    address_verified BOOLEAN DEFAULT 0,
    phone_verified BOOLEAN DEFAULT 0,
    confidence_score REAL DEFAULT 0.0,
    status TEXT DEFAULT 'Pending'
)
''')

# Insert data from CSV (without pandas to_sql which overwrites schema)
for idx, row in df.iterrows():
    cursor.execute('''
    INSERT INTO providers (name, address, phone, email, license_id, specialty, hospital, status)
    VALUES (?, ?, ?, ?, ?, ?, ?, 'Pending')
    ''', (row['Name'], row['Address'], row['Phone'], row['Email'], row['License_ID'], row['Specialty'], row['Hospital']))

conn.commit()
conn.close()

print(f"Test database loaded with {len(df)} real provider records at {db_path}")

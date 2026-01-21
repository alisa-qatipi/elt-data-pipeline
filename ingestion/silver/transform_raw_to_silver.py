"""
Silver Table Schema for NYC Yellow Taxi Trips (based on yellow_tripdata_2016-03.csv)

Column Name            Type                Notes
-------------------------------------------------------------
pickup_datetime        TIMESTAMP           Converted from raw string
 dropoff_datetime      TIMESTAMP           Converted from raw string
 passenger_count       INTEGER             Fill missing or invalid values
 trip_distance         DOUBLE PRECISION    Must be > 0
 fare_amount           DOUBLE PRECISION    Must be >= 0
 tip_amount            DOUBLE PRECISION    Optional
 payment_type          TEXT                Optional
 pickup_location_id    INTEGER             Optional
 dropoff_location_id   INTEGER             Optional

Other columns from the CSV will be included as appropriate, with types and cleaning based on the actual data.
"""

import os
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv

# Load environment variables
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '../../.env'))

DB_HOST = os.getenv('POSTGRES_HOST', 'localhost')
DB_PORT = os.getenv('POSTGRES_PORT', 5432)
DB_NAME = os.getenv('POSTGRES_DB')
DB_USER = os.getenv('POSTGRES_USER')
DB_PASS = os.getenv('POSTGRES_PASSWORD')

SCHEMA = 'silver'
TABLE = 'nyc_taxi_trips'

engine = create_engine(f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

# Step 1: Read raw data
raw_df = pd.read_sql("SELECT * FROM raw.nyc_taxi_trips", engine)

# Step 2: Minimal cleaning and type conversion
silver_df = raw_df.copy()

# Example cleaning (adjust based on actual columns)
if 'fare_amount' in silver_df.columns:
    silver_df['fare_amount'] = silver_df['fare_amount'].clip(lower=0)
if 'trip_distance' in silver_df.columns:
    silver_df['trip_distance'] = silver_df['trip_distance'].clip(lower=0)
if 'passenger_count' in silver_df.columns:
    silver_df['passenger_count'] = silver_df['passenger_count'].replace(0, 1)
if 'pickup_datetime' in silver_df.columns:
    silver_df['pickup_datetime'] = pd.to_datetime(silver_df['pickup_datetime'])
if 'dropoff_datetime' in silver_df.columns:
    silver_df['dropoff_datetime'] = pd.to_datetime(silver_df['dropoff_datetime'])

# Step 3: Create Silver Table
silver_df.to_sql(TABLE, engine, schema=SCHEMA, if_exists='replace', index=False)
print(f"Silver table {SCHEMA}.{TABLE} created with {len(silver_df)} rows")

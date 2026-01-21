import os
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv

# Load environment
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '../.env'))

DB_HOST = os.getenv('POSTGRES_HOST', 'localhost')
DB_PORT = os.getenv('POSTGRES_PORT', 5432)
DB_NAME = os.getenv('POSTGRES_DB')
DB_USER = os.getenv('POSTGRES_USER')
DB_PASS = os.getenv('POSTGRES_PASSWORD')

engine = create_engine(f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

df = pd.read_sql("SELECT * FROM raw.nyc_taxi_trips", engine)

errors = []

# Validation checks
if len(df) == 0:
	errors.append("No rows in raw table!")
if 'fare_amount' not in df.columns:
	errors.append("Column 'fare_amount' missing!")
else:
	neg_fares = (df['fare_amount'] < 0).sum()
	if neg_fares > 0:
		errors.append(f"Negative fare amounts exist: {neg_fares} rows.")
if 'trip_distance' not in df.columns:
	errors.append("Column 'trip_distance' missing!")
else:
	neg_dist = (df['trip_distance'] < 0).sum()
	if neg_dist > 0:
		errors.append(f"Negative trip distances exist: {neg_dist} rows.")

if errors:
	print("Raw data validation failed:")
	for err in errors:
		print(f"- {err}")
	exit(1)
else:
	print("Raw data validation passed!")

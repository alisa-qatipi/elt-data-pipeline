import os
import pandas as pd
import psycopg2
from psycopg2 import sql
from dotenv import load_dotenv

# Load environment variables from .env in project root
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '../.env'))

DB_HOST = os.getenv('POSTGRES_HOST', 'localhost')
DB_PORT = os.getenv('POSTGRES_PORT', '5432')
DB_NAME = os.getenv('POSTGRES_DB', 'postgres')
DB_USER = os.getenv('POSTGRES_USER', 'postgres')
DB_PASS = os.getenv('POSTGRES_PASSWORD', 'postgres')

CSV_PATH = os.path.join(os.path.dirname(__file__), '../data/raw/yellow_tripdata_2016-03.csv')
SCHEMA = 'raw'
TABLE = 'nyc_taxi_trips'
TABLE_NAME = f'{SCHEMA}.{TABLE}'


def get_csv_chunks(path, chunksize=None):
    if chunksize:
        return pd.read_csv(path, chunksize=chunksize)
    else:
        return [pd.read_csv(path)]

# Connect to PostgreSQL
def get_conn():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )

def create_table_if_not_exists(conn, df, use_timestamptz=False):
    cols = []
    for col, dtype in zip(df.columns, df.dtypes):
        if dtype == 'int64':
            pg_type = 'BIGINT'
        elif dtype == 'float64':
            pg_type = 'DOUBLE PRECISION'
        elif dtype == 'object':
            pg_type = 'TEXT'
        elif dtype == 'datetime64[ns]':
            pg_type = 'TIMESTAMPTZ' if use_timestamptz else 'TIMESTAMP'
        else:
            pg_type = 'TEXT'
        cols.append(f'"{col}" {pg_type}')
    create_sql = f"""
    CREATE TABLE IF NOT EXISTS {SCHEMA}.{TABLE} (
        {', '.join(cols)}
    );
    """
    with conn.cursor() as cur:
        cur.execute(create_sql)
        conn.commit()

def ingest_data(conn, df):
    # Use COPY for efficient bulk load
    import io
    buffer = io.StringIO()
    df.to_csv(buffer, index=False, header=False)
    buffer.seek(0)
    with conn.cursor() as cur:
        cur.copy_expert(
            sql.SQL("COPY {} FROM STDIN WITH CSV").format(sql.Identifier(SCHEMA, TABLE)), buffer
        )
        conn.commit()


def main():
    conn = get_conn()
    MAX_CHUNKS = 5  # Number of chunks to ingest (modifiable)
    CHUNK_SIZE = 100000
    try:
        print('Reading CSV...')
        chunks = get_csv_chunks(CSV_PATH, chunksize=CHUNK_SIZE)
        first = True
        chunk_count = 0
        for df in chunks:
            if first:
                create_table_if_not_exists(conn, df)
                print('Table checked/created.')
                first = False
            ingest_data(conn, df)
            chunk_count += 1
            print(f'Chunk {chunk_count} with {len(df)} rows ingested.')
            if chunk_count >= MAX_CHUNKS:
                print(f'Maximum chunk limit ({MAX_CHUNKS}) reached. Stopping ingestion.')
                break
    finally:
        conn.close()
        print('Connection closed.')

if __name__ == '__main__':
    main()

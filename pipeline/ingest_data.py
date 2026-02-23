#!/usr/bin/env python
# coding: utf-8

import pandas as pd
from sqlalchemy import create_engine
from tqdm.auto import tqdm
import click

@click.command()
@click.option('--pg-user', default='root', help='PostgreSQL user')
@click.option('--pg-pass', default='root', help='PostgreSQL password')
@click.option('--pg-host', default='localhost', help='PostgreSQL host')
@click.option('--pg-port', default=5432, type=int, help='PostgreSQL port')
@click.option('--pg-db', default='ny_taxi', help='PostgreSQL database name')


def run(pg_user, pg_pass, pg_host, pg_port, pg_db):
    year = 2021
    month = 1
    chunksize = 100_000

    # URLs
    trip_url = f'https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow/yellow_tripdata_{year}-{month:02d}.csv.gz'
    zone_url = 'https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv'

    # Mapping URL -> target table
    urls = {
        trip_url: "yellow_taxi_trips",
        zone_url: "taxi_zone_lookup"
    }

    engine = create_engine(
        f'postgresql+psycopg://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}'
    )

    # Loop through URLs and ingest
    for url, table_name in urls.items():
        print(f"Ingesting {table_name} from {url}...")
        
        # Decide if chunking is needed (zones table is small)
        if "taxi_zone_lookup" in table_name:
            df = pd.read_csv(url)
            df.to_sql(
                name=table_name,
                con=engine,
                if_exists='replace',
                index=False
            )
        else:
            df_iter = pd.read_csv(url, iterator=True, chunksize=chunksize)
            first = True
            for df_chunk in tqdm(df_iter):
                if first:
                    df_chunk.head(0).to_sql(
                        name=table_name,
                        con=engine,
                        if_exists='replace'
                    )
                    first = False
                df_chunk.to_sql(
                    name=table_name,
                    con=engine,
                    if_exists='append'
                )
        print(f"{table_name} ingested successfully!")

if __name__ == '__main__':
     run()




'''
This function is designed for AWS Lambda and cannot be executed locally.

It's triggered automatically when new files are uploaded by Extraction_saveS3.py
'''

import json
import os
import awswrangler as wr
import pandas as pd
from datetime import datetime
import boto3
import time

#Initialize s3 session
s3 = boto3.client('s3') 

def lambda_handler(event, context):
    
    start_time = time.time()
    # Read environment variables
    processed_bucket = os.environ["PROCESSED_BUCKET"]
    glue_database = os.environ["GLUE_DATABASE"]
    glue_table = os.environ["GLUE_TABLE"]

    #Read the event from the trigger, related with the raw bucket
    for record in event["Records"]:
        bucket_name = record["s3"]["bucket"]["name"]
        key = record["s3"]["object"]["key"]

        print(f"Processing file: s3://{bucket_name}/{key}")

        raw_obj = s3.get_object(Bucket=bucket_name, Key=key)  
        raw_text = raw_obj['Body'].read().decode('utf-8')

        # parser json
        
        data = json.loads(raw_text)
        items = data.get("items", [])

        #Getting the tracks from items
        tracks = []
        for track in items:
            try:
                tracks.append({
                    "name": track["name"],
                    "artist": track["artists"][0]["name"],
                    "album": track["album"]["name"],
                    "release_date": track["album"]["release_date"],
                    "duration_ms": track["duration_ms"],
                    "popularity": track["popularity"],
                    "explicit": track["explicit"]
                })
            except Exception as e:
                print(f"Error processing track: {e}")
                continue

        print('tracks:')
        print(tracks)

        if not tracks:
            print("No tracks found.")
            continue

        # Creation of DataFrame
        df = pd.DataFrame(tracks)
        print(f"Processed {len(df)} tracks.")
        
        current_date = datetime.today().strftime('%Y-%m-%d')

        current_year, current_month, current_day = current_date.split('-')

        # Added columns to create a good partition in s3
        df["insertion_year"] = current_year
        df["insertion_month"] = current_month
        df["insertion_day"] = current_day

        print(df)
        # S3 path
        output_path = f"s3://{processed_bucket}/"

        #Checking the time of data processing
        end_time = time.time()
        elapsed_time = end_time - start_time
        print(f"Lambda execution time: {elapsed_time:.2f} seconds")

        print(f"Writing to {output_path}")
        
        # Write it in s3 and glue catalog
        wr.s3.to_parquet(
            df=df,
            path=output_path,
            dataset=True, 
            mode="append",
            database=glue_database,
            table=glue_table,
            partition_cols=["insertion_year", "insertion_month", "insertion_day"]
        )

        print("File processed and saved to S3 + Glue Catalog")

    return { 'state':'ok'}

import os
import base64
import requests
import json
import boto3
from datetime import datetime
from dotenv import load_dotenv

def get_access_token():
    load_dotenv()
    CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
    CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")
    REFRESH_TOKEN = os.getenv("SPOTIFY_REFRESH_TOKEN")

    url = "https://accounts.spotify.com/api/token"
    auth_str = f"{CLIENT_ID}:{CLIENT_SECRET}"
    b64_auth_str = base64.b64encode(auth_str.encode()).decode()

    headers = {
        "Authorization": f"Basic {b64_auth_str}",
        "Content-Type": "application/x-www-form-urlencoded"
    }
    data = {
        "grant_type": "refresh_token",
        "refresh_token": REFRESH_TOKEN
    }

    response = requests.post(url, headers=headers, data=data)
    response.raise_for_status()
    return response.json()["access_token"]

def get_top_tracks(access_token, limit=10, time_range="short_term"):
    endpoint = f"https://api.spotify.com/v1/me/top/tracks?time_range={time_range}&limit={limit}"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    response = requests.get(endpoint, headers=headers)
    response.raise_for_status()
    return response.json()

def save_tracks_s3(data, bucket):
    s3 = boto3.client("s3")
    current_date = datetime.now().strftime('%Y%m%d%H%M%S')

    s3.put_object(
        Bucket=bucket,
        Key=f"{current_date}.json",
        Body=json.dumps(data).encode("utf-8")
    )

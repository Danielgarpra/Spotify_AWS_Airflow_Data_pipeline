import requests
import base64
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
import webbrowser
import os
from dotenv import load_dotenv


""" 
This code has been run once. 
It was to get the Spotify refresh token, which is a permanent token 
that allows you to search the API by getting the access token (a temporary token)
"""


load_dotenv()

CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")
REDIRECT_URI = os.getenv("SPOTIFY_REDIRECT_URI")

SCOPES = "user-top-read"

# Step 1: Redirect user to Spotify authorization
params = {
    "client_id": CLIENT_ID,
    "response_type": "code",
    "redirect_uri": REDIRECT_URI,
    "scope": SCOPES
}

url = f"https://accounts.spotify.com/authorize?{urllib.parse.urlencode(params)}"
print(f"Open this URL in your browser:\n{url}")
webbrowser.open(url)

# Step 2: Create a local HTTP server to capture the redirect with the code
class SpotifyAuthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        query = urllib.parse.urlparse(self.path).query
        code = urllib.parse.parse_qs(query).get("code")[0]

        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"You can close this window now.")
        self.server.code = code

httpd = HTTPServer(("127.0.0.1", 8888), SpotifyAuthHandler)
httpd.handle_request()

CODE = httpd.code

# Step 3: Exchange code for tokens
auth_str = f"{CLIENT_ID}:{CLIENT_SECRET}"
b64_auth = base64.b64encode(auth_str.encode()).decode()
headers = {
    "Authorization": f"Basic {b64_auth}",
    "Content-Type": "application/x-www-form-urlencoded"
}
data = {
    "grant_type": "authorization_code",
    "code": CODE,
    "redirect_uri": REDIRECT_URI
}
response = requests.post("https://accounts.spotify.com/api/token", headers=headers, data=data)

# Step 4️: Save the refresh_token in .env
refresh_token = response.json().get("refresh_token")
if refresh_token:
    with open(".env", "a") as f:
        f.write(f"\nSPOTIFY_REFRESH_TOKEN={refresh_token}\n")
import requests
import json

farmer_id = "8864c15a-fe4c-46c1-87c2-79cdc67359fc"
url = f"http://localhost:8000/storage-guard/pest-detection?farmer_id={farmer_id}"

print(f"Calling: {url}\n")
response = requests.get(url)
data = response.json()

print("Response structure:")
print(json.dumps(data, indent=2))

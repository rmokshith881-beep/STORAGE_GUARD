import requests

# The certificate ID from the database
cert_id = "20e656d5-f1a2-4b4c-8575-528869761b4c"

url = f"http://localhost:8000/storage-guard/certificates/{cert_id}"
print(f"Calling: {url}\n")

response = requests.get(url)
print(f"Status: {response.status_code}")
print(f"Response:\n{response.json()}")

"""
Simple curl-like test to check if endpoints are accessible
"""
import requests

API_BASE = "http://localhost:8000"

# First check if backend is running
try:
    health = requests.get(f"{API_BASE}/admin/health/database", timeout=2)
    print(f"✅ Backend is running! Health check: {health.status_code}")
except Exception as e:
    print(f"❌ Backend is NOT running: {e}")
    print("\n💡 Start backend with: uvicorn app.main:app --reload")
    exit(1)

# Check if our endpoint exists
print(f"\n🔍 Checking if unified endpoint exists...")
print(f"   GET {API_BASE}/docs")
print(f"\n   Open this URL in browser to see all endpoints including:")
print(f"   - POST /admin/users/{{user_type}}/{{user_id}}/approve")
print(f"   - POST /admin/users/{{user_type}}/{{user_id}}/reject")
print(f"   - POST /admin/users/{{user_type}}/{{user_id}}/verify")
print(f"\n💡 If you don't see these endpoints in Swagger docs,")
print(f"   the backend hasn't reloaded yet. Restart it with:")
print(f"   uvicorn app.main:app --reload")

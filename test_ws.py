import requests
import json

BASE_URL = "http://localhost:8000"

def test_workspace():
    # 1. Login
    resp = requests.post(f"{BASE_URL}/api/v1/auth/login", json={
        "email": "test@example.com",
        "password": "password123"
    })
    if resp.status_code != 200:
        print(f"Login failed: {resp.status_code} {resp.text}")
        return
    
    token = resp.json()["access_token"]
    print(f"Logged in. Token starts with: {token[:10]}...")

    # 2. Create Workspace
    payload = {
        "name": "Test Workspace",
        "description": "Testing from script",
        "emoji": "🚀"
    }
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    resp = requests.post(f"{BASE_URL}/api/v1/workspaces", json=payload, headers=headers)
    print(f"Create Workspace Status: {resp.status_code}")
    print(f"Create Workspace Body: {resp.text}")

if __name__ == "__main__":
    test_workspace()
